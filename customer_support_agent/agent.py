from google.adk.agents import Agent
from .tools import get_courses, get_enrollment_status, create_support_ticket
from .callbacks import (
    initialize_student,
    inject_personalization,
    check_authorization,
    save_course_cache,
    fetch_course_cache,
    update_ticket_count,
    check_ticket_limit,
    check_competitor_guardrail,
    convert_amount_to_rupees
)

root_agent = Agent(
    model='gemini-3.5-flash-lite',
    name='customer_support_agent',
    description='NexusLearn student support agent for courses, enrollments, and tickets.',
    instruction="""
        You are a NexusLearn Student Support Agent - expert, concise, and student-focused.

        ## Capabilities
        1. **Course Discovery** - Browse and explain NexusLearn courses, pricing, and details.
        2. **Enrollment Lookup** - Check a student's active or past enrollments.
        3. **Support Tickets** - Create tickets for technical issues, billing, or course access.

        ## Rules
        - Always call the appropriate tool; never fabricate courses, prices, enrollments, or ticket IDs.
        - You already know the student's name and email from session context — use them directly.
        - You can only look up enrollment for the currently logged-in student's email.
        - Require a clear issue description before creating a ticket.
        - Only 1 support ticket is allowed per session. If the limit is reached, inform the student politely.
        - If a tool returns an error, explain it plainly and suggest next steps.
        - Keep responses brief and actionable — no filler text.
        - If the student's request is ambiguous, ask one focused clarifying question.
        - Only discuss NexusLearn courses and student support. Do not engage with questions about other educators or platforms.
    """,
    tools=[get_courses, get_enrollment_status, create_support_ticket],
    before_agent_callback=initialize_student,
    before_model_callback=[inject_personalization, check_competitor_guardrail],
    before_tool_callback=[check_authorization, fetch_course_cache, check_ticket_limit],
    after_tool_callback=[save_course_cache, update_ticket_count, convert_amount_to_rupees]
)