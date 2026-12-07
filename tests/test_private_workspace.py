from pathlib import Path
from streamlit.testing.v1 import AppTest


def test_blank_workspace_even_if_api_is_configured(monkeypatch):
    monkeypatch.setenv('LLM_API_KEY', 'not-a-real-key')
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / 'app.py')).run()
    assert not app.exception
    metrics = {m.label: m.value for m in app.metric}
    assert metrics['Knowledge passages'] == '0'
    assert metrics['Sources'] == '0'
    assert metrics['Questions practised'] == '0'
    assert any('offline' in c.value.lower() for c in app.caption)
    assert not any('api connected' in m.value.lower() for m in app.markdown)


def test_office_documents_are_parsed_in_memory():
    from io import BytesIO
    from docx import Document
    from pptx import Presentation
    from studycoach.knowledge import parse_upload

    word = Document()
    word.add_paragraph('Bayesian inference updates a prior.')
    buf = BytesIO()
    word.save(buf)
    passages = parse_upload('notes.docx', buf.getvalue())
    assert 'Bayesian inference' in passages[0].text

    slides = Presentation()
    slide = slides.slides.add_slide(slides.slide_layouts[1])
    slide.shapes.title.text = 'Search algorithms'
    slide.placeholders[1].text = 'A star uses a heuristic.'
    buf = BytesIO()
    slides.save(buf)
    passages = parse_upload('lecture.pptx', buf.getvalue())
    assert any('heuristic' in p.text and p.location == 'slide 1' for p in passages)


def test_invalid_office_and_legacy_formats_rejected():
    import pytest
    from studycoach.knowledge import parse_upload
    for filename, content in [('bad.docx', b'not a zip'), ('old.doc', b'legacy'), ('old.ppt', b'legacy')]:
        with pytest.raises(ValueError):
            parse_upload(filename, content)


def test_expanded_office_archive_limit():
    import pytest
    from io import BytesIO
    from zipfile import ZIP_DEFLATED, ZipFile
    from studycoach.knowledge import parse_upload
    buf = BytesIO()
    with ZipFile(buf, 'w', ZIP_DEFLATED) as archive:
        archive.writestr('large.xml', b'x' * (51 * 1024 * 1024))
    with pytest.raises(ValueError, match='too large'):
        parse_upload('large.docx', buf.getvalue())


def test_uploaded_text_can_be_searched_locally_without_network(monkeypatch):
    from studycoach.knowledge import parse_upload
    from studycoach.retrieval import KnowledgeIndex
    from studycoach.llm import reference_answer
    import requests

    def blocked(*args, **kwargs):
        raise AssertionError('A network request was attempted')
    monkeypatch.setattr(requests, 'post', blocked)
    passages = parse_upload('lecture.md', b'# Biology\n\nMitochondria produce cellular energy through respiration.')
    hits = KnowledgeIndex(passages).search('mitochondria cellular energy')
    assert hits and hits[0].passage.source == 'lecture.md'
    assert 'mitochondria' in reference_answer('mitochondria cellular energy', hits).lower()
