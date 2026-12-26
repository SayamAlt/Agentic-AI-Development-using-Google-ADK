from google.adk.agents import Agent

course_agent = Agent(
    name='course_agent',
    model='gemini-3.5-flash-lite',
    description='Handles course information and recommendations.',
    instruction="Helps students find suitable CampusX courses."
)

refund_agent = Agent(
    name="refund_agent",
    model="gemini-3.5-flash-lite",
    description="Handles refund-related queries.",
    instruction="Assists students with refund-related queries."
)

technical_support_agent = Agent(
    name="technical_support_agent",
    model="gemini-3.5-flash-lite",
    description="Handles technical support queries.",
    instruction="Helps students resolve technical issues."
)

root_agent = Agent(
    name="nexuslearn_coordinator",
    model="gemini-3.5-flash-lite",
    description="Main coordinator for NexusLearn student support.",
    instruction="Understands student queries and delegate to suitable agents.",
    sub_agents=[
        course_agent,
        refund_agent,
        technical_support_agent
    ]
)
