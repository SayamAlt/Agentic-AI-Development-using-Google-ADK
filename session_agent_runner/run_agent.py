import asyncio
from dotenv import load_dotenv
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from session_agent.agent import root_agent

load_dotenv("session_agent/.env") # This is automatically done by adk web; an independent script must do it itself

APP_NAME = "session_agent"
USER_ID = "sayam"

# Create a Session Service which stores and manages sessions
session_service = InMemorySessionService()

# Create a runner to connect the agent to the session service
runner = Runner(
    agent=root_agent,
    app_name=APP_NAME,
    session_service=session_service
)

# Create a session (one conversation)
def create_session():
    session = asyncio.run(
        session_service.create_session(
            app_name=APP_NAME, # session_id is automatically generated
            user_id=USER_ID
        )
    )
    
    print("New session created")
    print(f"ID: {session.id}")
    print(f"App Name: {session.app_name}")
    print(f"User ID: {session.user_id}")
    print(f"Number of Events: {len(session.events)}\n")
    
    return session

# Send one message to a session via the runner
def ask(session_id: str, text: str):
    print(f"User Message: {text}")
    
    message = types.Content(
        role="user",
        parts=[types.Part(text=text)]
    )
    
    for event in runner.run(
        user_id=USER_ID,
        session_id=session_id,
        new_message=message
    ):
        if event.is_final_response():
            print(f"Agent: {event.content.parts[0].text}\n")
            
print("Conversation 1")
sess1 = create_session()
ask(sess1.id, "Hi, my name is Sayam")
ask(sess1.id, "What is my name?") # same session -> memory exists

print("Conversation 2")
sess2 = create_session()
ask(sess2.id, "What is my name?") # new session -> no prior memory