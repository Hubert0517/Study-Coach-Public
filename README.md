<<<<<<< HEAD
# StudyCoach — COMP4431 AI Learning Companion

StudyCoach is a domain-specific educational web application built with Streamlit for introductory Artificial Intelligence (`COMP4431`). It combines hybrid passage retrieval over course notes with an OpenAI-compatible language model interface to provide source-grounded Q&A, interactive multiple-choice quizzes, and local per-topic learning analytics. When no external API key is configured, the system operates in offline reference mode using extracted passages and a curated 27-question bank.

## Team & Module Responsibilities

| Member | Module Focus |
|---|---|
| **Hubert0517** | Document parsing, metadata chunking & hybrid retrieval (`studycoach/knowledge.py`, `studycoach/retrieval.py`) |
| **Team Member 2** | Streamlit interface, session state management & LLM client integration (`app.py`, `studycoach/llm.py`, `prompts/qa_system.txt`) |
| **Team Member 3** | Quiz generation/validation, SQLite learning analytics & retrieval benchmark (`studycoach/quiz.py`, `studycoach/progress.py`, `prompts/quiz_system.txt`, `evaluation/`) |

## Key Features

| Module | Implementation | Source Files |
|---|---|---|
| **Document Ingestion** | Parses `.pdf` (via PyMuPDF), `.md`, and `.txt` files (up to 10 MB / 100 pages) into ~850-character passages with 110-character overlap while preserving filenames and page/section metadata in memory. | `studycoach/knowledge.py` |
| **Hybrid Retrieval** | Ranks passages using a weighted combination of character n-gram TF-IDF (3–5 chars) and BM25 lexical scoring (`0.58 × cosine + 0.42 × normalized BM25`), filtering out low-overlap queries. | `studycoach/retrieval.py` |
| **Grounded Q&A** | Passes top-ranked passages and recent conversation context to an OpenAI-compatible `/chat/completions` endpoint; falls back to labelled source extracts (`offline_reference`) when offline. | `studycoach/llm.py`, `prompts/qa_system.txt` |
| **Practice Lab** | Generates JSON-validated 4-option MCQs grounded in retrieved excerpts (verifying option uniqueness, answer index bounds, and source attribution) or serves items from the 27-question offline bank. | `studycoach/quiz.py`, `prompts/quiz_system.txt`, `data/quiz_bank.json` |
| **Learning Analytics** | Persists quiz attempts in a local SQLite database (`data/progress.sqlite3`), aggregating per-topic accuracy and identifying the weakest topic for revision. | `studycoach/progress.py` |
| **Web Interface** | Four-tab Streamlit workspace (`AI Tutor`, `Practice Lab`, `Learning Analytics`, `About & Method`) with sidebar document upload and citation inspection. | `app.py`, `.streamlit/config.toml` |

## Quick Start

Requires **Python 3.11+**. Run the following commands from the project root directory (`app.py`):

**Windows (PowerShell):**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

**macOS / Linux:**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

The web interface opens at `http://localhost:8501`.

### Optional LLM API Configuration

To enable live LLM-generated answers (`llm_grounded`) and dynamic quiz generation (`llm_generated`), copy `.env.example` to `.env` and configure an OpenAI-compatible chat-completions endpoint:

```ini
LLM_API_KEY=your_api_key
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-4o-mini
LLM_TIMEOUT_SECONDS=35
```

`LLM_BASE_URL` specifies the API base URL before `/chat/completions`. Restart Streamlit after updating `.env`. Local `.env` credentials and `data/*.sqlite3` files are excluded via `.gitignore`.

## Project Structure

```text
app.py                           # Streamlit web interface
studycoach/
  ├── __init__.py                # Package metadata
  ├── knowledge.py               # PDF/Markdown/TXT parsing and chunking
  ├── retrieval.py               # Hybrid character n-gram TF-IDF + BM25 index
  ├── llm.py                     # OpenAI-compatible API client and extractive fallback
  ├── quiz.py                    # JSON quiz generation, validation, and grading
  └── progress.py                # Local SQLite learning progress store
knowledge_base/                  # Eight built-in AI topic study notes (.md)
prompts/                         # System prompts for Q&A and quiz generation
data/quiz_bank.json              # 27 offline multiple-choice questions
evaluation/                      # Retrieval benchmark dataset, output, and report
scripts/
  ├── evaluate_retrieval.py      # Offline retrieval benchmark runner
  └── make_presentation.py       # Archived early-draft slide generator (legacy)
docs/
  ├── TEAM_TASKS.md              # Team work allocation and development log
  └── DEMO_SCRIPT.md             # Live demonstration walkthrough outline
tests/test_core.py               # Automated pytest unit test suite
```

> **Note on `scripts/make_presentation.py`:** This script is an archived prototype utility used to generate an early draft of the slide layout. It does not reflect the final presentation deck and is not used by the application at runtime.

## Testing & Retrieval Benchmark

Install the development dependencies and run the test suite and retrieval benchmark:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
python scripts/evaluate_retrieval.py
```

- **Backend Unit Tests (`pytest`):** **16/16 passed** (`tests/test_core.py`), covering corpus loading, text splitting, in-memory PDF parsing, invalid upload rejection, out-of-domain query filtering, hybrid retrieval ranking, offline fallback, quiz JSON validation, grading, SQLite persistence, and mocked API error handling.
- **Offline Retrieval Benchmark (`scripts/evaluate_retrieval.py`):** **16/16 Source Hit@3 (100%)** on `evaluation/retrieval_cases.json` against the 8 built-in study notes (`evaluation/retrieval_results.json`).
  - **Scope of Metric:** `Source Hit@3` evaluates **document retrieval only** (whether the expected source file appears among the top 3 retrieved passages for each in-domain benchmark query). It does **not** measure end-to-end LLM answer accuracy, hallucination rates, or retrieval recall on arbitrary external PDFs. See `evaluation/RESULTS_AND_LIMITATIONS.md` for details.

## Technical Limitations

- **Retrieval Scope:** Ranking relies on sparse lexical and character n-gram similarity rather than dense neural embeddings; heavily paraphrased queries may yield lower retrieval scores.
- **PDF Parsing:** Requires selectable text (`PyMuPDF`); scanned image-only PDFs are not supported without external OCR.
- **LLM Output Verification:** Programmatic validation enforces quiz JSON schema and source filename matching, but does not guarantee factual correctness of model-generated explanations.
- **Local Storage:** Learning analytics are stored locally in SQLite (`data/progress.sqlite3`) keyed by learner profile name without multi-user authentication.
=======
# Study-Coach
>>>>>>> 0ee48f0116058f89a81b96adb6507c9a1afa62cc
