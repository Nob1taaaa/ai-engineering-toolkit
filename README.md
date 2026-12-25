# AI Engineering Toolkit

> **From project idea to an AI system you can actually test.**

An agent-ready engineering handbook for choosing the right models, identifying useful AI capabilities, building a baseline, and evaluating the result before deployment.

[![Python](https://img.shields.io/badge/Python-recipes-3776AB?logo=python&logoColor=white)](recipes/)
[![Hugging Face](https://img.shields.io/badge/Hugging%20Face-ecosystem-FFD21E?logo=huggingface&logoColor=black)](https://huggingface.co/)
[![AI Agents](https://img.shields.io/badge/AGENTS.md-ready-222222)](AGENTS.md)

**[Quick start](#start-a-new-ai-project-in-60-seconds) · [Feature discovery](FEATURE_DISCOVERY.md) · [Model decisions](MODEL_DECISION.md) · [Recipes](recipes/) · [Library catalog](#hugging-face-engineering-library-map)**

## Flagship implementation: AI Agent Reliability Lab

**[Explore the working lab](reliability-lab/)** — a dependency-free Python fault-injection harness for tool calling, timeouts, idempotency, retries, protocol validation and recovery. Includes 22 regression tests, 14 scripted scenarios and reproducible local benchmarks.

## Interview notebooks (separate repository)

All three PDFs are now stored together in [AI Engineering Interview Notes](https://github.com/Nob1taaaa/ai-engineering-interview-notes). This Toolkit contains the project code, recipes and engineering workflow.

### LLMs & Hugging Face

📖 **[Hugging Face AI Engineering Interview Notebook (PDF)](https://github.com/Nob1taaaa/ai-engineering-interview-notes/blob/main/Hugging-Face-Interview-Notebook.pdf)** — 25 printable pages with illustrated notes, diagrams, Python reference recipes, 46 interview questions, worked metrics, and clickable official references.

### AI Agents & orchestration

🤖 **[AI Agents Interview Notebook (PDF)](https://github.com/Nob1taaaa/ai-engineering-interview-notes/blob/main/AI-Agents-Interview-Notebook.pdf)** — 25 printable pages with architecture sketches, memory cues, 48 interview Q&A, Python reference recipes, and official documentation links.

Study path: model + harness → tool calling → state and memory → planning → multi-agent patterns → MCP → approvals, evaluation and deployment. A separate NVIDIA NOCA case study connects the theory to a real computer-use agent system.

| Reference | Use it for |
|:---|:---|
| [LangChain](https://github.com/langchain-ai/langchain) · [Agents docs](https://docs.langchain.com/oss/python/langchain/agents) | Model/tool integration and standard agent loops. |
| [LangGraph](https://github.com/langchain-ai/langgraph) | Stateful graphs, routing, persistence and durable workflows. |
| [Pydantic AI](https://github.com/pydantic/pydantic-ai) | Typed agents, tools, validated outputs and evaluations. |
| [MCP](https://github.com/modelcontextprotocol) | Standard protocol for connecting applications to external capabilities. |
| [NVIDIA NOCA](https://github.com/NVIDIA/NOCA) · [Agent architecture](https://docs.nvidia.com/noca/docs/how-it-works/agent) | Research-grade computer-use agent, roles, sandbox, model router and controllers. |

**Engineering principle:** start with a single bounded agent or deterministic workflow; add other agents only when specialization, independent tasks, or measured performance justify the extra coordination. The notebook's provider-backed code samples are educational reference recipes, not production-tested implementations.

### System Design & AI systems

🏗️ **[System Design Interview Notebook (PDF)](https://github.com/Nob1taaaa/ai-engineering-interview-notes/blob/main/System-Design-Interview-Notebook.pdf)** — 50 printable pages, 49 architecture visuals, 96 interview Q&A, 5 code cards and clickable references.

Study path: requirements and estimates → network and APIs → database, consistency and caching → queues, reliability, security and observability → industry cases (IRCTC-like booking, Zomato tracking, UPI-like payments, Netflix CDN, Black Friday and startup scaling) → LLM inference serving, RAG and agent systems.

[System Design Primer](https://github.com/donnemartin/system-design-primer) · [Google SRE monitoring](https://sre.google/sre-book/monitoring-distributed-systems/) · [OWASP API security](https://owasp.org/www-project-api-security/). Company examples distinguish publicly documented practices from illustrative interview designs.

## Toolkit at a glance

![AI Engineering Toolkit capability map: model discovery, inference, fine-tuning, RAG and agents, evaluation, and deployment](assets/toolkit-architecture.svg)

**Choose only the capabilities your project needs.** Fine-tuning, retrieval and agents are optional techniques, not mandatory steps. The [library catalog](#hugging-face-engineering-library-map) links to the tools; [Feature discovery](FEATURE_DISCOVERY.md) and [Model decisions](MODEL_DECISION.md) help you decide what to use. The first working recipe is sentiment classification; other capabilities are reference paths, not yet tested recipes.

## How it works

```mermaid
flowchart LR
    A[Project brief or existing code] --> B[Identify valuable AI capabilities]
    B --> C[Compare models and architecture]
    C --> D[Build a lightweight baseline]
    D --> E[Evaluate quality, latency and cost]
    E --> F{Meets requirements?}
    F -->|Yes| G[Integrate and deploy]
    F -->|No| C
```

| Start here | What you get |
|:---|:---|
| [PROJECT_BRIEF.md](PROJECT_BRIEF.md) | Turn a raw idea into clear engineering requirements. |
| [FEATURE_DISCOVERY.md](FEATURE_DISCOVERY.md) | Find high-value AI upgrades for an existing application. |
| [AGENTS.md](AGENTS.md) | Give a coding assistant a model-selection and evaluation workflow. |
| [MODEL_DECISION.md](MODEL_DECISION.md) | Preserve model comparisons, trade-offs, and evaluation evidence. |
| [recipes/](recipes/) | Small code examples you can adapt, with verification status. |

**Philosophy:** choose the smallest model or simplest approach that solves the real problem. Measure before scaling. Document the decisions, not just the code.


**Using this repository with an AI assistant:** Share the repository and ask: “Read [AGENTS.md](AGENTS.md) first. Given my project requirements, recommend a model and explain trade-offs. Use the model catalog below, verify current model cards, and provide a minimal reproducible starter.”

## Upgrade an existing project

Already have a website, dashboard, app or API? Use [FEATURE_DISCOVERY.md](FEATURE_DISCOVERY.md) with its README/source tree. The assistant will identify useful AI features, compare implementation options, recommend the best next experiment and explain how to measure its value.

## Start a new AI project in 60 seconds

1. Copy [PROJECT_BRIEF.md](PROJECT_BRIEF.md) into your preferred AI assistant and fill in your project constraints.
2. Tell the assistant to read [AGENTS.md](AGENTS.md), then propose an architecture and compare models with verified sources.
3. Save the recommendation in [MODEL_DECISION.md](MODEL_DECISION.md). Record why you picked it and what to evaluate.
4. Run a small baseline before building the product.

```bash
git clone https://github.com/Nob1taaaa/ai-engineering-toolkit.git
cd ai-engineering-toolkit
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python recipes/sentiment_pipeline.py
```

This CPU example downloads a pretrained model (about 268 MB). No API key or hosted inference service is required. The core inference was verified in Colab; the standalone script is provided for reuse.

## Official Hugging Face repositories

| Repository | Use it for |
|---|---|
| [huggingface_hub](https://github.com/huggingface/huggingface_hub) | Find models and datasets, download files, access the Hub from Python or CLI. |
| [Transformers](https://github.com/huggingface/transformers) | Load models, inference, classification, generation and fine-tuning. |
| [Transformers examples](https://github.com/huggingface/transformers/tree/main/examples) | Task-specific training and inference recipes. |
| [LLM Course](https://huggingface.co/learn/llm-course/) | Learn the concepts and follow the chapters. |
| [Course notebooks](https://github.com/huggingface/notebooks) | Run the course code in Colab. |

## Existing tools to build on

- [Hugging Face Skills](https://github.com/huggingface/skills) — official reusable agent skills; use these for supported Hub, training, evaluation and deployment workflows instead of reinventing them.
- [Hugging Face Best Model Finder](https://github.com/huggingface/skills/blob/main/skills/huggingface-best/SKILL.md) — model discovery and benchmark-based comparison.
- [llmfit](https://github.com/AlexsJones/llmfit) — estimates which local LLMs fit the available hardware.

This handbook complements these tools with a concise project decision workflow, documented choices and reproducible examples. It is not a replacement for official tools or a claim that model selection is new.

## Choose a model for a project

1. Identify the task: text generation, classification, embeddings, speech or images.
2. Check the model card, license, language coverage, RAM and hardware requirements.
3. Test a few representative inputs and measure latency, quality and memory before committing.
4. Use the recommended library. Transformers handles many text, vision and audio tasks; Diffusers is often used for image/video generation; GGUF models can run via llama.cpp.

## Find models from Python

```python
from huggingface_hub import HfApi

api = HfApi()
for model in api.list_models(filter="text-classification", limit=5):
    print(model.id)
```

## Inside a Transformer pipeline

```mermaid
flowchart LR
    T["Raw text"] --> TK["Tokenizer"]
    TK --> I["Token IDs + attention mask"]
    subgraph M["Full model"]
        direction LR
        E["Embeddings"] --> L["Transformer layers<br/>Attention + feed-forward"]
        L --> H["Contextual hidden states"]
        H --> HD["Task-specific head"]
    end
    I --> E
    HD --> S["Logits / raw scores"]
    S --> P["Softmax + label mapping"]
    P --> O["Final prediction"]
```

This diagram shows a classifier. Text-generation models use a language-model head to predict the next token, repeat generation, and decode token IDs into text. The tokenizer is outside the model, and the output processing depends on the task.

## Working example: behind the pipeline

Install: `pip install transformers torch huggingface_hub`

```python
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch

checkpoint = "distilbert/distilbert-base-uncased-finetuned-sst-2-english"
text = ["The website is amazing!", "The website is too slow."]

tokenizer = AutoTokenizer.from_pretrained(checkpoint)
inputs = tokenizer(text, padding=True, truncation=True, return_tensors="pt")
print("Token IDs:", inputs["input_ids"])

model = AutoModelForSequenceClassification.from_pretrained(checkpoint)
model.eval()
with torch.no_grad():
    logits = model(**inputs).logits
print("Logits:", logits)

probs = torch.softmax(logits, dim=-1)
for sentence, row in zip(text, probs):
    idx = row.argmax().item()
    print(sentence, model.config.id2label[idx], f"{row[idx]:.2%}")
```

Verified in Colab: POSITIVE 99.99%, NEGATIVE 99.98% (confidence, not guaranteed accuracy).

## More useful tools

- [Datasets](https://github.com/huggingface/datasets) — prepare data.
- [Diffusers](https://github.com/huggingface/diffusers) — image and video model pipelines.
- [PEFT](https://github.com/huggingface/peft) — parameter-efficient fine-tuning.
- [llama.cpp](https://github.com/ggml-org/llama.cpp) — local GGUF inference.

Keep API tokens and private data out of this repository. Download model weights only when required.


## Hugging Face engineering library map

| Stage | Repository | Use it for |
|---|---|---|
| Discovery | [Models](https://huggingface.co/models), [Datasets](https://huggingface.co/datasets), [Spaces](https://huggingface.co/spaces) | Browse models, datasets and live demos. |
| Tokenization | [tokenizers](https://github.com/huggingface/tokenizers) | Tokenize text and train vocabularies. |
| Embeddings and RAG | [sentence-transformers](https://github.com/huggingface/sentence-transformers) | Semantic search, similarity, and reranking. |
| Fine-tuning | [PEFT](https://github.com/huggingface/peft), [TRL](https://github.com/huggingface/trl) | LoRA, supervised fine-tuning and preference training. |
| Training hardware | [accelerate](https://github.com/huggingface/accelerate) | Device placement and distributed training. |
| Optimization | [optimum](https://github.com/huggingface/optimum) | Optimize inference for supported hardware. |
| Evaluation | [evaluate](https://github.com/huggingface/evaluate), [lighteval](https://github.com/huggingface/lighteval) | Metrics and LLM benchmarks. |
| Weight format | [safetensors](https://github.com/huggingface/safetensors) | Store and load tensor weights. |
| Agents | [smolagents](https://github.com/huggingface/smolagents) | Build tool-using AI agents. |
| UI | [Gradio](https://github.com/gradio-app/gradio) | Build interactive model demos and Spaces. |
| Serving | [Inference Providers](https://huggingface.co/docs/inference-providers/index), [vLLM](https://github.com/vllm-project/vllm) | API inference and self-hosted serving. Check cost/hardware first. |

## Project starter: choose a task

Use these pipeline tags with the Hub search example above:

| Goal | Pipeline tag |
|---|---|
| Chat / text generation | text-generation |
| Sentiment, spam, categories | text-classification |
| Semantic search | feature-extraction |
| Speech recognition | automatic-speech-recognition |
| Speech generation | text-to-speech |
| Image classification | image-classification |
| Generate images | text-to-image |
| Visual question answering | image-text-to-text |
| Generate videos | text-to-video |

## Documentation

- [All Hugging Face docs](https://huggingface.co/docs)
- [Course source](https://github.com/huggingface/course)
- [Transformers task recipes](https://huggingface.co/docs/transformers/tasks)
- [Hub SDK](https://huggingface.co/docs/huggingface_hub)
- [Agents Course](https://huggingface.co/learn/agents-course/)

For each new project: choose task → search model → check model card and license → test locally → benchmark and evaluate → deploy only when it works. For machines with 8 GB RAM, start with smaller models or quantized GGUFs; use free Colab when available for heavier experiments.

## Contributing

Useful contributions include task recipes, reproducible model comparisons, evaluation cases and clearer explanations. Cite official sources, disclose what you tested, and keep changes focused. Do not submit model weights, secrets or private datasets.
