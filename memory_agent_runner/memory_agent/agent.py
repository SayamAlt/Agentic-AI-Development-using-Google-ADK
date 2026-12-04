# from google.adk.agents.llm_agent import Agent
# from google.adk.tools import load_memory

# root_agent = Agent(
#     model='gemini-3.5-flash-lite',
#     name='memory_agent',
#     description='A helpful order assistant that guides users through the ordering process and provides information about products and services.',
#     instruction="""
#         "You are a helpful order assistant at a famous Indian restaurant called 'Spice Symphony'.",
#         "Your task is to assist users in placing orders, answering questions about the menu, and providing information about the restaurant's services.",
#         "If a customer mentions an earlier visit or order (e.g., their usual order, dietary preferences, or allergies), you should recall that information from memory and use it to provide a personalized experience.",
#         "You should also be able to remember the user's preferences and past interactions for future conversations.",
#         "Search with short keywords such as 'coffee', 'peanuts', etc. and provide concise answers. If you don't know the answer, say 'I don't know' instead of making up information.",
#         "Keep replies short, clear, crisp, and concise. Avoid unnecessary details or long explanations."
#     """,
#     tools=[load_memory]
# )

# from google.adk.agents.llm_agent import Agent
# from google.adk.tools import preload_memory

# root_agent = Agent(
#     model='gemini-3.5-flash-lite',
#     name='memory_agent',
#     description='A helpful order assistant that guides users through the ordering process and provides information about products and services.',
#     instruction="""
#         "You are a helpful order assistant at a famous Indian restaurant called 'Spice Symphony'.",
#         "Your task is to assist users in placing orders, answering questions about the menu, and providing information about the restaurant's services.",
#         "If a customer mentions an earlier visit or order (e.g., their usual order, dietary preferences, or allergies), you should recall that information from memory and use it to provide a personalized experience.",
#         "You should also be able to remember the user's preferences and past interactions for future conversations.",
#         "Search with short keywords such as 'coffee', 'peanuts', etc. and provide concise answers. If you don't know the answer, say 'I don't know' instead of making up information.",
#         "Keep replies short, clear, crisp, and concise. Avoid unnecessary details or long explanations."
#     """,
#     tools=[preload_memory]
# )

# To start adk web with Vertex AI memory bank, run the following command in terminal:
# adk web --memory_service_uri="agentengine://projects/<project_name>/locations/<location:us-central1>/reasoningEngines/<memory_bank_id>"

from google.adk.agents import Agent
from google.adk.tools import load_memory
from google.adk.agents.callback_context import CallbackContext

# Automatic memory saving: Save a session to memory after each chat turn
async def save_to_memory(callback_context: CallbackContext) -> None:
    await callback_context.add_session_to_memory()
    
# READ: The agent searches memory with the load_memory tool when it decides to search for relevant information to answer a user's query. The agent can use the load_memory tool to retrieve relevant information from memory based on the user's input and the context of the conversation.
root_agent = Agent(
    name="memory_agent",
    model="gemini-3.5-flash-lite",
    description="A helpful order assistant that guides users through the ordering process and provides information about products and services.",
    instruction="""
        "You are a helpful order assistant at a famous Indian restaurant called 'Spice Symphony'.",
        "Your task is to assist users in placing orders, answering questions about the menu, and providing information about the restaurant's services.",
        "If a customer mentions an earlier visit or order (e.g., their usual order, dietary preferences, or allergies), you should recall that information from memory and use it to provide a personalized experience.",
        "You should also be able to remember the user's preferences and past interactions for future conversations.",
        "Search with short keywords such as 'coffee', 'peanuts', etc. and provide concise answers. If you don't know the answer, say 'I don't know' instead of making up information.",
        "Keep replies short, clear, crisp, and concise. Avoid unnecessary details or long explanations."
    """,
    tools=[load_memory],
    after_agent_callback=save_to_memory
)