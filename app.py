"""Local, session-only StudyCoach workspace."""
from __future__ import annotations

import hashlib
import random

import streamlit as st

from studycoach.knowledge import parse_upload
from studycoach.llm import reference_answer
from studycoach.retrieval import KnowledgeIndex

st.set_page_config(page_title="StudyCoach", page_icon="✦", layout="wide")
for key, default in (("chat", []), ("answers", []), ("quiz", None), ("upload_stamp", None)):
    if key not in st.session_state:
        st.session_state[key] = default

with st.sidebar:
    st.title("StudyCoach")
    st.caption("Offline · Session only")
    st.caption("No learning materials are loaded until you upload them. Closing the session clears its in-memory workspace.")
    files = st.file_uploader(
        "Upload study materials", type=["pdf", "md", "txt", "docx", "pptx"],
        accept_multiple_files=True,
        help="PDF, Markdown, text, Word .docx or PowerPoint .pptx; maximum 10 MB per file.",
    )
    st.caption("Older .doc and .ppt files must first be converted to .docx or .pptx.")
    if st.button("Clear chat"):
        st.session_state.chat = []
        st.rerun()

passages, errors, fingerprints = [], [], []
for file in files or []:
    content = file.getvalue()
    fingerprints.append((file.name, hashlib.sha256(content).hexdigest()))
    try:
        passages.extend(parse_upload(file.name, content))
    except ValueError as exc:
        errors.append(f"{file.name}: {exc}")
if st.session_state.upload_stamp != tuple(fingerprints):
    st.session_state.upload_stamp = tuple(fingerprints)
    st.session_state.chat = []
    st.session_state.quiz = None
    st.session_state.answers = []
index = KnowledgeIndex(passages) if passages else None
sources = sorted({p.source for p in passages})

st.title("Your private study workspace")
st.caption("Offline reference mode: uploaded content stays in this app session and is not sent to an LLM provider.")
for error in errors:
    st.warning(error)
a, b, c = st.columns(3)
a.metric("Knowledge passages", len(passages))
b.metric("Sources", len(sources))
c.metric("Questions practised", len(st.session_state.answers))
chat, practice, analytics, about = st.tabs(["AI Tutor", "Practice Lab", "Learning Analytics", "About"])

with chat:
    if not index:
        st.info("Upload a document to start searching your notes.")
    for message in st.session_state.chat:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    query = st.chat_input("Ask about your uploaded materials", disabled=index is None)
    if query and index:
        answer = reference_answer(query, index.search(query, 4))
        st.session_state.chat.extend([{"role": "user", "content": query}, {"role": "assistant", "content": answer}])
        st.rerun()

with practice:
    st.subheader("Source recognition practice")
    st.caption("Match an excerpt to its source. Upload at least two differently named documents to practise.")
    if len(sources) < 2:
        st.info("Upload at least two documents to generate a local question.")
    else:
        if st.button("Generate question"):
            passage = random.choice(passages)
            options = sources.copy()
            random.shuffle(options)
            st.session_state.quiz = {"text": passage.text[:400], "source": passage.source, "options": options, "answered": False}
        quiz = st.session_state.quiz
        if quiz:
            st.markdown("**Which document contains this excerpt?**")
            st.quote(quiz["text"])
            with st.form("source_question"):
                selected = st.radio("Source", quiz["options"], index=None)
                submitted = st.form_submit_button("Check answer")
            if submitted and selected is None:
                st.warning("Choose an answer first.")
            elif submitted and not quiz["answered"]:
                quiz["answered"] = True
                quiz["correct"] = selected == quiz["source"]
                st.session_state.answers.append(quiz["correct"])
                st.rerun()
            if quiz["answered"]:
                st.success("Correct!") if quiz["correct"] else st.info("Correct source: " + quiz["source"])

with analytics:
    answers = st.session_state.answers
    st.subheader("Learning Analytics")
    if answers:
        st.metric("Session accuracy", f"{sum(answers) / len(answers):.0%}")
        if st.button("Clear session results"):
            st.session_state.answers = []
            st.session_state.quiz = None
            st.rerun()
    else:
        st.info("No practice results in this session.")

with about:
    st.write("All searches and source recognition questions run locally. Uploaded files, chat and results are held in session memory; this app does not save them to its database or send them to an LLM provider.")
    st.write("PDFs must contain selectable text. Images, scanned pages, and old .doc/.ppt files are not supported. Use this app locally on a trusted computer; it has no user authentication.")
