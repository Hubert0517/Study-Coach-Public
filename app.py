"""COMP4431 StudyCoach — run: streamlit run app.py

University education is the selected application domain. This is a prototype,
not a public multi-user service or a substitute for lecturer-provided materials.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

import pandas as pd
import streamlit as st

from studycoach.knowledge import load_builtin, parse_upload
from studycoach.llm import ProviderConfig, answer_question
from studycoach.progress import init_db, reset_progress, save_result, summary, weak_topic
from studycoach.quiz import generate_quiz, grade_quiz, load_bank
from studycoach.retrieval import KnowledgeIndex

ROOT = Path(__file__).resolve().parent

st.set_page_config(page_title="StudyCoach · AI Learning Companion", page_icon="✦", layout="wide", initial_sidebar_state="expanded")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"], [data-testid="stAppViewContainer"] {font-family:'DM Sans', sans-serif;}
.stApp {background: radial-gradient(ellipse at 72% 2%, rgba(108,74,163,.19), transparent 40%),#0A1020;}
[data-testid="stSidebar"] {background: #0e1729; border-right:1px solid #26324b;}
.block-container {max-width:1150px; padding-top:2.3rem; padding-bottom:3rem;}
h1,h2,h3 {letter-spacing:-.045em;}
h1 {font-size:2.45rem !important;}
small,.stCaption{color:#9AABC6;}
div[data-testid="stMetric"] {background:#121e33; border:1px solid #26344f; padding:20px; border-radius:16px;}
div[data-testid="stMetricLabel"] {color:#afbdd5;}
div[data-testid="stChatMessage"] {border:1px solid #26344d; border-radius:14px; background:#111a2d;}
.stButton button {border-radius:11px; font-weight:600; border-color:#485579;}
.stButton button[kind="primary"],.stFormSubmitButton button[kind="primary"] {background:linear-gradient(115deg,#8160F3,#5e70e8); border:0; color:#fff;}
[data-testid="stTabs"] [data-baseweb="tab"] {font-size:15px; font-weight:700;}
[data-testid="stExpander"] {border-color:#293653; border-radius:12px;}
.brand {font-weight:800; font-size:22px; letter-spacing:-.06em; color:#e8e9ff;}
.dot {color:#a78bfa; margin-right:6px;}
.hero-badge {display:inline-flex; align-items:center; border:1px solid #534b84; color:#c4b5fd; background:#201c3c; border-radius:999px; padding:5px 12px; font-size:12px; font-weight:700; letter-spacing:.05em; text-transform:uppercase;}
.hero-sub {color:#aab8cf; font-size:16px; max-width:720px; margin-top:-8px;}
.info-tile {background:#121c30; border:1px solid #2a3958; border-radius:16px; padding:18px 20px; min-height:120px; margin-bottom:14px;}
.info-title {font-size:17px; font-weight:700; color:#f4f5ff; padding-bottom:6px;}
.info-copy {font-size:13px; color:#abbad3; line-height:1.55;}
.green-pill{border-radius:99px;background:#14392e;color:#77e1b4;padding:4px 11px;font-weight:700;font-size:12px;}
.amber-pill{border-radius:99px;background:#3d311a;color:#f3c879;padding:4px 11px;font-weight:700;font-size:12px;}
</style>
""", unsafe_allow_html=True)


@st.cache_resource(show_spinner="Indexing the built-in AI knowledge base…")
def builtin() -> tuple:
    passages = load_builtin(ROOT / "knowledge_base")
    return passages, KnowledgeIndex(passages)


@st.cache_data(show_spinner=False)
def parse_cached(filename: str, content: bytes):
    return parse_upload(filename, content)


base_passages, base_index = builtin()
config = ProviderConfig.from_env()
init_db()

if "chat" not in st.session_state:
    st.session_state.chat = []
if "quiz" not in st.session_state:
    st.session_state.quiz = None
if "quiz_result" not in st.session_state:
    st.session_state.quiz_result = None
