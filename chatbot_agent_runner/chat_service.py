import asyncio
from dotenv import load_dotenv
from google.genai import types
from google.adk.sessions import DatabaseSessionService
from google.adk.runners import Runner
from google.adk.events import Event
from chatbot_agent.agent import root_agent

load_dotenv("chatbot_agent/.env") # adk web invokes it automatically; here we have to do it ourselves

APP_NAME = "chatbot_agent"

# Create a Session Service to store and manage sessions
session_service = DatabaseSessionService(db_url="sqlite+aiosqlite:///./sessions.db")

# Create a runner to connect the agent to the session service
runner = Runner(
    agent=root_agent,
    app_name=APP_NAME,
    session_service=session_service
)

def _event_text(event) -> str:
    if not event.content or not event.content.parts:
        return ""
    
    return "".join(part.text or "" for part in event.content.parts)

def create_session(user_id: str) -> str:
    session = asyncio.run(
        session_service.create_session(
            app_name=APP_NAME,
            user_id=user_id
        )
    )
    
    return session.id

def send_message(user_id: str, session_id: str, text: str) -> str:
    message = types.Content(
        role="user",
        parts=[types.Part(text=text)]
    )
    
    response = ""
    
    for event in runner.run(
        user_id=user_id,
        session_id=session_id,
        new_message=message
    ):
        if event.is_final_response():
            response = _event_text(event)
            
    return response

def get_messages(user_id: str, session_id: str) -> list[dict]:
    session = asyncio.run(
        session_service.get_session(
            app_name=APP_NAME,
            user_id=user_id,
            session_id=session_id
        )
    )
    
    messages = []
    
    for event in session.events: # a session's history is a list of events
        text = _event_text(event)
        
        if text: # tool calls / tool results have no text, so we skip them
            role = "user" if event.author == "user" else "assistant"
            messages.append({"role": role, "text": text})
            
    return messages

def list_sessions(user_id: str) -> list[dict]:
    response = asyncio.run(
        session_service.list_sessions(
            app_name=APP_NAME,
            user_id=user_id
        )
    )
    
    sessions = sorted(response.sessions, key=lambda session: session.last_update_time, reverse=True)
    
    results = []
    
    for s in sessions:
        # list_sessions() doesn't include any events, so we need to load each session's history to fetch all events
        messages = get_messages(user_id=user_id, session_id=s.id)
        title = messages[0]["text"][:40] if messages else "New Chat"
        results.append({"id": s.id, "title": title})
        
    return results

def delete_session(user_id: str, session_id: str) -> None:
    asyncio.run(
        session_service.delete_session(
            app_name=APP_NAME,
            user_id=user_id,
            session_id=session_id
        )
    )

def add_event(user_id: str, session_id: str, text: str, author: str = "user") -> None:
    session = asyncio.run(
        session_service.get_session(
            app_name=APP_NAME,
            user_id=user_id,
            session_id=session_id
        )
    )
    
    event = Event(
        author=author,
        content=types.Content(
            role="user" if author == "user" else "model",
            parts=[types.Part(text=text)]
        )
    )
    asyncio.run(
        session_service.append_event(
            session=session, 
            event=event
        )
    )