# app.py

import streamlit as st
import requests
import time

API_URL = "http://127.0.0.1:8001/research/analyze"

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ResearchRadar",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Mono:wght@300;400;500&display=swap');

* { font-family: 'Syne', sans-serif; }
code, pre, .mono { font-family: 'DM Mono', monospace; }

/* Background */
.stApp {
    background: #0a0a0f;
    color: #e8e8f0;
}

/* Hide default streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 2rem; max-width: 1100px; }

/* Hero */
.hero-title {
    font-size: 3.8rem;
    font-weight: 800;
    letter-spacing: -2px;
    background: linear-gradient(135deg, #e8e8f0 0%, #7c6af7 50%, #4ecdc4 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    line-height: 1.1;
    margin-bottom: 0.3rem;
}
.hero-sub {
    font-size: 1.05rem;
    color: #6b6b80;
    font-weight: 400;
    letter-spacing: 0.02em;
    margin-bottom: 2.5rem;
}

/* Upload zone */
.upload-label {
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #7c6af7;
    margin-bottom: 0.4rem;
}

/* Stat cards */
.stat-row {
    display: flex;
    gap: 1rem;
    margin-bottom: 1.5rem;
}
.stat-card {
    flex: 1;
    background: #13131a;
    border: 1px solid #1e1e2e;
    border-radius: 12px;
    padding: 1.2rem 1.5rem;
    text-align: center;
}
.stat-number {
    font-size: 2.2rem;
    font-weight: 800;
    line-height: 1;
}
.stat-label {
    font-size: 0.72rem;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #6b6b80;
    margin-top: 0.3rem;
}
.stat-agreements .stat-number { color: #4ecdc4; }
.stat-contradictions .stat-number { color: #ff6b6b; }
.stat-gaps .stat-number { color: #ffd93d; }
.stat-papers .stat-number { color: #7c6af7; }

/* Section headers */
.section-header {
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: #4ecdc4;
    border-bottom: 1px solid #1e1e2e;
    padding-bottom: 0.5rem;
    margin: 1.5rem 0 1rem;
}

/* Cards */
.paper-card {
    background: #13131a;
    border: 1px solid #1e1e2e;
    border-left: 3px solid #7c6af7;
    border-radius: 8px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.8rem;
}
.contradiction-card {
    background: #13131a;
    border: 1px solid #1e1e2e;
    border-left: 3px solid #ff6b6b;
    border-radius: 8px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.8rem;
}
.gap-card {
    background: #13131a;
    border: 1px solid #1e1e2e;
    border-left: 3px solid #ffd93d;
    border-radius: 8px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.8rem;
}
.agreement-card {
    background: #13131a;
    border: 1px solid #1e1e2e;
    border-left: 3px solid #4ecdc4;
    border-radius: 8px;
    padding: 0.8rem 1.2rem;
    margin-bottom: 0.6rem;
}

.card-title {
    font-size: 0.95rem;
    font-weight: 700;
    color: #e8e8f0;
    margin-bottom: 0.4rem;
}
.card-meta {
    font-size: 0.78rem;
    color: #6b6b80;
    font-family: 'DM Mono', monospace;
    margin-bottom: 0.5rem;
}
.card-body {
    font-size: 0.88rem;
    color: #a0a0b8;
    line-height: 1.6;
}
.severity-HIGH { color: #ff6b6b; font-weight: 700; font-size: 0.72rem; letter-spacing: 0.08em; }
.severity-MEDIUM { color: #ffd93d; font-weight: 700; font-size: 0.72rem; letter-spacing: 0.08em; }
.severity-LOW { color: #4ecdc4; font-weight: 700; font-size: 0.72rem; letter-spacing: 0.08em; }

/* Divider */
.divider { border: none; border-top: 1px solid #1e1e2e; margin: 1.5rem 0; }

/* Streamlit overrides */
.stFileUploader > div { background: #13131a !important; border: 1px dashed #2a2a3e !important; border-radius: 10px !important; }
.stFileUploader label { color: #a0a0b8 !important; }
.stTextInput > div > input, .stTextArea > div > textarea {
    background: #13131a !important;
    border: 1px solid #1e1e2e !important;
    color: #e8e8f0 !important;
    border-radius: 8px !important;
}
.stButton > button {
    background: linear-gradient(135deg, #7c6af7, #4ecdc4) !important;
    color: #0a0a0f !important;
    font-weight: 700 !important;
    font-family: 'Syne', sans-serif !important;
    letter-spacing: 0.05em !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 0.6rem 2rem !important;
    width: 100% !important;
    font-size: 0.95rem !important;
}
.stButton > button:hover { opacity: 0.9 !important; }
.stSpinner > div { border-top-color: #7c6af7 !important; }
</style>
""", unsafe_allow_html=True)


# ── Hero ───────────────────────────────────────────────────────────────────────
st.markdown('<div class="hero-title">ResearchRadar</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-sub">Upload research papers. Detect contradictions. Find the gaps.</div>', unsafe_allow_html=True)

# ── Input form ─────────────────────────────────────────────────────────────────
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown('<div class="upload-label">📄 Research Papers (3–10 PDFs)</div>', unsafe_allow_html=True)
    uploaded_files = st.file_uploader(
        label="papers",
        type=["pdf"],
        accept_multiple_files=True,
        label_visibility="collapsed",
    )

with col2:
    st.markdown('<div class="upload-label">❓ Research Question (optional)</div>', unsafe_allow_html=True)
    research_question = st.text_input(
        label="rq",
        placeholder="e.g. Does RAG outperform fine-tuning?",
        label_visibility="collapsed",
    )
    st.markdown('<div class="upload-label" style="margin-top:1rem">📧 Email Report To (optional)</div>', unsafe_allow_html=True)
    email_to = st.text_input(
        label="email",
        placeholder="you@gmail.com",
        label_visibility="collapsed",
    )

# File count indicator
if uploaded_files:
    count = len(uploaded_files)
    color = "#4ecdc4" if 3 <= count <= 10 else "#ff6b6b"
    msg = f"{count} paper{'s' if count != 1 else ''} selected" if 3 <= count <= 10 else f"{count} selected — need between 3 and 10"
    st.markdown(f'<p style="color:{color}; font-size:0.82rem; margin-top:0.3rem;">✓ {msg}</p>', unsafe_allow_html=True)

st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
run = st.button("⚡ Analyze Papers")

st.markdown('<hr class="divider">', unsafe_allow_html=True)


# ── Run ────────────────────────────────────────────────────────────────────────
if run:
    if not uploaded_files or not (3 <= len(uploaded_files) <= 10):
        st.error("Please upload between 3 and 10 PDF papers.")
        st.stop()

    with st.spinner("Sending papers to ResearchRadar..."):
        files_payload = [("files", (f.name, f.read(), "application/pdf")) for f in uploaded_files]
        data = {}
        if research_question:
            data["research_question"] = research_question
        if email_to:
            data["email_to"] = email_to

        try:
            response = requests.post(API_URL, files=files_payload, data=data, timeout=10)
        except requests.exceptions.ConnectionError:
            st.error("❌ Cannot connect to the API. Make sure your FastAPI server is running on port 8000.")
            st.stop()

    if response.status_code == 202:
        result = response.json()
        session_id = result.get("session_id", "—")

        st.success(f"✅ Papers accepted! Session ID: `{session_id}`")
        st.markdown(f'<p style="color:#6b6b80; font-size:0.85rem;">Processing {len(uploaded_files)} papers in the background. Check your terminal for live logs.</p>', unsafe_allow_html=True)

        # Show accepted files
        st.markdown('<div class="section-header">📁 Accepted Files</div>', unsafe_allow_html=True)
        for fname in result.get("files", []):
            st.markdown(f'<div class="agreement-card"><span class="card-body">📄 {fname}</span></div>', unsafe_allow_html=True)

        st.info("💡 The synthesis report will appear below once processing completes. Refresh or re-submit to check status.")

    else:
        st.error(f"API Error {response.status_code}: {response.text}")


# ── Results display (stored in session state) ──────────────────────────────────
if "report" in st.session_state:
    report = st.session_state["report"]

    # Stat row
    st.markdown(f"""
    <div class="stat-row">
        <div class="stat-card stat-papers">
            <div class="stat-number">{len(report.get('paper_summaries', []))}</div>
            <div class="stat-label">Papers Analyzed</div>
        </div>
        <div class="stat-card stat-agreements">
            <div class="stat-number">{len(report.get('agreements', []))}</div>
            <div class="stat-label">Agreements</div>
        </div>
        <div class="stat-card stat-contradictions">
            <div class="stat-number">{len(report.get('contradictions', []))}</div>
            <div class="stat-label">Contradictions</div>
        </div>
        <div class="stat-card stat-gaps">
            <div class="stat-number">{len(report.get('knowledge_gaps', []))}</div>
            <div class="stat-label">Knowledge Gaps</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Paper summaries
    st.markdown('<div class="section-header">📄 Paper Summaries</div>', unsafe_allow_html=True)
    for p in report.get("paper_summaries", []):
        with st.expander(f"📘 {p.get('title', 'Untitled')} — {', '.join(p.get('authors', [])[:2])}"):
            st.markdown(f"**Main Claim:** {p.get('main_claim', '')}")
            st.markdown(f"**Methodology:** {p.get('methodology', '')}")
            st.markdown("**Key Findings:**")
            for f in p.get("key_findings", []):
                st.markdown(f"- {f}")
            if p.get("limitations"):
                st.markdown("**Limitations:**")
                for l in p.get("limitations", []):
                    st.markdown(f"- {l}")

    # Contradictions
    if report.get("contradictions"):
        st.markdown('<div class="section-header">⚡ Contradictions</div>', unsafe_allow_html=True)
        for c in report["contradictions"]:
            severity = c.get("severity", "LOW")
            st.markdown(f"""
            <div class="contradiction-card">
                <div class="card-title">{c.get('topic', '')}</div>
                <div class="card-meta">
                    {c.get('paper_a_id')} vs {c.get('paper_b_id')} &nbsp;·&nbsp;
                    <span class="severity-{severity}">{severity}</span>
                </div>
                <div class="card-body">
                    <b>Paper A:</b> {c.get('position_a', '')}<br>
                    <b>Paper B:</b> {c.get('position_b', '')}
                </div>
            </div>
            """, unsafe_allow_html=True)

    # Agreements
    if report.get("agreements"):
        st.markdown('<div class="section-header">✅ Agreements</div>', unsafe_allow_html=True)
        for a in report["agreements"]:
            st.markdown(f'<div class="agreement-card"><div class="card-body">{a}</div></div>', unsafe_allow_html=True)

    # Knowledge gaps
    if report.get("knowledge_gaps"):
        st.markdown('<div class="section-header">🔭 Knowledge Gaps</div>', unsafe_allow_html=True)
        for g in report["knowledge_gaps"]:
            st.markdown(f"""
            <div class="gap-card">
                <div class="card-title">{g.get('topic', '')}</div>
                <div class="card-body">{g.get('explanation', '')}</div>
                <div class="card-body" style="margin-top:0.4rem; color:#ffd93d;">
                    💡 {g.get('suggested_future_research', '')}
                </div>
            </div>
            """, unsafe_allow_html=True)

    # Conclusion
    if report.get("overall_conclusion"):
        st.markdown('<div class="section-header">📌 Conclusion</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="paper-card"><div class="card-body">{report["overall_conclusion"]}</div></div>', unsafe_allow_html=True)