if "quiz_nonce" not in st.session_state:
    st.session_state.quiz_nonce = 0
if "upload_stamp" not in st.session_state:
    st.session_state.upload_stamp = None

with st.sidebar:
    st.markdown('<div class="brand"><span class="dot">✦</span> StudyCoach</div>', unsafe_allow_html=True)
    st.caption("COMP4431 · DOMAIN-SPECIFIC AI CHATBOT")
    st.divider()
    st.subheader("Workspace")
    learner = st.text_input("Learner profile", value="demo-student", max_chars=60, help="Stored only in this computer's local SQLite database; not an authenticated account.").strip() or "demo-student"
    st.caption("University education · AI Fundamentals")
    if config.enabled:
        st.markdown('<span class="green-pill">● LLM API connected (configured)</span>', unsafe_allow_html=True)
        st.caption(f"Model selected: `{config.model}` — availability tested when first requested")
    else:
        st.markdown('<span class="amber-pill">● Offline reference mode</span>', unsafe_allow_html=True)
        st.caption("The chatbot shows retrieved extracts. Quizzes use a curated bank. Enable an LLM API via .env for generative answers and new questions.")
    st.divider()
    st.subheader("Add study materials")
    files = st.file_uploader("Upload PDFs, Markdown or TXT", type=["pdf", "md", "txt"], accept_multiple_files=True, help="Text PDF only; 10 MB per file and 100 pages maximum. Uploaded source excerpts may be sent to the configured LLM provider when online mode is enabled.")
    if files:
        st.caption("Uploads are used in the current session; they are not saved to disk.")
    if st.button("Clear chat history", use_container_width=True):
        st.session_state.chat = []
        st.rerun()
    st.divider()
    st.caption("Prototype · Educational use · Always verify AI responses")

uploaded_passages = []
upload_errors = []
upload_fps = []
for f in files or []:
    raw = f.getvalue()
    upload_fps.append((f.name, hashlib.sha256(raw).hexdigest()))
    try:
        uploaded_passages.extend(parse_cached(f.name, raw))
    except ValueError as e:
        upload_errors.append(f"{f.name}: {e}")
if st.session_state.upload_stamp != tuple(upload_fps):
    st.session_state.upload_stamp = tuple(upload_fps)
    st.session_state.quiz = None
    st.session_state.quiz_result = None
index = KnowledgeIndex(base_passages + uploaded_passages) if uploaded_passages else base_index

st.markdown('<div class="hero-badge">✧ A smarter way to learn AI</div>', unsafe_allow_html=True)
st.title("Your personal AI Study Coach")
st.markdown('<p class="hero-sub">Ask questions grounded in study notes, practise with explainable MCQs, and identify topics that need more revision.</p>', unsafe_allow_html=True)

for err in upload_errors:
    st.warning(err)

m1, m2, m3, m4 = st.columns(4)
profile_stats = summary(learner)
with m1: st.metric("Knowledge passages", len(index.passages))
with m2: st.metric("Sources", len({p.source for p in index.passages}))
with m3: st.metric("Questions practised", profile_stats["attempted"])
with m4: st.metric("Quiz accuracy", f"{profile_stats['accuracy']:.0f}%" if profile_stats["attempted"] else "—")

chat_tab, quiz_tab, progress_tab, about_tab = st.tabs(["✦  AI Tutor", "◈  Practice Lab", "▤  Learning Analytics", "ⓘ  About & Method"])

