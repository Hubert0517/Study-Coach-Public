import json
from pathlib import Path
import tempfile

import pytest

from studycoach.knowledge import load_builtin, parse_upload, split_text
from studycoach.retrieval import KnowledgeIndex
from studycoach.llm import reference_answer, answer_question
from studycoach.quiz import generate_quiz, grade_quiz, load_bank, parse_quiz_json
from studycoach.progress import save_result, summary, weak_topic, reset_progress

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def kb():
    return KnowledgeIndex(load_builtin(ROOT / "knowledge_base"))


def test_builtin_knowledge_base(kb):
    assert len(kb.passages) >= 8
    assert len({x.source for x in kb.passages}) == 8


@pytest.mark.parametrize("question, source", [
    ("How does A star search use heuristics?", "01_Search_Algorithms.md"),
    ("Explain minimax alpha beta pruning", "02_Adversarial_Search.md"),
    ("Calculate precision recall and f1", "06_Model_Evaluation.md"),
    ("What are neural network activation functions", "08_Neural_Networks.md"),
])
def test_hybrid_retrieval(kb, question, source):
    assert source in [h.passage.source for h in kb.search(question, k=3)]


def test_out_of_domain_rejection(kb):
    assert kb.search("zxqwv randomword 987654 nonexistent") == []


def test_split_and_citations():
    assert len(split_text("hello world " * 150)) >= 2
    assert parse_upload("class.txt", b"# Intro\n\nHello world content")[0].citation.startswith("class.txt")
    assert parse_upload("lesson.md", b"# Section\n\nExample info")[0].topic == "Section"


def test_pdf_upload():
    import fitz
    pdf = fitz.open()
    page = pdf.new_page()
    page.insert_text((50, 50), "A star search uses path cost and heuristic")
    passages = parse_upload("ai.pdf", pdf.tobytes())
    assert passages[0].location == "page 1"
    pdf.close()


def test_invalid_file_upload():
    with pytest.raises(ValueError):
        parse_upload("data.exe", b"danger")
    with pytest.raises(ValueError):
        parse_upload("blank.md", b"")


def test_offline_answer(kb, monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "")
    response = answer_question("Explain alpha beta pruning", kb)
    assert response["mode"] == "offline_reference"
    assert "Offline reference mode" in response["answer"]
    assert response["hits"]


def test_quiz_bank_and_grading(kb, monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "")
    bank = load_bank()
    assert len(bank) >= 24
    quiz = generate_quiz(kb, n=5, seed=123)
    assert quiz["mode"] == "curated_bank" and len(quiz["questions"]) == 5
    selections = [q["correct_index"] for q in quiz["questions"]]
    result = grade_quiz(quiz["questions"], selections)
    assert result["correct"] == 5


def test_quiz_json_validation():
    q = load_bank()[0]
    assert len(parse_quiz_json(json.dumps({"questions": [q]}), 1)) == 1
    with pytest.raises(ValueError):
        parse_quiz_json("{invalid", 1)
    with pytest.raises(ValueError):
        parse_quiz_json(json.dumps({"questions": [{**q, "options": ["same"] * 4}]}), 1)


def test_progress_sqlite():
    with tempfile.TemporaryDirectory() as temp:
        db = Path(temp) / "stats.sqlite3"
        selected = [q["correct_index"] for q in load_bank()[:2]]
        items = load_bank()[:2]
        results = grade_quiz(items, selected)
        save_result("student", results["feedback"], db)
        stats = summary("student", db)
        assert stats["attempted"] == 2
        assert stats["correct"] == 2
        assert weak_topic(stats)
        reset_progress("student", db)
        assert summary("student", db)["attempted"] == 0


def test_real_api_payload_shape_without_network(monkeypatch):
    from studycoach.llm import chat_completion, ProviderConfig
    calls = []
    class FakeResponse:
        def raise_for_status(self):
            pass
        def json(self):
            return {"choices": [{"message": {"content": "Alpha-beta pruning skips irrelevant branches [1]."}}]}
    def fake_post(url, **kwargs):
        calls.append((url, kwargs))
        return FakeResponse()
    monkeypatch.setattr("studycoach.llm.requests.post", fake_post)
    output = chat_completion("tutor", "alpha-beta pruning?", config=ProviderConfig("TEST_KEY", "http://localhost:1234/v1", "model-id", 10))
    assert "Alpha-beta pruning" in output
    assert calls[0][0] == "http://localhost:1234/v1/chat/completions"
    assert calls[0][1]["json"]["messages"][0]["role"] == "system"
    assert calls[0][1]["headers"]["Authorization"] == "Bearer TEST_KEY"


def test_unavailable_provider_degrades_with_warning(kb, monkeypatch):
    from studycoach.llm import APIError
    monkeypatch.setenv("LLM_API_KEY", "NON_REAL_KEY")
    def failure(*args, **kwargs):
        raise APIError("Temporary outage")
    monkeypatch.setattr("studycoach.llm.chat_completion", failure)
    result = answer_question("Explain minimax alpha beta pruning", kb)
    assert result["mode"] == "offline_reference"
    assert "outage" in result["warning"]


def test_each_curated_topic_has_at_least_three_questions(kb, monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "")
    for topic in {q["topic"] for q in load_bank()}:
        assert len(generate_quiz(kb, topic=topic, n=3, seed=42)["questions"]) == 3
