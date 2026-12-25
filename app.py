import os
import tempfile

import streamlit as st

from main import run_pipeline
from core.rag_engine import ask_question


st.set_page_config(
    page_title="Video Intelligence",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------- Session state -----------------------------

STATE_DEFAULTS = {
    "analysis": None,
    "chat_history": [],
    "source_label": "",
    "processing_error": None,
}

for key, value in STATE_DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ---------------------------------- CSS ----------------------------------

st.markdown(
    """
    <style>
    :root {
        --vi-bg: #0b0d10;
        --vi-panel: #11151b;
        --vi-panel-2: #151a22;
        --vi-border: rgba(148, 163, 184, .16);
        --vi-text: #eef0f6;
        --vi-muted: #8e96a7;
        --vi-accent: #8b5cf6;
    }

    .stApp { background: var(--vi-bg); }
    [data-testid="stHeader"] { background: transparent; }
    .block-container {
        max-width: 1440px;
        padding-top: 1.6rem;
        padding-bottom: 3rem;
    }
    [data-testid="stSidebar"] {
        background: #0f1217;
        border-right: 1px solid var(--vi-border);
    }
    [data-testid="stSidebar"] .block-container {
        padding-top: .75rem;
        padding-bottom: .5rem;
    }
    [data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
        gap: .55rem;
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        margin-bottom: .35rem;
        line-height: 1.35;
    }
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
        margin-top: -.1rem;
        margin-bottom: -.1rem;
    }
    [data-testid="stSidebar"] hr {
        margin: .45rem 0;
    }
    .brand {
        display:flex; align-items:center; gap:10px;
        font-size:1.08rem; font-weight:750; letter-spacing:-.02em;
    }
    .brand-mark {
        width:30px; height:30px; border-radius:9px;
        display:inline-flex; align-items:center; justify-content:center;
        color:white; background:linear-gradient(135deg,#8b5cf6,#5b7cfa);
        font-weight:800;
    }
    .muted { color:var(--vi-muted); }
    .eyebrow {
        color:#a78bfa; text-transform:uppercase; letter-spacing:.12em;
        font-size:.72rem; font-weight:700;
    }
    .hero-title {
        font-size:clamp(2rem,4vw,3.15rem);
        font-weight:780; letter-spacing:-.055em; line-height:1.08;
        margin:.45rem 0 .65rem;
    }
    .hero-copy { color:var(--vi-muted); font-size:1.02rem; max-width:700px; }
    .panel {
        background:var(--vi-panel); border:1px solid var(--vi-border);
        border-radius:16px; padding:22px;
    }
    .feature {
        background:var(--vi-panel); border:1px solid var(--vi-border);
        border-radius:13px; padding:16px; height:100%;
    }
    .feature-icon { font-size:1.25rem; margin-bottom:8px; }
    .feature-title { font-weight:650; margin-bottom:4px; }
    .feature-copy { color:var(--vi-muted); font-size:.86rem; }
    .result-heading {
        font-size:1.7rem; font-weight:750; letter-spacing:-.035em;
        margin-bottom:.2rem;
    }
    div[data-testid="stMetric"] {
        background:var(--vi-panel); border:1px solid var(--vi-border);
        padding:14px 16px; border-radius:12px;
    }
    .stButton > button, .stDownloadButton > button {
        border-radius:10px; min-height:2.7rem; font-weight:650;
    }
    div[data-testid="stChatInput"] {
        border-color:rgba(139,92,246,.35);
    }
    .small-note { font-size:.82rem; color:var(--vi-muted); }
    .pipeline-wrap { margin-top:4px; }
    .pipeline-step {
        display:flex; gap:10px; align-items:flex-start;
        padding:9px 10px; margin:0 0 4px;
        background:rgba(21,26,34,.72); border:1px solid var(--vi-border);
        border-radius:10px;
    }
    .pipeline-node {
        display:flex; flex:0 0 25px; width:25px; height:25px;
        align-items:center; justify-content:center; border-radius:7px;
        color:#c4b5fd; background:rgba(139,92,246,.14);
        border:1px solid rgba(139,92,246,.27); font-size:.68rem; font-weight:750;
        margin-top:1px;
    }
    .pipeline-copy { min-width:0; flex:1; overflow-wrap:anywhere; }
    .pipeline-title { color:var(--vi-text); font-size:.82rem; font-weight:650; line-height:1.3; }
    .pipeline-desc { color:var(--vi-muted); font-size:.74rem; line-height:1.35; margin-top:4px; }
    .pipeline-link { color:#8b79b0; font-size:.72rem; margin:-1px 0 3px 20px; line-height:1; }
    .pipeline-footer { display:flex; align-items:center; gap:7px; padding:7px 2px 0; color:var(--vi-muted); font-size:.72rem; }
    @media (max-height: 760px) {
        [data-testid="stSidebar"] .block-container { padding-top: .5rem; }
        .pipeline-step { padding:7px 9px; }
        .pipeline-desc { font-size:.7rem; }
    }
    .pipeline-dot { width:7px; height:7px; border-radius:50%; background:#8b5cf6; box-shadow:0 0 9px rgba(139,92,246,.6); }
    hr { border-color:var(--vi-border); }
    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------- Sidebar --------------------------------

with st.sidebar:
    st.markdown(
        '<div class="brand"><span class="brand-mark">◈</span> Video Intelligence</div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="muted" style="font-size:.8rem;margin-top:5px;">Local AI video workspace</div>', unsafe_allow_html=True)
    st.divider()

    if st.button("＋  New analysis", use_container_width=True, type="primary"):
        st.session_state.analysis = None
        st.session_state.chat_history = []
        st.session_state.source_label = ""
        st.session_state.processing_error = None
        st.rerun()

    st.markdown("**Workspace**")
    st.caption("Analyze a video, review its insights, then chat with its content.")

    st.divider()
    st.markdown("**Analysis pipeline**")
    st.caption("From raw media to a video you can ask questions about.")
    st.markdown(
        """
        <div class="pipeline-wrap">
          <div class="pipeline-step">
            <div class="pipeline-node">01</div>
            <div class="pipeline-copy"><div class="pipeline-title">Media intake</div><div class="pipeline-desc">YouTube link or uploaded audio/video</div></div>
          </div>
          <div class="pipeline-link">↓</div>
          <div class="pipeline-step">
            <div class="pipeline-node">02</div>
            <div class="pipeline-copy"><div class="pipeline-title">Audio preparation</div><div class="pipeline-desc">Extract and prepare audio for recognition</div></div>
          </div>
          <div class="pipeline-link">↓</div>
          <div class="pipeline-step">
            <div class="pipeline-node">03</div>
            <div class="pipeline-copy"><div class="pipeline-title">Whisper transcription</div><div class="pipeline-desc">Convert speech into searchable text</div></div>
          </div>
          <div class="pipeline-link">↓</div>
          <div class="pipeline-step">
            <div class="pipeline-node">04</div>
            <div class="pipeline-copy"><div class="pipeline-title">LLM insight extraction</div><div class="pipeline-desc">Ollama creates a summary, title, decisions &amp; tasks</div></div>
          </div>
          <div class="pipeline-link">↓</div>
          <div class="pipeline-step">
            <div class="pipeline-node">05</div>
            <div class="pipeline-copy"><div class="pipeline-title">RAG indexing</div><div class="pipeline-desc">Chunk transcript and store embeddings in ChromaDB</div></div>
          </div>
          <div class="pipeline-link">↓</div>
          <div class="pipeline-step">
            <div class="pipeline-node">06</div>
            <div class="pipeline-copy"><div class="pipeline-title">Ask your video</div><div class="pipeline-desc">Retrieve relevant transcript context for grounded answers</div></div>
          </div>
          <div class="pipeline-footer"><span class="pipeline-dot"></span> Local-first AI workflow</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# --------------------------------- Helpers --------------------------------

def _get_result_value(result, *keys, default=""):
    for key in keys:
        if key in result and result[key] is not None:
            return result[key]
    return default


def _render_text_section(title, content, empty_message="Nothing extracted for this section."):
    st.subheader(title)
    if content and str(content).strip():
        st.markdown(content)
    else:
        st.caption(empty_message)


def _run_analysis(source, source_label):
    temp_path = None
    try:
        if hasattr(source, "getvalue"):
            suffix = os.path.splitext(source.name)[1] or ".mp4"
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
                temp_file.write(source.getvalue())
                temp_path = temp_file.name
            pipeline_source = temp_path
        else:
            pipeline_source = source

        with st.spinner("Analyzing video… This may take a while depending on its length."):
            result = run_pipeline(pipeline_source)

        st.session_state.analysis = result
        st.session_state.source_label = source_label
        st.session_state.chat_history = []
        st.session_state.processing_error = None
        st.rerun()

    except Exception as exc:
        st.session_state.processing_error = str(exc)
        st.error(f"Analysis failed: {exc}")

    finally:
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass


# ----------------------------------- Home ----------------------------------

analysis = st.session_state.analysis

if not analysis:
    st.markdown('<div class="eyebrow">Your video, understood</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-title">Turn videos into<br>searchable knowledge.</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="hero-copy">Transcribe long-form content, get a clear summary, capture decisions and action items, and ask questions grounded in the video.</div>',
        unsafe_allow_html=True,
    )
    st.write("")

    with st.container(border=True):
        st.markdown("### Start with a video")
        input_type = st.segmented_control(
            "Source type",
            options=["YouTube link", "Upload media"],
            default="YouTube link",
            label_visibility="collapsed",
        )

        media_source = None
        source_label = ""

        if input_type == "YouTube link":
            media_source = st.text_input(
                "YouTube URL",
                placeholder="Paste a YouTube video URL here...",
            )
            source_label = media_source.strip()
        else:
            media_source = st.file_uploader(
                "Drop a video or audio file here",
                type=["mp3", "wav", "m4a", "mp4", "mov", "mkv", "webm", "mpeg"],
                help="Supported audio and video formats depend on your FFmpeg setup.",
            )
            if media_source:
                source_label = media_source.name
                st.audio(media_source)

        analyze_clicked = st.button(
            "Analyze video  →",
            type="primary",
            use_container_width=True,
        )

        if analyze_clicked:
            if input_type == "YouTube link" and not media_source:
                st.warning("Paste a YouTube URL to continue.")
            elif input_type == "Upload media" and media_source is None:
                st.warning("Choose an audio or video file to continue.")
            else:
                _run_analysis(media_source, source_label)

    st.write("")
    st.markdown("**What you'll get**")
    feature_cols = st.columns(4)
    features = [
        ("✦", "Smart summary", "A concise overview of the main ideas."),
        ("✓", "Action items", "Tasks and follow-ups mentioned."),
        ("◇", "Key decisions", "Important choices and conclusions."),
        ("⌕", "Video chat", "Ask questions grounded in the transcript."),
    ]
    for col, (icon, title, copy) in zip(feature_cols, features):
        with col:
            st.markdown(
                f'<div class="feature"><div class="feature-icon">{icon}</div><div class="feature-title">{title}</div><div class="feature-copy">{copy}</div></div>',
                unsafe_allow_html=True,
            )

    if st.session_state.processing_error:
        st.error(st.session_state.processing_error)


# -------------------------------- Workspace -------------------------------

else:
    title = _get_result_value(analysis, "title", default="Video analysis")
    summary = _get_result_value(analysis, "summary", default="Summary not available.")
    action_items = _get_result_value(analysis, "action_item", "action_items")
    decisions = _get_result_value(analysis, "decisions", "key_decisions")
    questions = _get_result_value(analysis, "questions", "open_questions")
    transcript = _get_result_value(analysis, "transcript")

    st.markdown('<div class="eyebrow">Analysis workspace</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="result-heading">{title}</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="muted">{st.session_state.source_label or "Processed video"} &nbsp; · &nbsp; <span class="pill">Analysis complete</span></div>',
        unsafe_allow_html=True,
    )
    st.write("")

    c1, c2, c3 = st.columns([1, 1, 1])
    with c1:
        st.metric("Analysis", "Complete")
    with c2:
        st.metric("Knowledge chat", "Ready")
    with c3:
        st.metric("Transcript", "Available" if transcript else "In pipeline")

    overview_tab, action_tab, decision_tab, question_tab, transcript_tab, chat_tab = st.tabs(
        ["Overview", "Action items", "Decisions", "Open questions", "Transcript", "Ask video"]
    )

    with overview_tab:
        st.markdown("### Summary")
        st.markdown(summary)

        export_md = f"""# {title}

## Summary
{summary}

## Action items
{action_items}

## Key decisions
{decisions}

## Open questions
{questions}
"""
        st.download_button(
            "Download analysis (.md)",
            data=export_md,
            file_name="video_analysis.md",
            mime="text/markdown",
        )

    with action_tab:
        _render_text_section("Action items", action_items)

    with decision_tab:
        _render_text_section("Key decisions", decisions)

    with question_tab:
        _render_text_section("Open questions", questions)

    with transcript_tab:
        if transcript:
            search_term = st.text_input("Search transcript", placeholder="Find a phrase or keyword...")
            shown_transcript = transcript
            if search_term.strip():
                matches = [
                    line for line in transcript.splitlines()
                    if search_term.lower() in line.lower()
                ]
                shown_transcript = "\n".join(matches) if matches else "No matching transcript lines found."
            st.text_area("Transcript", shown_transcript, height=430)
            st.download_button(
                "Download transcript (.txt)",
                data=transcript,
                file_name="transcript.txt",
                mime="text/plain",
            )
        else:
            st.info("Transcript display requires run_pipeline() to return a 'transcript' field.")

    with chat_tab:
        st.markdown("### Ask anything about this video")
        st.caption("Answers are generated using your transcript retrieval pipeline.")

        suggestions = [
            "What are the main takeaways?",
            "Explain the central topic",
            "What decisions were discussed?",
        ]
        suggestion_cols = st.columns(len(suggestions))
        for col, suggested_question in zip(suggestion_cols, suggestions):
            with col:
                if st.button(suggested_question, key=f"suggest_{suggested_question}", use_container_width=True):
                    st.session_state.pending_question = suggested_question

        for message in st.session_state.chat_history:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        typed_question = st.chat_input("Ask a question about the video...")
        question_to_ask = typed_question or st.session_state.pop("pending_question", None)

        if question_to_ask:
            st.session_state.chat_history.append(
                {"role": "user", "content": question_to_ask}
            )
            with st.chat_message("user"):
                st.markdown(question_to_ask)

            with st.chat_message("assistant"):
                with st.spinner("Searching transcript and generating an answer..."):
                    try:
                        answer = ask_question(analysis["rag_chain"], question_to_ask)
                    except Exception as exc:
                        answer = f"Could not generate an answer: {exc}"
                        st.error(answer)
                if not answer.startswith("Could not generate"):
                    st.markdown(answer)

            st.session_state.chat_history.append(
                {"role": "assistant", "content": answer}
            )

        if st.button("Clear chat", key="clear_chat"):
            st.session_state.chat_history = []
            st.rerun()
