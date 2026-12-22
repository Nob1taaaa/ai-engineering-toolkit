"""Small CPU sentiment pipeline. Requires transformers and torch.
Core flow tested in Colab using two example reviews.
"""
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch

CHECKPOINT = "distilbert/distilbert-base-uncased-finetuned-sst-2-english"

def main():
    texts = ["The website is amazing!", "The website is too slow."]
    tokenizer = AutoTokenizer.from_pretrained(CHECKPOINT)
    inputs = tokenizer(texts, padding=True, truncation=True, return_tensors="pt")
    print("Token IDs:", inputs["input_ids"])
    model = AutoModelForSequenceClassification.from_pretrained(CHECKPOINT)
    model.eval()
    with torch.no_grad():
        logits = model(**inputs).logits
    print("Logits:", logits)
    for text, row in zip(texts, torch.softmax(logits, dim=-1)):
        idx = row.argmax().item()
        print(text, "->", model.config.id2label[idx], f"{row[idx]:.2%}")

if __name__ == "__main__":
    main()
