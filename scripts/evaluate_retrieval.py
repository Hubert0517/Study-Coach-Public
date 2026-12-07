"""Reproducible retrieval-only evaluation; does NOT measure LLM answer correctness."""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from studycoach.knowledge import load_builtin
from studycoach.retrieval import KnowledgeIndex


def evaluate() -> dict:
    index = KnowledgeIndex(load_builtin(ROOT / "knowledge_base"))
    cases = json.loads((ROOT / "evaluation" / "retrieval_cases.json").read_text(encoding="utf-8"))
    details = []
    for case in cases:
        hits = index.search(case["query"], k=3)
        found = any(h.passage.source == case["expected_source"] for h in hits)
        details.append({"query": case["query"], "expected_source": case["expected_source"], "top3_sources": [h.passage.source for h in hits], "hit_at_3": found})
    return {"metric": "Source Hit@3 (offline retrieval only)", "cases": len(cases), "passed": sum(r["hit_at_3"] for r in details), "hit_at_3": round(sum(r["hit_at_3"] for r in details) / len(details), 4), "details": details}


if __name__ == "__main__":
    result = evaluate()
    output = ROOT / "evaluation" / "retrieval_results.json"
    output.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"Offline retrieval Source Hit@3: {result['passed']}/{result['cases']} = {result['hit_at_3']:.1%}")
    for row in result["details"]:
        if not row["hit_at_3"]:
            print("MISS:", row)
    print("Saved:", output)
