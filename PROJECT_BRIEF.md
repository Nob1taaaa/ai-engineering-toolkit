# AI project brief — copy this into your AI assistant

Fill in what you know. Unknowns are okay. Ask the assistant to read AGENTS.md and README.md before recommending anything.

- Problem / intended users:
- Input(s):
- Output(s):
- Language(s) and modalities:
- Data source and sensitivity:
- Must-have quality or measurable success criterion:
- Expected requests per day / response time:
- Hardware and available RAM/VRAM:
- Budget (including inference and hosting):
- Offline requirements:
- Commercial use / license requirements:
- Existing stack:

## Ask the assistant

"Use this brief and AGENTS.md. First decide whether AI is needed at all. Compare a simple baseline, a small model and a stronger option. Recommend one stack, explain why, show what additional capabilities are actually worth adding, and give me a runnable minimal prototype and evaluation plan. Verify model cards and current pricing. Do not add unnecessary infrastructure or pay for anything."

## Architecture menu (select by need, not popularity)

- Classification: pretrained classifier → test labeled examples → API or batch job.
- Search / RAG: ingest documents → chunk → embed → retrieve/rerank → generate grounded answer → evaluate citations and abstention.
- Agents: structured model output → tools with explicit permissions → deterministic validation → error handling and observability.
- Fine-tuning: baseline → labeled examples → held-out split → train LoRA if needed → evaluate against baseline.
- Images/video/audio: model plus correct processing pipeline → verify output quality → measure memory and generation time.
- Deployment: local first → choose CPU/GPU/hosted only after measuring requirements; add monitoring, versioning and cost caps.

A model decision without a test is a hypothesis, not a result.
