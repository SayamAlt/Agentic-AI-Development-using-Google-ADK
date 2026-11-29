import asyncio
import warnings
from dotenv import load_dotenv
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from state_agent.agent import root_agent

warnings.filterwarnings("ignore")

load_dotenv("state_agent/.env") # adk web does this automatically; an independent script must do it itself

APP_NAME = "state_agent"
USER_ID = "Sayam"

# Create a SessionService to store and manage sessions
session_service = InMemorySessionService()

# Create a runner to connect the agent to the session service
runner = Runner(
    app_name=APP_NAME,
    session_service=session_service,
    agent=root_agent
)

# Create a session per conversation
def create_session():
    session = asyncio.run(
        session_service.create_session(
            app_name=APP_NAME,
            user_id=USER_ID,
            state={"name": "Sayam"}
        )
    )
    print(f"STATE at session creation: {session.state}")
    return session

# Send one message to a session through the Runner
def ask(session_id: str, text: str, state_delta: dict | None) -> None:
    print(f"User Message: {text}")
    
    message = types.Content(
        role="user",
        parts=[types.Part(text=text)]
    )
    
    for event in runner.run(
        user_id=USER_ID,
        session_id=session_id,
        new_message=message,
        state_delta=state_delta
    ):
        if event.is_final_response():
            print(f"Agent: {event.content.parts[0].text}\n")
            
def show_state(session_id: str) -> None:
    session = asyncio.run(
        session_service.get_session(
            app_name=APP_NAME,
            user_id=USER_ID,
            session_id=session_id
        )
    )
    
    print(f"Current State: {session.state}\n")
    
print("Conversation 1")
sess1 = create_session()
# ask(sess1.id, "Hi, my name is Sayam.")
# ask(sess1.id, "What is my name?")
# ask(sess1.id, "Hi, do you remember me?")
# ask(sess1.id, "I want to purchase the Apple smartwatch.")
# show_state(sess1.id)

# ask(sess1.id, "I want to buy television")
# ask(sess1.id, "What is its total price?")
# show_state(sess1.id)

# ask(sess1.id, "Well, I am rather interested in purchasing a cupboard")
# ask(sess1.id, "What is its price?")
# show_state(sess1.id)

ask(sess1.id, "What is a multi-agent system?", state_delta={"mode": "advanced"})
ask(sess1.id, "What is a multi-agent system?", state_delta={"mode": "intermediate"})

show_state(sess1.id)