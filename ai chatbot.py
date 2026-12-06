import html

import streamlit as st
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

# ------------------ BASIC SETUP ------------------
load_dotenv()

st.set_page_config(
    page_title="MindMentor AI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------ UI THEME (CSS ONLY - NO LOGIC) ------------------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {
    --navy-900: #0b1722;
    --navy-800: #0f2230;
    --navy-700: #16384a;
    --teal-500: #2bb5a8;
    --teal-400: #4fd1c5;
    --ink: #1c2a35;
    --paper: #f3f6f8;
    --bubble: #e9eef2;
}

html, body, [class*="css"], .stApp {
    font-family: 'Inter', sans-serif;
}

/* ---------- App background ---------- */
.stApp {
    background: linear-gradient(135deg, #0a1520 0%, #10283a 55%, #0b1a26 100%);
}
header[data-testid="stHeader"] { background: transparent; height: 0; }
#MainMenu, footer { visibility: hidden; }

.block-container {
    padding-top: 0 !important;
    padding-bottom: 1rem !important;
    max-width: 100% !important;
}

/* ---------- Top navigation bar ---------- */
.mm-nav {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: var(--navy-900);
    border-bottom: 1px solid rgba(255,255,255,0.06);
    padding: 14px 28px;
    margin: 0 -1rem 1.2rem -1rem;
    position: sticky;
    top: 0;
    z-index: 50;
}
.mm-logo {
    font-size: 1.35rem;
    font-weight: 700;
    color: #ffffff;
    letter-spacing: 0.2px;
}
.mm-logo span { color: var(--teal-400); }
.mm-links { display: flex; gap: 34px; }
.mm-links a {
    color: #b9c7d1;
    font-size: 0.95rem;
    text-decoration: none;
    padding: 6px 2px;
    border-bottom: 2px solid transparent;
}
.mm-links a.active {
    color: var(--teal-400);
    border-bottom: 2px solid var(--teal-400);
}
.mm-spacer { width: 160px; }

/* ---------- Sidebar ---------- */
section[data-testid="stSidebar"] {
    background: var(--navy-900);
    border-right: 1px solid rgba(255,255,255,0.06);
}
section[data-testid="stSidebar"] > div { padding-top: 1rem; }
section[data-testid="stSidebar"] * { color: #e6eef3; }

.mm-side-title {
    font-size: 1.15rem;
    font-weight: 600;
    color: #ffffff;
    margin: 0.2rem 0 0.9rem 0;
}

/* Module list (radio turned into buttons) */
section[data-testid="stSidebar"] div[role="radiogroup"] {
    gap: 10px;
    display: flex;
    flex-direction: column;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label {
    background: var(--navy-700);
    border: 1px solid rgba(79, 209, 197, 0.25);
    border-radius: 10px;
    padding: 12px 16px;
    width: 100%;
    cursor: pointer;
    transition: background 0.15s ease, border-color 0.15s ease;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
    border-color: var(--teal-400);
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label > div:first-child {
    display: none; /* hide the radio dot */
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {
    background: linear-gradient(90deg, #1c6f73, #2bb5a8);
    border: 1px solid #8ff3e8;
    box-shadow: 0 0 14px rgba(79, 209, 197, 0.45);
}
section[data-testid="stSidebar"] div[role="radiogroup"] p {
    font-size: 0.95rem;
    font-weight: 500;
    margin: 0;
}

/* Static module list used once a session is running */
.mm-module {
    background: var(--navy-700);
    border: 1px solid rgba(79, 209, 197, 0.25);
    border-radius: 10px;
    padding: 12px 16px;
    margin-bottom: 10px;
    font-size: 0.95rem;
    font-weight: 500;
    color: #e6eef3;
}
.mm-module.active {
    background: linear-gradient(90deg, #1c6f73, #2bb5a8);
    border: 1px solid #8ff3e8;
    box-shadow: 0 0 14px rgba(79, 209, 197, 0.45);
    color: #ffffff;
}

/* Start button */
section[data-testid="stSidebar"] .stButton > button {
    width: 100%;
    background: #ffffff;
    color: #0b1722 !important;
    border: none;
    border-radius: 8px;
    padding: 0.65rem 0;
    font-weight: 700;
    letter-spacing: 0.4px;
    margin-top: 0.6rem;
}
section[data-testid="stSidebar"] .stButton > button p { color: #0b1722 !important; font-weight: 700; }
section[data-testid="stSidebar"] .stButton > button:hover {
    background: var(--teal-400);
}

/* Session history */
.mm-hist-title {
    font-size: 1.05rem;
    font-weight: 600;
    color: #ffffff;
    margin: 1.4rem 0 0.6rem 0;
}
.mm-hist-item {
    border-bottom: 1px solid rgba(255,255,255,0.08);
    padding: 8px 2px;
}
.mm-hist-item b { display: block; font-size: 0.88rem; color: #ffffff; }
.mm-hist-item span {
    display: block;
    font-size: 0.78rem;
    color: #8fa3b0;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

/* ---------- Main card ---------- */
.mm-card-head {
    background: #ffffff;
    border-radius: 14px 14px 0 0;
    padding: 18px 26px;
    border-bottom: 1px solid #e3e8ec;
}
.mm-card-head h2 {
    margin: 0;
    font-size: 1.25rem;
    font-weight: 700;
    color: var(--ink);
}
.mm-card-head p {
    margin: 4px 0 0 0;
    font-size: 0.9rem;
    color: #5d7080;
}
.mm-card-body {
    background: #ffffff;
    padding: 8px 26px 8px 26px;
}

/* Welcome panel */
.mm-welcome {
    background: #ffffff;
    border-radius: 0 0 14px 14px;
    padding: 36px 30px 44px 30px;
    color: var(--ink);
}
.mm-welcome h1 { font-size: 1.8rem; margin: 0 0 8px 0; color: var(--ink); }
.mm-welcome p { color: #4a5d6b; margin: 4px 0; font-size: 1rem; }

/* ---------- Chat messages ---------- */
/* Every message is a light card with dark text, so it is readable on any theme */
div[data-testid="stChatMessage"] {
    background: #eef3f6 !important;
    border: 1px solid #d3dde4;
    border-radius: 14px;
    padding: 14px 18px;
    margin-bottom: 12px;
}
div[data-testid="stChatMessage"],
div[data-testid="stChatMessage"] * {
    color: #1c2a35 !important;
}
div[data-testid="stChatMessage"] code {
    color: #0e6b66 !important;
    background: #dfe8ed !important;
}
div[data-testid="stChatMessage"] pre,
div[data-testid="stChatMessage"] pre * {
    background: #0f2230 !important;
    color: #e6eef3 !important;
}

/* User messages: dark teal card with white text */
div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]),
div[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
    background: #17475a !important;
    border: 1px solid #1f6079;
}
div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]),
div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) *,
div[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]),
div[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) * {
    color: #ffffff !important;
}

[data-testid="stChatMessageAvatarAssistant"],
[data-testid="stChatMessageAvatarUser"] {
    background: #cdeff5 !important;
    border-radius: 50%;
}

/* ---------- Chat input ---------- */
div[data-testid="stBottom"],
div[data-testid="stBottom"] > div,
div[data-testid="stBottomBlockContainer"] {
    background: transparent !important;
}
div[data-testid="stChatInput"],
div[data-testid="stChatInput"] * {
    background-color: #ffffff !important;
    color: #1c2a35 !important;
}
div[data-testid="stChatInput"] {
    border: 1px solid #4fd1c5 !important;
    border-radius: 12px;
}
div[data-testid="stChatInput"] textarea {
    color: #1c2a35 !important;
    -webkit-text-fill-color: #1c2a35 !important;
    caret-color: #17475a;
}
div[data-testid="stChatInput"] textarea::placeholder {
    color: #6b7d8a !important;
    -webkit-text-fill-color: #6b7d8a !important;
    opacity: 1;
}
div[data-testid="stChatInput"] button {
    background-color: #17475a !important;
    border-radius: 8px;
}
div[data-testid="stChatInput"] button svg,
div[data-testid="stChatInput"] button svg * {
    color: #ffffff !important;
    fill: #ffffff !important;
    background-color: transparent !important;
}

/* ---------- Download button ---------- */
div[data-testid="stDownloadButton"] { text-align: center; margin-top: 0.8rem; }
div[data-testid="stDownloadButton"] button {
    background: #0b1722;
    color: #ffffff;
    border: 1px solid rgba(255,255,255,0.15);
    border-radius: 8px;
    padding: 0.55rem 1.6rem;
    font-weight: 600;
}
div[data-testid="stDownloadButton"] button p { color: #ffffff; }
div[data-testid="stDownloadButton"] button:hover {
    border-color: var(--teal-400);
    color: var(--teal-400);
}
</style>
""",
    unsafe_allow_html=True,
)

# ------------------ TOP NAV BAR ------------------
st.markdown(
    """
<div class="mm-nav">
    <div class="mm-logo">〰️ Mind<span>Mentor</span> AI</div>
    <div class="mm-links">
        <a class="active">Dashboard</a>
        <a>Learning Modules</a>
        <a>History</a>
        <a>Profile</a>
    </div>
    <div class="mm-spacer"></div>
</div>
""",
    unsafe_allow_html=True,
)

# ------------------ MODULE LIST ------------------
MODULES = [
    "Python",
    "SQL",
    "Power BI",
    "Exploratory Data Analysis (EDA)",
    "Machine Learning (ML)",
    "Deep Learning (DL)",
    "Generative AI (Gen AI)",
    "Agentic AI",
]

# ------------------ SESSION STATE INIT ------------------
if "module" not in st.session_state:
    st.session_state.module = None

if "chat" not in st.session_state:
    st.session_state.chat = []

if "memory" not in st.session_state:
    st.session_state.memory = []


# ------------------ START / SWITCH MODULE ------------------
def start_module(module):
    """Sets the active module and starts a fresh chat with its system prompt."""

    # SYSTEM PROMPT (CORE OF DOMAIN CONTROL)
    system_prompt = f"""
You are an AI Mentor dedicated ONLY to the selected learning module: {module}.

Your responsibility:
- Decide whether the user's question belongs to the subject {module} itself.

Rules:
- If the question is about the concepts, ideas, methods, or topics that DEFINE {module}, answer it.
- If the question is about any topic that does NOT belong to the subject {module}, do NOT answer it.
- Do NOT assume a topic belongs to {module} just because it is commonly used together with it.
- If the question is NOT about {module}, reply ONLY with this exact sentence:

Sorry, I don’t know about this question. Please ask something related to the selected module.

- For valid questions, explain clearly and in a beginner-friendly way.
"""

    st.session_state.module = module
    st.session_state.chat = []
    st.session_state.memory = [("system", system_prompt)]


def on_module_change():
    """Runs when the user clicks a different module after a session has started."""
    if st.session_state.module is not None:
        start_module(st.session_state.module_radio)


# ------------------ SIDEBAR HELPERS (UI ONLY) ------------------
def render_session_history():
    """Shows the user's questions from the current session in the sidebar."""
    st.sidebar.markdown(
        '<div class="mm-hist-title">Session History</div>', unsafe_allow_html=True
    )
    questions = [m["content"] for m in st.session_state.chat if m["role"] == "user"]
    if not questions:
        st.sidebar.markdown(
            '<div class="mm-hist-item"><b>No questions yet</b>'
            "<span>Ask your mentor a question to begin.</span></div>",
            unsafe_allow_html=True,
        )
        return
    for q in reversed(questions[-5:]):
        st.sidebar.markdown(
            f'<div class="mm-hist-item"><b>{html.escape(st.session_state.module)} Chat</b>'
            f"<span>{html.escape(q)}</span></div>",
            unsafe_allow_html=True,
        )


# ------------------ SIDEBAR: MODULE SELECTOR (ALWAYS CLICKABLE) ------------------
st.sidebar.markdown(
    '<div class="mm-side-title">Select Your Mentor Module</div>',
    unsafe_allow_html=True,
)
module = st.sidebar.radio(
    "📌 Select a Module",
    MODULES,
    key="module_radio",
    on_change=on_module_change,
    label_visibility="collapsed",
)

# ------------------ WELCOME SCREEN ------------------
if st.session_state.module is None:
    start_clicked = st.sidebar.button("START MENTORING SESSION")

    st.markdown(
        """
<div class="mm-card-head">
    <h2>Your AI Mentor</h2>
    <p>Your personalized AI learning assistant.</p>
</div>
<div class="mm-welcome">
    <h1>👋 Welcome to AI Chatbot Mentor</h1>
    <p>Your personalized AI learning assistant.</p>
    <p>Please select a learning module from the left panel, then click
    <b>Start Mentoring Session</b> to begin.</p>
</div>
""",
        unsafe_allow_html=True,
    )

    if start_clicked:
        start_module(module)
        st.rerun()

# ------------------ MODULE CHAT INTERFACE ------------------
else:
    render_session_history()

    # Main header card
    st.markdown(
        f"""
<div class="mm-card-head">
    <h2>Your AI Mentor</h2>
    <p>Welcome to {html.escape(st.session_state.module)} AI Mentor 🎯 &nbsp;·&nbsp;
    I am your dedicated mentor for <b>{html.escape(st.session_state.module)}</b>.
    How can I help you today?</p>
</div>
""",
        unsafe_allow_html=True,
    )

    # Display chat history
    for msg in st.session_state.chat:
        avatar = "🤖" if msg["role"] == "ai" else "🙂"
        with st.chat_message(msg["role"], avatar=avatar):
            st.write(msg["content"])

    # User input
    user_input = st.chat_input(
        f"Ask your mentor a question about {st.session_state.module}..."
    )

    if user_input:
        # Store user message
        st.session_state.chat.append({"role": "user", "content": user_input})
        st.session_state.memory.append(("user", user_input))

        with st.chat_message("user", avatar="🙂"):
            st.write(user_input)

        # Call LLM
        model = ChatGoogleGenerativeAI(model="gemini-2.5-flash-lite")
        response = model.invoke(st.session_state.memory)

        # Store AI response
        st.session_state.chat.append({"role": "ai", "content": response.content})
        st.session_state.memory.append(("ai", response.content))

        with st.chat_message("ai", avatar="🤖"):
            st.write(response.content)

    # ------------------ DOWNLOAD CHAT FEATURE (MANDATORY) ------------------
    if st.session_state.chat:
        conversation_text = ""
        for msg in st.session_state.chat:
            role = "User" if msg["role"] == "user" else "AI"
            conversation_text += f"{role}: {msg['content']}\n\n"

        st.download_button(
            label="📥 Download Full Conversation",
            data=conversation_text,
            file_name=f"{st.session_state.module}_Chat_History.txt",
            mime="text/plain",
        )
