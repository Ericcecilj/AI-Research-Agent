import streamlit as st
from agent import run_research_agent, answer_followup
import time

st.set_page_config(page_title="AI Research Agent", page_icon="🔬", layout="wide")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    * { font-family: 'Inter', sans-serif; }
    .stApp { background-color: #0a0a0a; }
    
    .hero {
        text-align: center;
        padding: 70px 0 50px 0;
    }
    .hero-badge {
        display: inline-block;
        background: #111;
        border: 1px solid #222;
        color: #666;
        font-size: 12px;
        letter-spacing: 2px;
        text-transform: uppercase;
        padding: 6px 16px;
        border-radius: 20px;
        margin-bottom: 24px;
    }
    .hero h1 {
        font-size: 56px;
        font-weight: 700;
        color: #ffffff;
        letter-spacing: -2px;
        line-height: 1.1;
        margin-bottom: 16px;
    }
    .hero h1 span { color: #3b82f6; }
    .hero p {
        font-size: 18px;
        color: #555;
        font-weight: 300;
        max-width: 500px;
        margin: 0 auto;
    }
    
    .search-container {
        max-width: 700px;
        margin: 0 auto 60px auto;
    }
    
    .step-card {
        background: #111;
        border: 1px solid #1e1e1e;
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 16px;
        transition: border-color 0.3s;
    }
    .step-card.active {
        border-color: #3b82f6;
        background: #0d1525;
    }
    .step-card.done {
        border-color: #1a3a2a;
        background: #0a1a12;
    }
    .step-number {
        font-size: 11px;
        color: #444;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 6px;
    }
    .step-title {
        font-size: 15px;
        color: #ccc;
        font-weight: 500;
    }
    .step-title.done { color: #4ade80; }
    .step-title.active { color: #93c5fd; }
    
    .report-container {
        background: #111;
        border: 1px solid #1e1e1e;
        border-radius: 16px;
        padding: 40px;
        margin: 30px 0;
    }
    .report-container h1, .report-container h2, .report-container h3 {
        color: #ffffff;
        font-weight: 600;
    }
    .report-container p, .report-container li {
        color: #aaaaaa;
        line-height: 1.8;
        font-size: 15px;
    }
    .report-container strong { color: #dddddd; }
    
    .source-pill {
        display: inline-block;
        background: #111;
        border: 1px solid #222;
        color: #666;
        font-size: 12px;
        padding: 4px 12px;
        border-radius: 20px;
        margin: 4px;
        text-decoration: none;
    }
    
    .chat-container {
        background: #111;
        border: 1px solid #1e1e1e;
        border-radius: 16px;
        padding: 30px;
        margin-top: 20px;
    }
    .chat-label {
        font-size: 11px;
        color: #444;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 20px;
    }
    .user-msg {
        background: #1a1a1a;
        border-radius: 12px;
        padding: 14px 18px;
        margin: 10px 0;
        color: #ddd;
        font-size: 14px;
        text-align: right;
    }
    .ai-msg {
        background: #0d1525;
        border: 1px solid #1e3a5f;
        border-radius: 12px;
        padding: 14px 18px;
        margin: 10px 0;
        color: #aaa;
        font-size: 14px;
    }
    
    .stat-box {
        background: #111;
        border: 1px solid #1e1e1e;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
    }
    .stat-number {
        font-size: 32px;
        font-weight: 700;
        color: #3b82f6;
    }
    .stat-label {
        font-size: 12px;
        color: #555;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-top: 4px;
    }
    
    div[data-testid="stTextInput"] input {
        background: #111 !important;
        border: 1px solid #222 !important;
        border-radius: 12px !important;
        color: #ffffff !important;
        padding: 16px 20px !important;
        font-size: 16px !important;
        font-family: 'Inter', sans-serif !important;
    }
    div[data-testid="stTextInput"] input:focus {
        border-color: #3b82f6 !important;
        box-shadow: 0 0 0 2px rgba(59, 130, 246, 0.1) !important;
    }
    div[data-testid="stTextInput"] input::placeholder { color: #444 !important; }
    
    div[data-testid="stButton"] button {
        background: #3b82f6 !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 12px !important;
        font-weight: 500 !important;
        font-size: 15px !important;
        padding: 14px !important;
        font-family: 'Inter', sans-serif !important;
        letter-spacing: 0.3px !important;
    }
    div[data-testid="stButton"] button:hover {
        background: #2563eb !important;
    }
    
    .divider {
        border: none;
        border-top: 1px solid #1e1e1e;
        margin: 40px 0;
    }
    
    .section-title {
        font-size: 22px;
        font-weight: 600;
        color: #ffffff;
        margin-bottom: 6px;
    }
    .section-sub {
        font-size: 14px;
        color: #555;
        margin-bottom: 24px;
    }
</style>
""", unsafe_allow_html=True)


# Hero
st.markdown("""
<div class="hero">
    <div class="hero-badge">⚡ Powered by GPT-4o + Live Web Search</div>
    <h1>AI <span>Research</span> Agent</h1>
    <p>Enter any topic. The agent searches the web, reads sources, and writes a full research report — automatically.</p>
</div>
""", unsafe_allow_html=True)

# Search Bar
st.markdown('<div class="search-container">', unsafe_allow_html=True)
col_input, col_btn = st.columns([4, 1])
with col_input:
    topic = st.text_input("", placeholder="e.g. How does GPT-4 work?  /  Latest breakthroughs in robotics", label_visibility="collapsed")
with col_btn:
    research_btn = st.button("Research →", use_container_width=True)
st.markdown('</div>', unsafe_allow_html=True)

# Run Agent
if research_btn and topic:
    st.markdown('<hr class="divider">', unsafe_allow_html=True)
    
    col_steps, col_main = st.columns([1, 2.5], gap="large")
    
    with col_steps:
        st.markdown('<div class="section-title">Agent Steps</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-sub">Live progress</div>', unsafe_allow_html=True)
        
        steps = [
            "Breaking into sub-questions",
            "Searching question 1",
            "Searching question 2", 
            "Searching question 3",
            "Searching question 4",
            "Writing final report"
        ]
        
        step_placeholders = []
        for i, step in enumerate(steps):
            placeholder = st.empty()
            placeholder.markdown(f"""
            <div class="step-card">
                <div class="step-number">Step {i+1}</div>
                <div class="step-title">{step}</div>
            </div>
            """, unsafe_allow_html=True)
            step_placeholders.append(placeholder)
    
    with col_main:
        st.markdown('<div class="section-title">Research Report</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-sub">Generating...</div>', unsafe_allow_html=True)
        report_placeholder = st.empty()
        report_placeholder.markdown("""
        <div class="report-container" style="text-align:center;padding:80px;">
            <p style="color:#333;font-size:15px;">Agent is working...</p>
        </div>
        """, unsafe_allow_html=True)
    
    current_step = [0]
    
    def update_progress(message, percent):
        step_idx = current_step[0]
        if step_idx < len(step_placeholders):
            step_placeholders[step_idx].markdown(f"""
            <div class="step-card done">
                <div class="step-number">Step {step_idx+1}</div>
                <div class="step-title done">✓ {steps[step_idx]}</div>
            </div>
            """, unsafe_allow_html=True)
        current_step[0] += 1
        next_idx = current_step[0]
        if next_idx < len(step_placeholders):
            step_placeholders[next_idx].markdown(f"""
            <div class="step-card active">
                <div class="step-number">Step {next_idx+1}</div>
                <div class="step-title active">⟳ {steps[next_idx]}</div>
            </div>
            """, unsafe_allow_html=True)
    
    results = run_research_agent(topic, progress_callback=update_progress)
    
    # Mark all done
    for i, placeholder in enumerate(step_placeholders):
        placeholder.markdown(f"""
        <div class="step-card done">
            <div class="step-number">Step {i+1}</div>
            <div class="step-title done">✓ {steps[i]}</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.session_state.research_results = results
    st.session_state.followup_history = []
    
    with col_main:
        st.markdown('<div class="section-title">Research Report</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-sub">Generated from live web sources</div>', unsafe_allow_html=True)
        
        # Stats
        s1, s2, s3 = st.columns(3)
        with s1:
            st.markdown(f'<div class="stat-box"><div class="stat-number">{len(results["sub_questions"])}</div><div class="stat-label">Questions</div></div>', unsafe_allow_html=True)
        with s2:
            total_sources = sum(len(s) for s in results["sources"])
            st.markdown(f'<div class="stat-box"><div class="stat-number">{total_sources}</div><div class="stat-label">Sources</div></div>', unsafe_allow_html=True)
        with s3:
            word_count = len(results["report"].split())
            st.markdown(f'<div class="stat-box"><div class="stat-number">{word_count}</div><div class="stat-label">Words</div></div>', unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        report_placeholder.markdown(f'<div class="report-container">{results["report"]}</div>', unsafe_allow_html=True)
        
        # Sources
        st.markdown('<div class="section-title" style="margin-top:30px;">Sources</div>', unsafe_allow_html=True)
        for question_sources in results["sources"]:
            for source in question_sources:
                if source.get("url"):
                    st.markdown(f'<a class="source-pill" href="{source["url"]}" target="_blank">🔗 {source["title"][:50]}...</a>', unsafe_allow_html=True)
        
        # Download
        st.markdown("<br>", unsafe_allow_html=True)
        st.download_button(
            "📥 Download Report",
            data=results["report"],
            file_name=f"research_{topic[:30].replace(' ', '_')}.txt",
            mime="text/plain",
            use_container_width=True
        )

# Follow-up Chat
if "research_results" in st.session_state:
    st.markdown('<hr class="divider">', unsafe_allow_html=True)
    
    st.markdown("""
    <div class="chat-container">
        <div class="chat-label">💬 Ask follow-up questions about the report</div>
    """, unsafe_allow_html=True)
    
    if "followup_history" not in st.session_state:
        st.session_state.followup_history = []
    
    for msg in st.session_state.followup_history:
        if msg["role"] == "user":
            st.markdown(f'<div class="user-msg">👤 {msg["content"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="ai-msg">🤖 {msg["content"]}</div>', unsafe_allow_html=True)
    
    fu_col1, fu_col2 = st.columns([4, 1])
    with fu_col1:
        followup = st.text_input("", placeholder="Ask anything about the research...", key="followup_input", label_visibility="collapsed")
    with fu_col2:
        if st.button("Ask →", use_container_width=True):
            if followup:
                with st.spinner(""):
                    answer = answer_followup(followup, st.session_state.research_results["report"], st.session_state.followup_history)
                    st.session_state.followup_history.append({"role": "user", "content": followup})
                    st.session_state.followup_history.append({"role": "assistant", "content": answer})
                    st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)

elif not research_btn:
    st.markdown('<hr class="divider">', unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align:center;padding:40px;">
        <p style="color:#333;font-size:15px;">Enter a topic above to get started</p>
    </div>
    """, unsafe_allow_html=True)
