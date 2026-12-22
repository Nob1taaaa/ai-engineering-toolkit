# AI Feature Discovery — upgrade an existing project

Give this file, AGENTS.md, and your project's README or source tree to an AI coding assistant. Ask it to analyze what is already implemented before suggesting anything.

## Prompt
"Read my project and the toolkit. Understand the users, data, existing architecture and what is missing. Find the three highest-value AI capabilities I could add. For each, tell me what problem it solves, appropriate models/tools, integration points, alternatives, implementation effort, risks, and a measurable test. Recommend one for now. Do not add AI where a deterministic approach works better."

## Capability map

| Existing project | Potential upgrade | Model / tool family | Evidence of value |
|---|---|---|---|
| Travel directory, marketplace, portfolio | Natural-language semantic search across listings or projects | SentenceTransformers + vector search | Relevant results for paraphrases and multilingual queries; compare against keyword search |
| Expense tracker, ledger, invoicing | Extract fields from invoices; categorize transactions | OCR or document VLM + structured parser; classifier | Exact field accuracy and reconciliation; flag uncertain values |
| Support or service dashboard | Ask questions over documentation and tickets | Embeddings + retrieval + LLM with citations | Correct sourced answers, and abstention on unsupported questions |
| E-commerce | Search by meaning or image; summarize recurring review themes | Multimodal embeddings, classification | Retrieval recall, relevant product discovery, review-label accuracy |
| Creator tool | Transcribe a recording; propose clips or captions | ASR + text summarization; optional TTS | Transcription error, timestamp alignment, user edit time |
| Real-time operations dashboard | Classify and prioritize incoming events | Small classifier; deterministic rules first | Precision/recall and false-alert rate |
| Developer automation | Structured tool calls, safe agent actions | Tool-calling model + typed validation | Task completion, correct arguments, recovery on tool failure |

## Prioritize

Score each proposed feature on user value, available data, feasibility on the available hardware, cost, reliability and engineering effort (1–5, with evidence). Reject features with unresolved legal/privacy or data dependencies. Avoid a fake chatbot bolted onto every app.

For each finalist, use MODEL_DECISION.md to compare concrete model candidates. Produce a minimal prototype, a test set, and a plan to integrate it behind a small API or module. Make failure states explicit. Keep the current project working while experimenting on a separate branch.
