from google.adk.agents import Agent
from google.adk.events import Event
import asyncio
from typing import AsyncGenerator

# def get_weather(city: str) -> dict:
#     """ Get the current weather for a city. """
#     return {
#         "city": city,
#         "temperature_c": 32,
#         "condition": "sunny"
#     }

# A streaming tool: as an async generator instead of a normal function
# yield Event(message=...) -> a progress update, sent to the user right away
# yield a dictionary (only once) -> the final result, the only thing the model views
async def get_weather(city: str) -> AsyncGenerator[Event | dict, None]:
    """ Get the current weather for a city. """
    yield Event(message="[Calling the weather service...]\n", partial=True)
    await asyncio.sleep(1)

    yield Event(message=f"[Fetching weather for {city}...]\n", partial=True)
    await asyncio.sleep(1)

    yield {
        "city": city,
        "temperature_c": 32,
        "condition": "sunny"
    }

def after_model_callback(callback_context, llm_response):
    if llm_response.partial:
        return None # Skip partial events

    print("[After Model Callback]", end="", flush=True)

root_agent = Agent(
    model='gemini-3.5-flash-lite',
    name='streaming_agent',
    description='A helpful assistant for user questions.',
    instruction="""
        You are a helpful, friendly, and personalized assistant.
        Use the get_weather tool when a user asks about the weather.
    """,
    tools=[get_weather],
    after_model_callback=after_model_callback
)
