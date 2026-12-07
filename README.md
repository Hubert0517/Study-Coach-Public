# StudyCoach

StudyCoach is a local, upload-first learning workspace. It starts with **no preloaded notes or questions**. Upload your own files to search their contents and practise identifying the source of an excerpt.

## Team & Module Responsibilities

| Member | Module Focus |
|---|---|
| **Hubert0517** | Document parsing, metadata chunking & hybrid retrieval (`studycoach/knowledge.py`, `studycoach/retrieval.py`) |
| **Team Member 2** | Streamlit interface, session state management & LLM client integration (`app.py`, `studycoach/llm.py`, `prompts/qa_system.txt`) |
| **Team Member 3** | Quiz generation/validation, SQLite learning analytics & retrieval benchmark (`studycoach/quiz.py`, `studycoach/progress.py`, `prompts/quiz_system.txt`, `evaluation/`) |

The attribution describes original module responsibilities. The current application uses an offline, session-only workflow.

## Run locally

Requires Python 3.11 or later. From the project directory:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

On Windows, use `.venv\\Scripts\\python.exe` in place of `.venv/bin/python`. Open the local URL printed by Streamlit. Use a trusted computer and avoid making the server publicly accessible: this prototype has no authentication.

## Use

- Upload PDF, Markdown (`.md`), plain text (`.txt`), Word (`.docx`), or PowerPoint (`.pptx`) files in the sidebar. Each file is limited to 10 MB. PDFs and slides are limited to 100 pages or slides. PDF text must be selectable; scanned pages and images need OCR, which is not included. Convert older `.doc` and `.ppt` files to `.docx` and `.pptx` first. Text inside images and some complex Office objects may not be extracted.
- Ask a question to search uploaded text and see local source excerpts. Answers are extracts, not LLM-generated explanations; retrieval may miss relevant information.
- Upload at least two differently named documents to practise matching excerpts to their sources. Practice results are available for the current session. Changing the uploaded files clears chat and practice results.

## Privacy and storage

The app does not load files from `knowledge_base/` or `data/quiz_bank.json`, call an LLM provider, use a shared Streamlit content cache, or save new quiz results to SQLite. It ignores LLM API settings. Uploads, chat and results are held in server session memory; browser uploads travel to the Streamlit server, so run it locally rather than on an untrusted host. Streamlit session retention and process memory are not secure erasure guarantees. Streamlit telemetry is disabled in the repository configuration. Third-party packages and the host environment are outside this guarantee.

Existing files on disk, including `.env`, previous SQLite records, and locally generated sample data, are not deleted or opened by this workflow. Review and remove them separately if desired. Existing old Git clones, forks and caches may also retain previous history; see [PRIVACY_AUDIT.md](PRIVACY_AUDIT.md).

## Tests

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

The existing historical `test_core.py` suite expects the optional sample `knowledge_base/` and `data/quiz_bank.json` files; those files are not tracked. The privacy workspace tests can run without those samples:

```sh
python -m pytest -q tests/test_private_workspace.py
```

The legacy retrieval benchmark also expects local sample data; its results do not measure answer quality. The archived `scripts/make_presentation.py` generates an early prototype deck and does not describe the current workflow.
