from google.adk import Agent, Workflow, Event
from pydantic import BaseModel, Field
from typing import Literal

# Define the structured output schema
class Ticket(BaseModel):
    category: Literal["technical", "billing", "general"] = Field(
        description="The category that best matches the customer's issue: 'technical' for app/account problems, 'billing' for payment/invoice issues, 'general' for everything else."
    )
    query: str = Field(
        description="The original customer query, preserved exactly as submitted."
    )

# Node 1: Classify the incoming ticket
ticket_classifier_agent = Agent(
    name="ticket_classifier",
    model="gemini-3.5-flash-lite",
    instruction="""
        Classify a customer's query into one of the following categories:

        technical: Login issues, app crashes, bugs, account access, password resets, feature not working
        billing: Payments, refunds, invoices, purchase issues, subscription charges, pricing questions
        general: Product information, how-to questions, feedback, feature requests, everything else

        Preserve the original customer query.
    """,
    output_schema=Ticket

)

# Node 2: Route the ticket
def route_ticket(node_input: Ticket):
    return Event(
        route=node_input.category,
        output=node_input
    )

# Node 3A: Technical support
technical_support_agent = Agent(
    name="technical_support_agent",
    model="gemini-3.5-flash-lite",
    input_schema=Ticket,
    instruction="""
        You are a technical support specialist. A customer has submitted a support ticket.
        Read their query carefully and provide a clear, step-by-step solution.
        If the issue involves login or account access, guide them through password reset or account recovery steps.
        If it involves a bug or app crash, acknowledge the issue, ask for relevant details if needed, and provide a workaround or escalation path.
        Always be professional, concise, and empathetic.
    """
)

# Node 3B: Billing support
billing_support_agent = Agent(
    name="billing_support_agent",
    model="gemini-3.5-flash-lite",
    input_schema=Ticket,
    instruction="""
        You are a billing support specialist. A customer has submitted a billing-related ticket.
        Read their query and help them with payment issues, refund requests, invoice questions, or subscription charges.
        For refund requests, acknowledge the request and explain the refund policy and expected timeline.
        For payment failures, suggest checking card details, bank limits, or trying an alternative payment method.
        Always confirm any actions clearly and reassure the customer their financial information is handled securely.
    """
)

# Node 3C: General support
general_support_agent = Agent(
    name="general_support_agent",
    model="gemini-3.5-flash-lite",
    input_schema=Ticket,
    instruction="""
        You are a general customer support specialist. A customer has submitted a general inquiry.
        Read their query and assist with product information, how-to guidance, feature explanations, or feedback acknowledgment.
        For feature requests, thank the customer and let them know the feedback will be passed to the product team.
        Answer questions clearly and helpfully. If the question falls outside your scope, politely guide them to the right resource.
    """
)

# Build the workflow
root_agent = Workflow(
    name="ticket_workflow",
    edges=[
        ("START", ticket_classifier_agent, route_ticket),
        (route_ticket, {
            "technical": technical_support_agent,
            "billing": billing_support_agent,
            "general": general_support_agent
        })
    ]
)
