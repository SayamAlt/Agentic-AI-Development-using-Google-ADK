from google.adk import Agent, Workflow, Event
from google.genai import types

# Node 1: Generate a random city
city_generator_agent = Agent(
    name="city_generator_agent",
    model="gemini-3.5-flash-lite",
    instruction="Return the name of a random city. Return ONLY the name strictly."
)

# Node 2: Lookup time of that city
def lookup_city_time(node_input: str):
    return Event(output=node_input, state={
        "time_info": "10:00 AM",
        "city": node_input
    })

# # Node 3: generate a natural language response
# city_reporting_agent = Agent(
#     name="city_reporting_agent",
#     model="gemini-3.5-flash-lite",
#     instruction="Based on the provided data, please answer in one line about the current time in that city."
# )

# # Node 4: Send the final message to the user
# def generate_city_report(node_input: str):
#     return Event(message=f"{node_input}\nWORKFLOW COMPLETED!")

# Node 3: Generate an interesting fact about a city
city_fact_agent = Agent(
    name="city_fact_agent",
    model="gemini-3.5-flash-lite",
    instruction="Reveal an extremely interesting fact about the provided city."
)

# Node 4: Build the final report
def build_city_report(node_input: str, city: str, time_info: str = ""):
    report = (
        f"City: {city}\n"
        f"Local Time: {time_info}\n"
        f"Interesting Fact: {node_input}"
    )

    return Event(
        content=types.Content(
            role="model",
            parts=[types.Part(text=report)]
        )
    )

# Build the workflow
root_agent = Workflow(
    name="root_agent",
    edges=[
        (
            "START",
            city_generator_agent,
            lookup_city_time,
            city_fact_agent,
            build_city_report
            # city_reporting_agent,
            # generate_city_report
        )
    ]
)
