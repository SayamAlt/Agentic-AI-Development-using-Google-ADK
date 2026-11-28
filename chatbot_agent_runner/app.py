import streamlit as st
import chat_service

USER_ID = "sayam"

st.set_page_config(page_title="AI Assistant", page_icon="🤖", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
    min-height: 100vh;
}

section[data-testid="stSidebar"] {
    background: rgba(255,255,255,0.04);
    border-right: 1px solid rgba(255,255,255,0.08);
}

section[data-testid="stSidebar"] * {
    color: #e2e8f0 !important;
}

.sidebar-header {
    padding: 1.5rem 0 0.5rem;
    text-align: center;
}

.sidebar-logo {
    font-size: 2.4rem;
}

.sidebar-title {
    font-size: 1.3rem;
    font-weight: 700;
    color: #a78bfa !important;
    letter-spacing: 0.02em;
}

.sidebar-user {
    font-size: 0.78rem;
    color: #94a3b8 !important;
    margin-top: 0.2rem;
}

.chat-welcome {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    height: 60vh;
    text-align: center;
    color: #94a3b8;
}

.chat-welcome-icon {
    font-size: 3.5rem;
    margin-bottom: 1rem;
}

.chat-welcome-title {
    font-size: 1.6rem;
    font-weight: 700;
    color: #e2e8f0;
    margin-bottom: 0.5rem;
}

.stChatMessage {
    background: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(255,255,255,0.06) !important;
    border-radius: 12px !important;
    margin-bottom: 0.5rem !important;
}

.stButton > button {
    border-radius: 8px !important;
    font-weight: 500 !important;
    transition: all 0.2s ease !important;
}

.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #7c3aed, #a78bfa) !important;
    border: none !important;
    color: white !important;
}

.stButton > button[kind="secondary"] {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    color: #cbd5e1 !important;
}

.stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 15px rgba(124,58,237,0.3) !important;
}

.delete-btn > button {
    background: rgba(239,68,68,0.1) !important;
    border: 1px solid rgba(239,68,68,0.3) !important;
    color: #f87171 !important;
    padding: 0.2rem 0.5rem !important;
    font-size: 0.75rem !important;
}

.delete-btn > button:hover {
    background: rgba(239,68,68,0.25) !important;
    box-shadow: 0 4px 12px rgba(239,68,68,0.2) !important;
}

.stChatInputContainer {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 12px !important;
}

.stSpinner > div {
    border-top-color: #a78bfa !important;
}

.session-row {
    display: flex;
    align-items: center;
    gap: 6px;
    margin-bottom: 4px;
}
</style>
""", unsafe_allow_html=True)

if "session_id" not in st.session_state:
    st.session_state.session_id = None

if "pending_delete" not in st.session_state:
    st.session_state.pending_delete = None

with st.sidebar:
    st.markdown("""
    <div class="sidebar-header">
        <div class="sidebar-logo">🤖</div>
        <div class="sidebar-title">AI Assistant</div>
        <div class="sidebar-user">Logged in as: Sayam</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

    if st.button("➕ New Chat", use_container_width=True, type="primary"):
        st.session_state.session_id = chat_service.create_session(USER_ID)
        st.rerun()

    st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
    st.markdown("<p style='font-size:0.8rem;color:#64748b;text-transform:uppercase;letter-spacing:0.08em;font-weight:600;margin-bottom:0.5rem'>Your Chats</p>", unsafe_allow_html=True)

    sessions = chat_service.list_sessions(USER_ID)

    if not sessions:
        st.markdown("<p style='font-size:0.82rem;color:#475569;text-align:center;padding:1rem 0'>No chats yet</p>", unsafe_allow_html=True)
    else:
        for s in sessions:
            is_active = s["id"] == st.session_state.session_id
            col1, col2 = st.columns([5, 1])
            with col1:
                if st.button(
                    s["title"],
                    key=f"open_{s['id']}",
                    use_container_width=True,
                    type="primary" if is_active else "secondary"
                ):
                    st.session_state.session_id = s["id"]
                    st.session_state.pending_delete = None
                    st.rerun()
            with col2:
                st.markdown('<div class="delete-btn">', unsafe_allow_html=True)
                if st.button("🗑", key=f"del_{s['id']}"):
                    st.session_state.pending_delete = s["id"]
                st.markdown('</div>', unsafe_allow_html=True)

    if st.session_state.pending_delete:
        del_id = st.session_state.pending_delete
        st.markdown("<div style='margin-top:1rem;padding:0.75rem;background:rgba(239,68,68,0.08);border:1px solid rgba(239,68,68,0.2);border-radius:8px'>", unsafe_allow_html=True)
        st.markdown("<p style='font-size:0.82rem;color:#fca5a5;margin-bottom:0.5rem'>Delete this chat?</p>", unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        with c1:
            if st.button("Yes", key="confirm_delete", use_container_width=True, type="primary"):
                chat_service.delete_session(USER_ID, del_id)
                if st.session_state.session_id == del_id:
                    st.session_state.session_id = None
                st.session_state.pending_delete = None
                st.rerun()
        with c2:
            if st.button("No", key="cancel_delete", use_container_width=True):
                st.session_state.pending_delete = None
                st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

session_id = st.session_state.session_id

if session_id is None:
    st.markdown("""
    <div class="chat-welcome">
        <div class="chat-welcome-icon">🤖</div>
        <div class="chat-welcome-title">Welcome to AI Assistant</div>
        <p style="color:#64748b;font-size:0.95rem">Start a new chat or pick one from the sidebar.</p>
    </div>
    """, unsafe_allow_html=True)
else:
    for msg in chat_service.get_messages(USER_ID, session_id):
        with st.chat_message(msg["role"]):
            st.markdown(msg["text"])

prompt = st.chat_input("Ask anything...")
if prompt:
    if session_id is None:
        session_id = chat_service.create_session(USER_ID)
        st.session_state.session_id = session_id

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            reply = chat_service.send_message(USER_ID, session_id, prompt)
        st.markdown(reply)

    st.rerun()