
import os
import streamlit as st

st.set_page_config(
    page_title="opsgraph-rag",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# --------------------------------------------------
# DESIGN SYSTEM
# --------------------------------------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=IBM+Plex+Mono:wght@400;500;600&display=swap');

:root {
    --bg: #f8fafc;
    --surface: #ffffff;
    --surface-soft: #f8fafc;
    --text: #111827;
    --muted: #64748b;
    --border: #e2e8f0;
    --accent: #4f46e5;
    --accent-soft: #eef2ff;
    --green: #15803d;
}

.stApp {
    background: var(--bg);
    color: var(--text);
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stHeader"] {
    background: rgba(248,250,252,0.92);
}

[data-testid="stMainBlockContainer"] {
    max-width: 1180px;
    padding: 2.2rem 2rem 4rem;
}

/* Typography */

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

h1, h2, h3, p, label {
    color: var(--text);
}

p {
    line-height: 1.7;
}

[data-testid="stMarkdownContainer"] p {
    color: #334155;
}

/* Top navigation */

.topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 4px 0 22px;
    border-bottom: 1px solid var(--border);
    margin-bottom: 45px;
}

.brand {
    display: flex;
    align-items: center;
    gap: 11px;
}

.brand-mark {
    width: 36px;
    height: 36px;
    border-radius: 10px;
    background: #111827;
    color: white;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 19px;
    font-weight: 700;
}

.brand-name {
    color: #111827;
    font-size: 17px;
    font-weight: 800;
    letter-spacing: -0.6px;
}

.brand-version {
    color: #64748b;
    font-size: 11px;
    margin-top: 2px;
}

.status {
    display: flex;
    align-items: center;
    gap: 8px;
    color: #475569;
    font-size: 12px;
    font-weight: 600;
}

.status-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #16a34a;
}

/* Hero */

.hero {
    margin-bottom: 35px;
}

.eyebrow {
    color: #4f46e5;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    margin-bottom: 14px;
}

.hero h1 {
    font-size: clamp(32px, 4vw, 43px);
    font-weight: 800;
    letter-spacing: -2px;
    color: #111827;
    margin: 0 0 12px 0;
    line-height: 1.2;
}

.hero p {
    color: #64748b;
    font-size: 15px;
    max-width: 680px;
    margin: 0;
}

/* Section headings */

.section-heading {
    display: flex;
    align-items: center;
    gap: 10px;
    margin: 34px 0 15px;
}

.section-number {
    font-family: 'IBM Plex Mono', monospace;
    color: #4f46e5;
    font-size: 11px;
    font-weight: 600;
}

.section-title {
    color: #1e293b;
    font-size: 14px;
    font-weight: 700;
}

/* Cards */

[data-testid="stVerticalBlockBorderWrapper"] {
    background: #ffffff;
    border: 1px solid #e2e8f0 !important;
    border-radius: 13px !important;
    box-shadow: 0 2px 8px rgba(15,23,42,0.025);
}

/* Inputs */

.stTextInput input {
    background: #ffffff !important;
    color: #111827 !important;
    border: 1px solid #cbd5e1 !important;
    border-radius: 9px !important;
    min-height: 46px;
    font-size: 14px !important;
    caret-color: #4f46e5;
}

.stTextInput input::placeholder {
    color: #94a3b8 !important;
    opacity: 1 !important;
}

.stTextInput input:focus {
    border-color: #6366f1 !important;
    box-shadow: 0 0 0 3px rgba(79,70,229,0.12) !important;
}

/* Selectbox */

[data-testid="stSelectbox"] [data-baseweb="select"] > div {
    background: #ffffff !important;
    border: 1px solid #cbd5e1 !important;
    border-radius: 9px !important;
    color: #111827 !important;
    min-height: 44px;
}

[data-testid="stSelectbox"] [data-testid="stMarkdownContainer"] p {
    color: #111827 !important;
}

[data-testid="stSelectbox"] svg {
    fill: #475569 !important;
}

[data-baseweb="popover"] {
    background: white !important;
}

[data-baseweb="menu"] {
    background: white !important;
}

[data-baseweb="menu"] * {
    color: #111827 !important;
}

/* Radio buttons */

[data-testid="stRadio"] label {
    color: #334155 !important;
    font-size: 14px !important;
}

[data-testid="stRadio"] [role="radiogroup"] {
    gap: 16px;
}

/* Buttons */

.stButton > button {
    width: 100%;
    min-height: 45px;
    background: #111827 !important;
    color: #ffffff !important;
    border: 1px solid #111827 !important;
    border-radius: 9px !important;
    font-size: 14px !important;
    font-weight: 700 !important;
    transition: all 0.18s ease;
}

