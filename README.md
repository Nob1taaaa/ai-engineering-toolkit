# AI Engineering Toolkit

My personal starting point for finding, selecting and running AI models in new projects.

## Official Hugging Face repositories

| Repository | Use it for |
|---|---|
| [huggingface_hub](https://github.com/huggingface/huggingface_hub) | Find models and datasets, download files, access the Hub from Python or CLI. |
| [Transformers](https://github.com/huggingface/transformers) | Load models, inference, classification, generation and fine-tuning. |
| [Transformers examples](https://github.com/huggingface/transformers/tree/main/examples) | Task-specific training and inference recipes. |
| [LLM Course](https://huggingface.co/learn/llm-course/) | Learn the concepts and follow the chapters. |
| [Course notebooks](https://github.com/huggingface/notebooks) | Run the course code in Colab. |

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
