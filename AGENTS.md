# Model selection instructions for AI coding assistants

Treat this repository as a decision handbook, not a fixed leaderboard. The README links to official libraries and task recipes. Follow the actual user's instructions and ask only for missing constraints that materially change the recommendation.

## Understand the problem
- Determine input/output, task, language, quality requirements, workload, latency, hardware (RAM/VRAM), budget, offline/privacy constraints and commercial use.
- Choose a task and search the Hugging Face Hub via its SDK or model directory. Do not assume the newest or biggest model is best.
- Separate model architecture, weights, library, quantization format and serving runtime.

## Select and verify
- Provide 2–3 realistic candidates with exact model IDs and current official model-card links. Prefer one small baseline, one stronger option, and a practical local fallback if appropriate.
- Verify availability, supported tasks/languages/modalities, license and commercial restrictions, gated access, context window, model size, hardware estimate, and inference/training costs. If a detail is unknown, label it unknown. Do not invent benchmarks.
- Match backend to format: Transformers for compatible checkpoints; Diffusers for supported diffusion models; SentenceTransformers for embeddings/reranking; llama.cpp for GGUF; suitable serving runtime for production.
- Prefer non-gated open weights and local/free execution when the user asks for low cost. Check actual weights size plus runtime overhead; don't equate parameter count with RAM usage.
- Use model cards and official docs, not download count alone. Pin revision when reproducibility matters. Avoid remote code unless its source is reviewed and necessary.

## Deliver a usable starter
1. State the recommended model and why it fits.
2. Compare candidates in a short table: quality evidence, memory, latency, license, cost, trade-offs.
3. Supply minimal install and inference code for the chosen environment, including model ID, input and output.
4. Create representative evaluation cases and a simple benchmark for quality, latency, memory; for RAG include retrieval and grounding, for agents include actual tool calls and failure handling.
5. Note limitations and a cheaper/lighter alternative. Distinguish tested results from estimates.
6. Do not download huge weights, expose endpoints, spend money, transmit sensitive data, or install untrusted code without appropriate authorization. Never put API keys in the repo.

## Contributing
Use official model cards and documentation, include exact reproducible commands, and label untested examples. Keep secrets, private data and machine-specific paths out of commits. Open a focused pull request with what changed and what you verified.