with chat_tab:
    st.subheader("Ask anything from your knowledge base")
    st.caption("Answers provide traceable references. Without an API key, content is shown as extracts instead of pretending it was generated by AI.")
    excols = st.columns(3)
    examples = ["How does A* search work?", "Explain alpha-beta pruning", "Precision vs recall?"]
    requested = None
    for col, ex in zip(excols, examples):
        with col:
            if st.button(ex, use_container_width=True, key=f"ex_{ex}"):
                requested = ex
    if not st.session_state.chat:
        st.info("Start with an example above, or ask your own question below. Upload a lecture PDF in the sidebar to add your own material.")
    for index_msg, message in enumerate(st.session_state.chat):
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if message.get("hits"):
                with st.expander(f"View {len(message['hits'])} supporting excerpts"):
                    for i, hit in enumerate(message["hits"], 1):
                        st.markdown(f"**[{i}] {hit.passage.citation}** · retrieval score `{hit.score:.3f}`")
                        st.caption(hit.passage.text[:850])
            if message.get("warning"):
                st.warning(message["warning"])
            if message.get("mode"):
                st.caption("Response mode: " + message["mode"].replace("_", " "))
    submitted = st.chat_input("Ask a question, for example: What is the minimax algorithm?")
    query = submitted or requested
    if query:
        history = [{"role": m["role"], "content": m["content"]} for m in st.session_state.chat[-4:]]
        st.session_state.chat.append({"role": "user", "content": query})
        with st.spinner("Searching notes and preparing your answer…"):
            response = answer_question(query, index, history)
        st.session_state.chat.append({"role": "assistant", "content": response["answer"], "hits": response["hits"], "mode": response["mode"], "warning": response["warning"]})
        st.rerun()

with quiz_tab:
    st.subheader("Practice Lab")
    st.caption("Try a 5-question practice set. Generated questions use retrieved evidence if an LLM is configured; otherwise the included question bank works offline.")
    topics = ["Mixed Topics"] + sorted({q["topic"] for q in load_bank()})
    opts = st.columns([2, 1, 1])
    with opts[0]: topic = st.selectbox("Topic", topics, key="quiz_topic")
    with opts[1]: difficulty = st.selectbox("Difficulty (LLM mode)", ["Beginner", "Intermediate", "Advanced"], index=1)
    eligible_count = sum(1 for q in load_bank() if topic == "Mixed Topics" or q["topic"] == topic)
    question_options = [count for count in [3, 5, 8] if count <= eligible_count]
    with opts[2]: n_questions = st.selectbox("Questions", question_options, index=question_options.index(5) if 5 in question_options else len(question_options) - 1)
    if st.button("Generate new quiz", type="primary", use_container_width=True):
        try:
            with st.spinner("Preparing your questions…"):
                new_quiz = generate_quiz(index, topic=topic, n=n_questions, difficulty=difficulty)
            st.session_state.quiz = new_quiz
            st.session_state.quiz_result = None
            st.session_state.quiz_nonce += 1
            st.rerun()
        except ValueError as e:
            st.error(str(e))
    current = st.session_state.quiz
    if current:
        st.caption("Question source: " + ("LLM-generated from retrieved notes" if current["mode"] == "llm_generated" else "curated offline bank"))
        if current.get("warning"):
            st.warning(current["warning"])
        if st.session_state.quiz_result is None:
            with st.form(key=f"quiz_form_{st.session_state.quiz_nonce}"):
                responses = []
                for i, q in enumerate(current["questions"], 1):
                    st.markdown(f"**{i}. {q['question']}**")
                    chosen = st.radio(f"Choose an answer for question {i}", q["options"], index=None, key=f"answer_{st.session_state.quiz_nonce}_{i}", label_visibility="collapsed")
                    responses.append(q["options"].index(chosen) if chosen is not None else None)
                    st.divider()
                submitted_quiz = st.form_submit_button("Submit & see explanations", type="primary", use_container_width=True)
            if submitted_quiz:
                if any(a is None for a in responses):
                    st.warning("Please answer every question before submitting.")
                else:
                    scored = grade_quiz(current["questions"], responses)
                    save_result(learner, scored["feedback"])
                    st.session_state.quiz_result = scored
                    st.rerun()
        else:
            result = st.session_state.quiz_result
            st.success(f"You scored {result['correct']} / {result['total']} ({result['correct']/result['total']:.0%}).")
            st.progress(result["correct"] / result["total"])
            for i, item in enumerate(result["feedback"], 1):
                with st.expander(("✓ " if item["correct"] else "✕ ") + f"Question {i} — {item['topic']}", expanded=not item["correct"]):
                    st.markdown("**" + item["question"] + "**")
                    chosen_option = item["options"][item["answer"]] if item["answer"] is not None else "No answer"
                    st.write("Your answer:", chosen_option)
                    st.write("Correct answer:", item["options"][item["expected"]])
                    st.write("Why:", item["explanation"])
                    st.caption("Reference: " + item["source"])
            st.caption("Progress was saved locally; the Analytics tab updates on your next rerun.")
    else:
        c1, c2, c3 = st.columns(3)
        with c1: st.markdown('<div class="info-tile"><div class="info-title">01 · Choose a topic</div><div class="info-copy">Revise an area such as search or probability, or mix topics together.</div></div>', unsafe_allow_html=True)
        with c2: st.markdown('<div class="info-tile"><div class="info-title">02 · Test yourself</div><div class="info-copy">Answer multiple-choice questions with exactly one correct response.</div></div>', unsafe_allow_html=True)
        with c3: st.markdown('<div class="info-tile"><div class="info-title">03 · Learn from errors</div><div class="info-copy">Read explanations and check the recommended weaker topics.</div></div>', unsafe_allow_html=True)

