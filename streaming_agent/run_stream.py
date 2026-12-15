import asyncio
from dotenv import load_dotenv

load_dotenv(".env") # adk web automatically pulls this; a script must do it itself

from google.adk.agents.run_config import RunConfig, StreamingMode
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from agent import root_agent

APP_NAME = "streaming_chatbot"
USER_ID = "sayam"

# Initialize a Session Service which stores and manages sessions
session_service = InMemorySessionService()

# Create a Runner that connects the agent to the session service
runner = Runner(
    agent=root_agent,
    app_name=APP_NAME,
    session_service=session_service
)

# Create a session (for each conversation)
# Session services are async in nature, so we need to wrap their underlying calls in asyncio.run()
session = asyncio.run(
    session_service.create_session(
        app_name=APP_NAME,
        user_id=USER_ID
    )
)

# Without streaming: wait for the entire reply
def ask(session_id: str, text: str):
    print(f"User: {text}")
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
            if event.content and event.content.parts:
                print(f"Agent: {event.content.parts[0].text}\n")

# With streaming: print each partial chunk as it arrives
def ask_streaming(session_id: str, text: str):
    print(f"User: {text}")
    message = types.Content(
        role="user",
        parts=[types.Part(text=text)]
    )

    print("Agent:", end="")

    for event in runner.run(
        user_id=USER_ID,
        session_id=session_id,
        new_message=message,
        run_config=RunConfig(streaming_mode=StreamingMode.SSE)
    ):
        if event.partial and event.content:
            print(event.content.parts[0].text or "", end="", flush=True)
        elif event.get_function_calls(): # this means the agent is invoking a tool
            print(f"[Calling {event.get_function_calls()[0].name}...]", end="", flush=True)

    print("\n")

# print("Without Streaming")
# ask(session.id, "Explain RAG in 4 short, clear, crisp, and concise paragraphs")

# print("With Streaming")
# ask_streaming(session.id, "What is Machine Learning")

# saved_session = asyncio.run(
#     session_service.get_session(
#         app_name=APP_NAME,
#         user_id=USER_ID,
#         session_id=session.id
#     )
# )

# if saved_session:
#     print(f"{len(saved_session.events)} events saved")

#     for event in saved_session.events:
#         if event.content and event.content.parts:
#             print(f"{event.author:15} -> {event.content.parts[0].text[:50]!r}")

print("With Streaming")
ask_streaming(session.id, "What is the weather in Kolkata? Suggest 3 things to do there today.")

# What got saved in the session?
# Tool calls and tool responses are saved as their own independent events (they have no text)
saved_session = asyncio.run(
    session_service.get_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=session.id
    )
)

if saved_session:
    print(f"{len(saved_session.events)} events saved")

    for event in saved_session.events:
        if event.get_function_calls():
            print(f"{event.author:15}: Tool Call -> {event.get_function_calls()[0].name}")
        elif event.get_function_responses():
            print(f"{event.author:15}: Tool Response -> {event.get_function_responses()[0].name}")
        elif event.content and event.content.parts:
            print(f"{event.author:15} -> {event.content.parts[0].text[:50]!r}")
        else:
            print(f"{event.author:15}: [no content]")
