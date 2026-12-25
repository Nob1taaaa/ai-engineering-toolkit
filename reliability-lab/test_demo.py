import asyncio
import json
from pathlib import Path
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from agentlab import SCENARIOS
from demo import capture, capture_all, make_server, render_page, build_replay, template_text


class CaptureTests(unittest.TestCase):
    def test_all_scenarios_have_six_passing_checks(self):
        results = asyncio.run(capture_all())
        self.assertEqual(set(results), set(SCENARIOS))
        for name, result in results.items():
            with self.subTest(case=name):
                self.assertTrue(result["passed"])
                self.assertEqual(len(result["checks"]), 6)
                self.assertTrue(all(c["passed"] for c in result["checks"]))
                self.assertEqual(result["record"]["scenario"], name)

    def test_lost_ack_has_two_attempts_and_one_effect(self):
        result = asyncio.run(capture("lost_ack"))["record"]
        self.assertEqual((result["attempts"], result["effects"]), (2, 1))

    def test_unsafe_ack_is_uncertain_even_when_script_completes(self):
        result = asyncio.run(capture("unsafe_lost_ack"))["record"]
        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["last_tool_error"], "outcome_unknown")
        self.assertEqual(result["attempts"], 1)

    def test_unknown_scenario_rejected(self):
        with self.assertRaises(ValueError):
            asyncio.run(capture("../private"))

    def test_embedded_json_escapes_html_delimiters(self):
        template = '<html data-mode="replay">__LAB_RECORDS_JSON__</html>'
        rendered = render_page(template, {"value": "</script><script>"})
        self.assertNotIn("</script>", rendered)
        self.assertIn("\\u003c/script\\u003e", rendered)

    def test_generated_replay_matches_committed_file(self):
        expected = (Path(__file__).resolve().parent / "replay.html").read_text(encoding="utf-8")
        self.assertEqual(build_replay(), expected)
        self.assertIn('data-mode="replay"', expected)


class HttpTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = make_server(0)
        cls.url = f"http://127.0.0.1:{cls.server.server_port}"
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def test_live_html_has_explicit_mode_and_security_headers(self):
        with urlopen(self.url + "/", timeout=2) as response:
            self.assertIn('data-mode="live"', response.read().decode())
            self.assertEqual(response.headers["X-Content-Type-Options"], "nosniff")
            self.assertIn("connect-src 'self'", response.headers["Content-Security-Policy"])

    def test_api_returns_fresh_results_for_all_allowlisted_scenarios(self):
        for name in SCENARIOS:
            with self.subTest(case=name), urlopen(self.url + "/api/scenario/" + name, timeout=2) as response:
                record = json.load(response)
                self.assertEqual(record["record"]["scenario"], name)
                self.assertTrue(record["passed"])
                self.assertEqual(response.headers["Cache-Control"], "no-store")

    def test_only_allowlisted_cases_and_no_files(self):
        for path in ("/api/scenario/unknown", "/agentlab.py", "/etc/passwd"):
            with self.subTest(path=path), self.assertRaises(HTTPError) as caught:
                urlopen(self.url + path, timeout=2)
            self.assertEqual(caught.exception.code, 404)

    def test_reject_non_loopback_host(self):
        with self.assertRaises(HTTPError) as caught:
            urlopen(Request(self.url + "/", headers={"Host": "example.invalid"}), timeout=2)
        self.assertEqual(caught.exception.code, 403)

    def test_reject_query_string(self):
        with self.assertRaises(HTTPError) as caught:
            urlopen(self.url + "/?token=ignored", timeout=2)
        self.assertEqual(caught.exception.code, 400)

    def test_api_is_read_only(self):
        with self.assertRaises(HTTPError) as caught:
            urlopen(Request(self.url + "/api/scenario/lost_ack", data=b"{}",
                            method="POST"), timeout=2)
        self.assertEqual(caught.exception.code, 501)


if __name__ == "__main__":
    unittest.main()