.stButton > button:hover {
    background: #3730a3 !important;
    border-color: #3730a3 !important;
    color: white !important;
    transform: translateY(-1px);
}

.stButton > button:focus {
    box-shadow: 0 0 0 3px rgba(79,70,229,0.18) !important;
}

/* Metrics */

[data-testid="stMetric"] {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 11px;
    padding: 16px 18px;
}

[data-testid="stMetricLabel"] p {
    color: #64748b !important;
    font-size: 12px !important;
}

[data-testid="stMetricValue"] {
    color: #111827 !important;
    font-weight: 700;
    font-variant-numeric: tabular-nums;
}

/* Answer panel */

.answer-card {
    background: #f1f5ff;
    border: 1px solid #dbe5ff;
    border-left: 4px solid #4f46e5;
    border-radius: 11px;
    padding: 22px 24px;
    margin: 8px 0 18px;
    color: #1e293b;
}

.answer-label {
    color: #4338ca;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1px;
    margin-bottom: 12px;
}

.answer-content {
    color: #1e293b;
    font-size: 15px;
    line-height: 1.8;
}

.answer-content p,
.answer-content li,
.answer-content strong {
    color: #1e293b !important;
}

/* Alerts: prevent Streamlit's default dark backgrounds */

[data-testid="stAlert"] {
    background: #f1f5f9 !important;
    border: 1px solid #cbd5e1 !important;
    border-radius: 10px !important;
}

[data-testid="stAlert"] p,
[data-testid="stAlert"] div {
    color: #1e293b !important;
}

/* Expanders */

[data-testid="stExpander"] {
    background: #ffffff !important;
    border: 1px solid #e2e8f0 !important;
    border-radius: 10px !important;
    margin-bottom: 9px;
}

[data-testid="stExpander"] summary {
    color: #1e293b !important;
    font-size: 13px;
    font-weight: 600;
}

[data-testid="stExpander"] summary:hover {
    color: #4f46e5 !important;
}

/* Sources */

.source-id {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 12px;
    color: #4f46e5;
}

.citation-status {
    color: #15803d;
    font-size: 11px;
    font-weight: 700;
}

/* Demo counter */

.counter {
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 9px;
    padding: 12px 15px;
    color: #64748b;
    font-size: 12px;
    text-align: center;
}

.counter strong {
    color: #111827;
    font-family: 'IBM Plex Mono', monospace;
}

/* Footer */

.footer {
    margin-top: 55px;
    border-top: 1px solid #e2e8f0;
    padding-top: 20px;
    display: flex;
    justify-content: space-between;
    color: #94a3b8;
    font-size: 12px;
}

/* Hide default chrome */

#MainMenu, footer {
    visibility: hidden;
}

/* Responsive */

@media (max-width: 700px) {
    [data-testid="stMainBlockContainer"] {
        padding: 1.3rem 1rem 3rem;
    }

    .hero h1 {
        font-size: 32px;
    }

    .topbar {
        margin-bottom: 30px;
    }

    .footer {
        flex-direction: column;
        gap: 8px;
    }
}

