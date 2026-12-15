from google.adk.agents.run_config import RunConfig, StreamingMode
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from agent import root_agent
import streamlit as st
import asyncio
from dotenv import load_dotenv

load_dotenv(".env") # adk web does this automatically; a custom script needs to invoke it

APP_NAME = "streaming_chatbot"
USER_ID = "sayam"

# Create Runner and session once since Streamlit runs this file on every message
@st.cache_resource
def get_runner():
    session_service = InMemorySessionService()
    runner = Runner(agent=root_agent, app_name=APP_NAME, session_service=session_service)
    session = asyncio.run(session_service.create_session(app_name=APP_NAME, user_id=USER_ID))
    return runner, session.id

runner, session_id = get_runner()

# Stream the reply piece by piece
def stream_response(text: str):
    message = types.Content(role="user", parts=[types.Part(text=text)])

    for event in runner.run(
        user_id=USER_ID,
        session_id=session_id,
        new_message=message,
        run_config=RunConfig(streaming_mode=StreamingMode.SSE)
    ):
        if event.get_function_calls() and not event.partial: # When a tool is invoked by the model
            st.toast(f"Calling {event.get_function_calls()[0].name}")

        elif event.partial and event.content:
            chunk = event.content.parts[0].text or ""

            if event.author == root_agent.name: # AI Message
                yield chunk
            else: # Tool Message
                st.toast(chunk.strip())

# Chat UI
st.title("Streaming Chatbot")

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    st.chat_message(msg["role"]).write(msg["text"])

if prompt := st.chat_input("Ask something..."):
    st.chat_message("user").write(prompt)
    response = st.chat_message("assistant").write_stream(stream_response(prompt))

    st.session_state.messages.append({"role": "user", "text": prompt})
    st.session_state.messages.append({"role": "assistant", "text": response})