with progress_tab:
    st.subheader("Learning Analytics")
    stats = summary(learner)
    if not stats["attempted"]:
        st.info("No answers recorded yet. Complete a quiz to unlock your per-topic progress dashboard.")
    else:
        col1, col2, col3 = st.columns(3)
        with col1: st.metric("Answered", stats["attempted"])
        with col2: st.metric("Correct", stats["correct"])
        with col3: st.metric("Accuracy", f"{stats['accuracy']}%")
        focus = weak_topic(stats)
        st.markdown(f"**Personalized next step:** Review **{focus}** and retry a practice set." if focus else "Keep practising!")
        df = pd.DataFrame(stats["topics"])
        st.bar_chart(df.set_index("topic")[["accuracy"]], y_label="Accuracy (%)")
        st.dataframe(df.rename(columns={"topic": "Topic", "attempted": "Attempts", "correct": "Correct", "accuracy": "Accuracy (%)"}), hide_index=True, use_container_width=True)
        with st.expander("Reset learning history"):
            st.warning("This permanently deletes the local quiz history for the current profile.")
            if st.button("Delete my quiz history", key="reset_progress"):
                reset_progress(learner)
                st.rerun()

with about_tab:
    st.subheader("How StudyCoach works")
    st.markdown("""
**Domain:** University education (introductory Artificial Intelligence).

**Ask → Retrieve → Explain.** Documents are split into small passages with file/page metadata. A hybrid **TF-IDF character n-gram + BM25** ranker retrieves the most relevant material. If an OpenAI-compatible LLM endpoint is configured, selected excerpts are supplied as evidence in a constrained prompt. The app displays the actual retrieved passages and citations.

**Assessment and feedback.** The Practice Lab validates each LLM-generated multiple-choice item against a strict four-option JSON structure. If no API is available, it uses a curated and fully offline quiz bank. Completed responses are stored in a **local SQLite database** and aggregated by topic.

**Important limitations.** Offline answers are source extracts, not generative AI. RAG reduces unsupported answers but does not guarantee correctness. Scanned-image PDFs require OCR (not included). Uploaded files are processed locally in memory; if a third-party LLM API is enabled, retrieved excerpts are sent to that provider. This demo has no authentication and should not be deployed publicly for private student data without security changes.

**Course demonstration tip:** Ask about alpha-beta pruning, inspect source evidence, complete a quiz, then show the updated progress chart.
""")
    st.caption("Included materials are original sample learning notes, not official COMP4431 lecture slides. Replace or augment them with approved course materials before final submission.")
