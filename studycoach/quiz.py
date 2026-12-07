"""Validated LLM quiz generation, curated offline bank and scoring."""
from __future__ import annotations

from pathlib import Path
import json
import random
import re

from .llm import APIError, ProviderConfig, chat_completion
from .retrieval import KnowledgeIndex

BASE = Path(__file__).resolve().parents[1]


def validate_question(data: dict) -> dict:
    if not isinstance(data, dict):
        raise ValueError("Question must be an object")
    question = str(data.get("question", "")).strip()
    options = data.get("options")
    correct = data.get("correct_index")
    explanation = str(data.get("explanation", "")).strip()
    if not question or not isinstance(options, list) or len(options) != 4:
        raise ValueError("A quiz question needs a question and four options")
    if any(not isinstance(o, str) or not o.strip() for o in options) or len({o.strip().lower() for o in options}) != 4:
        raise ValueError("Quiz options must be non-empty and distinct")
    if type(correct) is not int or not 0 <= correct < 4:
        raise ValueError("correct_index must be an integer in [0,3]")
    if not explanation:
        raise ValueError("A quiz question needs an explanation")
    return {
        "question": question,
        "options": [o.strip() for o in options],
        "correct_index": correct,
        "explanation": explanation,
        "topic": str(data.get("topic") or "AI Fundamentals")[:80],
        "source": str(data.get("source") or "Unspecified")[:120],
    }


def parse_quiz_json(raw: str, count: int) -> list[dict]:
    # Allow code fences only as a tolerance for imperfect providers.
    cleaned = re.sub(r"^\s*```(?:json)?\s*|\s*```\s*$", "", raw.strip(), flags=re.IGNORECASE)
    try:
        obj = json.loads(cleaned)
        items = obj.get("questions") if isinstance(obj, dict) else None
        if not isinstance(items, list) or len(items) != count:
            raise ValueError("The model did not generate the requested question count")
        validated = [validate_question(item) for item in items]
        if len({item["question"].lower() for item in validated}) != len(validated):
            raise ValueError("Duplicate generated questions")
        return validated
    except (json.JSONDecodeError, TypeError) as e:
        raise ValueError("Invalid quiz response JSON") from e


def load_bank() -> list[dict]:
    return [validate_question(q) for q in json.loads((BASE / "data" / "quiz_bank.json").read_text(encoding="utf-8"))]


def generate_quiz(index: KnowledgeIndex, topic: str = "Mixed Topics", n: int = 5, difficulty: str = "Intermediate", seed: int | None = None) -> dict:
    if not 1 <= n <= 10:
        raise ValueError("n must be from 1 to 10")
    config = ProviderConfig.from_env()
    if config.enabled:
        # Ground generated questions in retrieved passages, not arbitrary model memory.
        hits = index.search(topic if topic != "Mixed Topics" else "AI machine learning search game probability classification evaluation", k=8)
        if hits:
            excerpts = "\n\n".join(f"Source: {h.passage.citation}\n{h.passage.text[:700]}" for h in hits)
            prompt = f"Topic: {topic}\nDifficulty: {difficulty}\nQuestion count: {n}\nDocument excerpts:\n{excerpts}"
            try:
                raw = chat_completion((BASE / "prompts" / "quiz_system.txt").read_text(encoding="utf-8"), prompt, temperature=0.4, max_tokens=2400, config=config)
                questions = parse_quiz_json(raw, n)
                # Ensure generated questions only cite sources present in the retrieved hits.
                allowed = {h.passage.source for h in hits}
                if any(q["source"] not in allowed for q in questions):
                    raise ValueError("Generated quiz referenced a source not present in retrieved documents")
                return {"questions": questions, "mode": "llm_generated", "warning": None}
            except (APIError, ValueError) as e:
                warning = f"Live quiz generation unavailable ({str(e)[:150]}). Using curated bank."
        else:
            warning = "Could not retrieve suitable reference material for a generated quiz. Using curated bank."
    else:
        warning = None
    bank = load_bank()
    pool = [q for q in bank if topic == "Mixed Topics" or q["topic"] == topic]
    if len(pool) < n:
        # Show a clear error rather than silently generating off-topic questions.
        raise ValueError(f"Only {len(pool)} curated questions for '{topic}'; choose fewer questions or a different topic.")
    rng = random.Random(seed)
    selected = rng.sample(pool, n)
    return {"questions": selected, "mode": "curated_bank", "warning": warning}


def grade_quiz(questions: list[dict], selected: list[int | None]) -> dict:
    if len(questions) != len(selected):
        raise ValueError("Answers count does not match questions")
    feedback = []
    for q, answer in zip(questions, selected):
        right = answer == q["correct_index"]
        feedback.append({"topic": q["topic"], "correct": right, "answer": answer, "expected": q["correct_index"], "explanation": q["explanation"], "source": q["source"], "question": q["question"], "options": q["options"]})
    return {"correct": sum(int(item["correct"]) for item in feedback), "total": len(feedback), "feedback": feedback}
