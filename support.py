"""Retrieval and grounded response drafting. No real support actions are performed."""
import json
import os
import re
import urllib.error
import urllib.request
from pathlib import Path

ARTICLES = json.loads(Path(__file__).with_name("knowledge.json").read_text())


def retrieve(question):
    tokens = set(re.findall(r"[a-z]+", question.lower()))
    def score(article):
        return max((len(tokens & set(re.findall(r"[a-z]+", phrase))) / max(1, len(phrase.split())) for phrase in article["keywords"]), default=0)
    article = max(ARTICLES, key=score)
    return article if score(article) >= 0.5 else None


def draft(question):
    article = retrieve(question)
    if not article:
        return {"reply": "I couldn't find an approved answer. Please contact a support agent.", "source": None, "mode": "handoff"}
    source = {"id": article["id"], "title": article["title"]}
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        return {"reply": article["answer"], "source": source, "mode": "local"}
    body = json.dumps({"model": os.getenv("VOICE_MODEL", "gpt-4.1-mini"),
                       "instructions": "You are a support assistant. Answer only from the supplied approved article. Do not claim to perform actions. If insufficient, say a human is needed. Keep the answer under 70 words.",
                       "input": f"Customer: {question}\nApproved article: {article['answer']}"}).encode()
    request = urllib.request.Request("https://api.openai.com/v1/responses", data=body,
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            result = json.load(response)
        text = "".join(part.get("text", "") for item in result.get("output", []) for part in item.get("content", []) if part.get("type") == "output_text")
        if not text.strip():
            raise ValueError("Empty model output")
        return {"reply": text.strip(), "source": source, "mode": "model"}
    except (urllib.error.URLError, TimeoutError, ValueError, KeyError):
        return {"reply": article["answer"], "source": source, "mode": "local_fallback"}
