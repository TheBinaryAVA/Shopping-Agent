"""Streamlit UI for the AI shopping agent. Run with: uv run streamlit run app.py"""

import os

import streamlit as st

from src.agent import build_agent, chat

st.set_page_config(
    page_title="AI Shopping Agent",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded",
)

SAMPLE_QUESTIONS = [
    "Find me organic honey under $20 with 4.5+ rating",
    "Show organic snacks under $10",
    "What's the best rated coffee?",
    "Find dairy alternatives rated 4.5 or higher",
    "Cheapest grains you have?",
]

if "messages" not in st.session_state:
    st.session_state.messages = []


st.markdown(
    """
    <style>
    :root {
        --brand: #4f46e5;
        --brand-soft: rgba(79, 70, 229, 0.12);
        --success: #16a34a;
    }

    [data-testid="stAppViewContainer"] {
        background:
            radial-gradient(circle at 92% 8%, rgba(79, 70, 229, 0.09), transparent 24rem),
            var(--background-color);
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    .block-container {
        max-width: 1180px;
        padding-top: 2.25rem;
        padding-bottom: 5rem;
    }

    [data-testid="stSidebar"] {
        border-right: 1px solid rgba(127, 127, 127, 0.16);
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1.25rem;
    }

    [data-testid="stSidebar"] [data-testid="stButton"] button {
        border-radius: 10px;
        text-align: left;
        padding: 0.65rem 0.8rem;
        box-shadow: none;
    }

    [data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"] {
        text-align: center;
        font-weight: 650;
    }

    [data-testid="stChatMessage"] {
        border: 1px solid rgba(127, 127, 127, 0.14);
        border-radius: 14px;
        padding: 0.85rem 1rem;
        margin-bottom: 0.65rem;
        background: var(--secondary-background-color);
    }

    [data-testid="stChatInput"] {
        border-radius: 14px;
        box-shadow: 0 10px 28px rgba(15, 23, 42, 0.10);
    }

    [data-testid="stChatInput"] textarea {
        font-size: 0.95rem;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 16px;
    }

    .brand-mark {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 38px;
        height: 38px;
        margin-bottom: 0.55rem;
        border-radius: 11px;
        background: var(--brand);
        color: white;
        font-size: 1.1rem;
        box-shadow: 0 7px 18px rgba(79, 70, 229, 0.25);
    }

    .brand-name {
        font-size: 1.05rem;
        font-weight: 700;
        letter-spacing: -0.02em;
    }

    .brand-subtitle {
        color: var(--text-color);
        opacity: 0.62;
        font-size: 0.78rem;
        margin-top: 0.15rem;
    }

    .dashboard-eyebrow {
        color: var(--brand);
        font-size: 0.74rem;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
    }

    .dashboard-title {
        margin: 0.3rem 0 0.35rem;
        font-size: clamp(2rem, 4vw, 3.15rem);
        font-weight: 760;
        letter-spacing: -0.045em;
        line-height: 1.08;
    }

    .dashboard-description {
        max-width: 660px;
        color: var(--text-color);
        opacity: 0.68;
        font-size: 1rem;
        line-height: 1.6;
    }

    .status-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.45rem;
        padding: 0.45rem 0.72rem;
        border: 1px solid rgba(22, 163, 74, 0.25);
        border-radius: 999px;
        background: rgba(22, 163, 74, 0.08);
        color: var(--success);
        font-size: 0.78rem;
        font-weight: 700;
    }

    .status-dot {
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: currentColor;
        box-shadow: 0 0 0 3px rgba(22, 163, 74, 0.12);
    }

    .feature-card {
        min-height: 90px;
        padding: 0.9rem 1rem;
        border: 1px solid rgba(127, 127, 127, 0.14);
        border-radius: 14px;
        background: var(--secondary-background-color);
    }

    .feature-card strong {
        display: block;
        margin-bottom: 0.25rem;
        font-size: 0.9rem;
    }

    .feature-card span {
        color: var(--text-color);
        opacity: 0.62;
        font-size: 0.78rem;
        line-height: 1.45;
    }

    .chat-heading {
        margin: 0.25rem 0 0.7rem;
        font-size: 1.08rem;
        font-weight: 700;
    }

    @media (max-width: 640px) {
        .block-container {
            padding-top: 1.25rem;
        }

        .dashboard-title {
            font-size: 2.1rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def get_agent():
    return build_agent()


# ---------- Sidebar ----------
with st.sidebar:
    st.markdown(
        """
        <div class="brand-mark">S</div>
        <div class="brand-name">Shopping Agent</div>
        <div class="brand-subtitle">Product discovery workspace</div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("---")

    if st.button("➕ New chat", use_container_width=True, type="primary"):
        st.session_state.messages = []
        st.rerun()

    st.markdown("#### Quick searches")
    pending = None
    for q in SAMPLE_QUESTIONS:
        if st.button(q, use_container_width=True):
            pending = q

# ---------- Main ----------
left_header, right_header = st.columns([4, 1], vertical_alignment="center")
with left_header:
    st.markdown(
        """
        <div class="dashboard-eyebrow">Smart shopping workspace</div>
        <div class="dashboard-title">Find the right product,<br>without the endless scroll.</div>
        <div class="dashboard-description">
            Ask in plain language for recommendations, price comparisons, ratings,
            or help placing an order.
        </div>
        """,
        unsafe_allow_html=True,
    )
with right_header:
    st.markdown(
        '<div class="status-pill"><span class="status-dot"></span>Assistant ready</div>',
        unsafe_allow_html=True,
    )

st.write("")
feature_one, feature_two, feature_three = st.columns(3)
with feature_one:
    st.markdown(
        '<div class="feature-card"><strong>Natural-language search</strong>'
        "<span>Describe what you need, not the exact filters.</span></div>",
        unsafe_allow_html=True,
    )
with feature_two:
    st.markdown(
        '<div class="feature-card"><strong>Budget aware</strong>'
        "<span>Set a price ceiling and get relevant matches.</span></div>",
        unsafe_allow_html=True,
    )
with feature_three:
    st.markdown(
        '<div class="feature-card"><strong>Order-ready</strong>'
        "<span>Move from discovery to checkout in one chat.</span></div>",
        unsafe_allow_html=True,
    )

st.write("")
st.markdown('<div class="chat-heading">Conversation</div>', unsafe_allow_html=True)

if not os.getenv("GROQ_API_KEY"):
    st.error("GROQ_API_KEY is not set. Add it to a `.env` file in the project root.")
    st.stop()

with st.container(border=True):
    if not st.session_state.messages:
        st.caption("Start a conversation below or choose a quick search from the sidebar.")

    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])

prompt = st.chat_input("Ask for a product or place an order…") or pending

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking…"):
            try:
                reply = chat(get_agent(), st.session_state.messages)
            except Exception as e:
                reply = f"Sorry, something went wrong: `{e}`"
        st.markdown(reply)
    st.session_state.messages.append({"role": "assistant", "content": reply})
