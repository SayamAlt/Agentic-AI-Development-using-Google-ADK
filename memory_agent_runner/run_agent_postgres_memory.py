import asyncio, json, os
from dotenv import load_dotenv
from google.adk.sessions import InMemorySessionService
from google.adk.runners import Runner
from google.genai import types
from memory_agent.agent import root_agent
from postgres_memory_service import PostgresMemoryService

load_dotenv("memory_agent/.env")

APP_NAME = "memory_agent"

POSTGRES_DSN = os.getenv("POSTGRES_DSN", "postgresql://localhost/adk_memory")

session_service = InMemorySessionService()
memory_service = PostgresMemoryService(dsn=POSTGRES_DSN)

runner = Runner(
    app_name=APP_NAME,
    agent=root_agent,
    session_service=session_service,
    memory_service=memory_service
)

def chat(session, text):
    message = types.Content(role="user", parts=[types.Part(text=text)])
    print("\nUser:", text)

    for event in runner.run(
        user_id=session.user_id,
        session_id=session.id,
        new_message=message
    ):
        if event.is_final_response() and event.content and event.content.parts:
            print("\nAgent:", event.content.parts[0].text)

def save_to_memory(session):
    session = asyncio.run(
        session_service.get_session(
            app_name=APP_NAME,
            user_id=session.user_id,
            session_id=session.id
        )
    )

    asyncio.run(memory_service.add_session_to_memory(session))
    print(f"\n Session {session.id} saved to memory.")

def save_latest_turns_to_memory(session, num_turns=5):
    """ Saves the latest 'num_turns' of the session to memory. """
    session = asyncio.run(
        session_service.get_session(
            app_name=APP_NAME,
            user_id=session.user_id,
            session_id=session.id
        )
    )

    asyncio.run(memory_service.add_events_to_memory(
        app_name=APP_NAME,
        user_id=session.user_id,
        events=session.events[-num_turns:],
        session_id=session.id
    ))

    print(f"\n Latest {num_turns} turns of session {session.id} saved to memory.")

def show_memory_postgres():
    """ Displays everything stored in Postgres memory grouped by user and session. """
    import asyncpg

    async def _fetch():
        conn = await asyncpg.connect(POSTGRES_DSN)
        rows = await conn.fetch(
            "SELECT user_id, session_id, author, content_json FROM memory_events ORDER BY timestamp"
        )
        await conn.close()
        return rows

    print("\nMemory contents:")
    try:
        rows = asyncio.run(_fetch())
    except Exception as e:
        print(f"Error reading memory DB: {e}")
        print("\nEnd of memory contents.")
        return

    if not rows:
        print("No memory found.")
        print("\nEnd of memory contents.")
        return

    current_user, current_session = None, None
    for row in rows:
        user_id, session_id, author, content_json = row["user_id"], row["session_id"], row["author"], row["content_json"]
        if user_id != current_user:
            current_user = user_id
            print(f"\nUser: {user_id}")
        if session_id != current_session:
            current_session = session_id
            print(f"  Session: {session_id[:8]}")
        try:
            parts = json.loads(content_json).get("parts", [])
            text = " ".join(p.get("text", "") for p in parts if p.get("text"))
        except Exception:
            text = content_json
        if text:
            print(f"    {author}: {text}")

    print("\nEnd of memory contents.")

# # Session 1: Sayam chats with the agent; Memory is empty at the start.
# session1 = asyncio.run(session_service.create_session(app_name=APP_NAME, user_id="sayam"))
# chat(session1, "One cold coffee with less sugar, please.")
# # Save session 1 to memory
# save_to_memory(session1)
# show_memory_postgres() # Display memory after saving session 1

# # Session 2: Sayam chats with the agent again; Memory should have session 1.
# session2 = asyncio.run(session_service.create_session(app_name=APP_NAME, user_id="sayam"))
# chat(session2, "I am allergic to peanuts.")
# # Save session 2 to memory
# save_to_memory(session2)
# show_memory_postgres() # Display memory after saving session 2

# # Session 3: Another user, Varun, chats with the agent; Memory should have session 1 and 2 for Sayam.
# session3 = asyncio.run(session_service.create_session(app_name=APP_NAME, user_id="varun"))
# chat(session3, "One pav bhaji and gulab jamun, please.")
# save_to_memory(session3)
# show_memory_postgres() # Display memory after saving session 3

# # Session 2: Save only the latest n turns each time (add_events_to_memory)
# session2 = asyncio.run(session_service.create_session(app_name=APP_NAME, user_id="varun"))
# chat(session2, "One masala dosa with upma, please.")
# save_latest_turns_to_memory(session2, num_turns=2)
# show_memory_postgres() # Display memory after saving session 1

# chat(session2, "Add a cup of filter coffee to my order.")
# save_latest_turns_to_memory(session2, num_turns=2)
# show_memory_postgres() # Display memory after saving session 2

# Retrieve and leverage memory for a new session
session1 = asyncio.run(session_service.create_session(app_name=APP_NAME, user_id="sayam"))
chat(session1, "One cold coffee please, no sugar, 1 milk, and 2 cream with no butter since I am allergic to it.")
save_to_memory(session1)
show_memory_postgres() # Display memory after saving session 1

session2 = asyncio.run(session_service.create_session(app_name=APP_NAME, user_id="sayam"))
chat(session2, "Can I get my usual cold coffee?")
show_memory_postgres() # Display memory after session 2; The agent should recall the previous order and allergy information from memory