"""Health Education Agent: answers common health questions.

Retrieval is keyword based with a small TF-IDF style score over the
curated knowledge base in data/knowledge_base.json. Every answer comes
from one entry and carries that entry's source, so the user can see
where the information came from. If no entry matches well enough, the
agent says so instead of guessing.
"""

import json
import math
import os
import re

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "knowledge_base.json")

MIN_SCORE = 1.5

STOPWORDS = {
    "what", "is", "the", "a", "an", "of", "to", "do", "i", "my", "how",
    "should", "can", "and", "for", "in", "on", "at", "with", "me", "you",
    "your", "it", "its", "this", "that", "there", "are", "was", "were",
    "be", "been", "have", "has", "had", "will", "would", "could", "if",
    "when", "why", "who", "which", "please", "tell", "about", "get",
    "give", "know", "need", "want", "am", "are", "or", "so", "but",
    # Common Urdu words that carry no topic meaning.
    "کا", "کی", "کے", "کو", "ہے", "ہیں", "ہو", "ہوں", "تو", "کیا",
    "میں", "سے", "پر", "اور", "نے", "کرنا", "کریں", "کروں", "کرے",
    "چاہیے", "کیسے", "یہ", "وہ", "بھی", "نہیں", "مجھے", "اگر", "جب",
}


def _load():
    with open(DATA_PATH, encoding="utf-8") as f:
        return json.load(f)["entries"]


def _entry_text(entry):
    text = " ".join(entry["keywords"]) + " " + entry["question"]
    if entry.get("question_urdu"):
        text += " " + entry["question_urdu"]
    return text


def _tokens(text):
    # Latin letters for English and Roman Urdu, plus Urdu script
    # letters (Arabic letter ranges only, so punctuation such as
    # the Urdu question mark does not stick to a word and form a
    # false token).
    pattern = (r"[a-z]+|[\u0621-\u064a\u066e-\u06d3\u06fa-\u06fc"
               r"\u06ff\u0750-\u077f\ufb50-\ufdff\ufe70-\ufeff]+")
    return [t for t in re.findall(pattern, text.lower()) if t not in STOPWORDS]


def _idf(entries):
    doc_count = len(entries)
    freq = {}
    for entry in entries:
        seen = set(_tokens(_entry_text(entry)))
        for token in seen:
            freq[token] = freq.get(token, 0) + 1
    return {token: math.log(doc_count / count) for token, count in freq.items()}


def answer(question, lang="en"):
    """Find the best matching entry and return its answer with source.

    Returns a dict with found (bool), answer, answer_urdu, source and
    score. lang is 'en' or 'ur' and picks which answer text is shown.
    """
    entries = _load()
    idf = _idf(entries)
    query_tokens = _tokens(question)

    best = None
    best_score = 0.0
    for entry in entries:
        entry_tokens = set(_tokens(_entry_text(entry)))
        score = 0.0
        for token in set(query_tokens):
            if token in entry_tokens:
                score += idf.get(token, 0.0)
        # small bonus for an exact keyword phrase match
        for keyword in entry["keywords"]:
            if keyword.lower() in question.lower():
                score += 0.5
        if score > best_score:
            best_score = score
            best = entry

    if best is None or best_score < MIN_SCORE:
        return {
            "found": False,
            "score": round(best_score, 2),
            "answer": "I do not have a reliable answer for that question yet. Please ask a doctor or a pharmacist.",
            "answer_urdu": "اس سوال کا میرے پاس ابھی قابل اعتماد جواب نہیں ہے۔ براہ کرم ڈاکٹر یا فارماسسٹ سے پوچھیں۔",
            "source": None,
        }

    text = best["answer_urdu"] if lang == "ur" else best["answer"]
    return {
        "found": True,
        "score": round(best_score, 2),
        "answer": text,
        "answer_urdu": best["answer_urdu"],
        "source": best["source"],
        "question": best["question"],
    }


def list_topics():
    return [e["question"] for e in _load()]
