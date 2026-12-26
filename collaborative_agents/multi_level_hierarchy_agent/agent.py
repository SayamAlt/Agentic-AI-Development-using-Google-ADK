from google.adk.agents import Agent

# Level 3 - Specialist agents
course_agent = Agent(
    name="course_agent",
    model="gemini-3.5-flash-lite",
    description="Provides course information and recommendations.",
    instruction="Helps students select suitable courses."
)

career_agent = Agent(
    name="career_agent",
    model="gemini-3.5-flash-lite",
    description="Provides career guidance.",
    instruction="Helps students plan out their careers."
)

refund_agent = Agent(
    name="refund_agent",
    model="gemini-3.5-flash-lite",
    description="Handles refund requests.",
    instruction="Assists students with refund-related queries."
)

payment_agent = Agent(
    name="payment_agent",
    model="gemini-3.5-flash-lite",
    description="Handles payment and billing operations.",
    instruction="Assists students with payment and billing-related queries."
)

# Level 2 - Sub-coordinators
academic_coordinator = Agent(
    name="academic_coordinator",
    model="gemini-3.5-flash-lite",
    description="Handles academic and career-related queries.",
    instruction="Delegates academic queries to suitable specialists.",
    sub_agents=[course_agent, career_agent]
)

operations_coordinator = Agent(
    name="operations_coordinator",
    model="gemini-3.5-flash-lite",
    description="Handles payments and refunds-related queries.",
    instruction="Delegates operational queries to suitable specialists.",
    sub_agents=[payment_agent, refund_agent]
)

# Level 1 - Root agent
root_agent = Agent(
    name="nexuslearn_coordinator",
    model="gemini-3.5-flash-lite",
    description="Main coordinator for NexusLearn student support.",
    instruction="Understands student queries and delegates appropriately.",
    sub_agents=[
        academic_coordinator,
        operations_coordinator
    ]
)