/* Force Run Query button text to remain white */
div.stButton > button,
div.stButton > button p,
div.stButton > button span {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    opacity: 1 !important;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SECRETS
# --------------------------------------------------

if "GROQ_API_KEY" in st.secrets:
    os.environ["GROQ_API_KEY"] = st.secrets["GROQ_API_KEY"]


# --------------------------------------------------
# IMPORTS
# --------------------------------------------------

from opsgraph.config import GEN_K
from opsgraph.generate import generate_answer
from opsgraph.ingest import load_corpus
from opsgraph.retrieval.hybrid import HybridRetriever
from opsgraph.retrieval.router import rule_router


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

MAX_QUESTIONS = 15

EXAMPLES = [
    "How often are encryption keys in secrets-vault rotated?",
    "Which team owns order-service?",
    "If auth-service fails, which teams own the services that directly depend on it?",
    "What is the monthly cloud cost of auth-service?",
]


# --------------------------------------------------
# SYSTEM
# --------------------------------------------------

@st.cache_resource(show_spinner="Initializing retrieval system...")
def load_system():
    docs = load_corpus()

    retriever = HybridRetriever(
        docs,
        exclude_superseded=True,
        use_graph=True,
        router=rule_router,
        name="hybrid_rule",
    )

    return retriever, {d["id"]: d for d in docs}


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown("""
<div class="topbar">
    <div class="brand">
        <div class="brand-mark">◈</div>
        <div>
            <div class="brand-name">opsgraph-rag</div>
            <div class="brand-version">Knowledge retrieval workspace</div>
        </div>
    </div>
    <div class="status">
        <span class="status-dot"></span>
        Research environment
    </div>
</div>

<div class="hero">
    <div class="eyebrow">Retrieval intelligence / 001</div>
    <h1>Ask your engineering knowledge.</h1>
    <p>
        Explore interconnected engineering documentation using hybrid
        retrieval, graph-based reasoning and role-aware access control.
    </p>
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

retriever, docs_by_id = load_system()


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "asked" not in st.session_state:
    st.session_state.asked = 0


# --------------------------------------------------
# WORKSPACE METRICS
# --------------------------------------------------

remaining = MAX_QUESTIONS - st.session_state.asked

m1, m2, m3 = st.columns(3)

with m1:
    st.metric("Knowledge documents", len(docs_by_id))

with m2:
    st.metric("Retrieval architecture", "Hybrid + Graph")

with m3:
    st.metric("Queries remaining", f"{remaining}/{MAX_QUESTIONS}")


# --------------------------------------------------
# QUERY WORKSPACE
# --------------------------------------------------

st.markdown("""
<div class="section-heading">
    <span class="section-number">01</span>
    <span class="section-title">Query workspace</span>
</div>
""", unsafe_allow_html=True)

with st.container(border=True):

    st.markdown("**Access context**")

    role = st.radio(
        "Select your access role",
        ["engineer", "security"],
        horizontal=True,
        help="Security can access restricted policy and incident documents.",
        label_visibility="collapsed",
    )

    st.divider()

    st.markdown("**Ask a question**")

    example = st.selectbox(
        "Example questions",
        ["Choose an example..."] + EXAMPLES,
        label_visibility="collapsed",
    )

    question = st.text_input(
        "Your question",
        value="" if example == "Choose an example..." else example,
        placeholder="e.g. Which team owns order-service?",
        label_visibility="collapsed",
    )

    left, right = st.columns([1, 3])

    with left:
        ask = st.button("Run query  →", use_container_width=True)

    with right:
        st.caption(
            f"Role: {role.upper()}  ·  "
            f"Retrieval: Hybrid + Graph  ·  "
            f"Limit: {MAX_QUESTIONS} queries"
        )


# --------------------------------------------------
# ANSWER GENERATION
# --------------------------------------------------

if ask:

    if not question.strip():
        st.warning("Enter a question before running the query.")

    elif st.session_state.asked >= MAX_QUESTIONS:
        st.warning("Demo limit reached for this session.")

    else:
        st.session_state.asked += 1

        with st.spinner("Searching knowledge base and generating response..."):

            r = generate_answer(
                question,
                retriever,
                docs_by_id,
                role=role,
                k=GEN_K,
            )

        st.markdown("""
        <div class="section-heading">
            <span class="section-number">02</span>
            <span class="section-title">Answer</span>
        </div>
        """, unsafe_allow_html=True)

        if r["abstained"]:

            st.warning(
                "No answer found. The documents accessible to this role "
                "do not contain sufficient information."
            )

        else:

            with st.container(border=True):
                st.markdown(
                    '<div class="answer-label">GENERATED RESPONSE</div>',
                    unsafe_allow_html=True,
                )

                st.markdown(r["answer"])

        # Sources

        st.markdown("""
        <div class="section-heading">
            <span class="section-number">03</span>
            <span class="section-title">Retrieved documents</span>
        </div>
        """, unsafe_allow_html=True)

        retrieved = r["retrieved"]

        if not retrieved:
            st.caption("No source documents were retrieved.")

        for doc_id in retrieved:

            doc = docs_by_id[doc_id]
            cited = doc_id in r["citations"]

            with st.expander(
                f"{'✓' if cited else '○'}  {doc_id}  ·  {doc['title']}"
            ):

                col1, col2 = st.columns([3, 1])

                with col1:
                    st.caption("DOCUMENT CONTENT")

                with col2:
                    if cited:
                        st.markdown(
                            '<span class="citation-status">✓ CITED</span>',
                            unsafe_allow_html=True,
                        )
                    else:
                        st.caption("Retrieved only")

                st.write(doc["text"])


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown("""
<div class="footer">
    <span>◈ &nbsp; opsgraph-rag</span>
    <span>Hybrid Retrieval · Graph RAG · Access Control</span>
</div>
""", unsafe_allow_html=True)
