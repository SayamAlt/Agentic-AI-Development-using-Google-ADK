from google.adk.models import LlmResponse
from google.genai import types

def initialize_student(callback_context):
    print("Before Agent: Initializing State")
    state = callback_context.state

    if not state.get("initialized"):
        state["student_name"] = "Mohit"
        state["student_email"] = "mohit@example.com"
        state["ticket_count"] = 0
        state["last_ticket_id"] = None
        state["initialized"] = True
        print("Student State Initialized")

    return None

def inject_personalization(callback_context, llm_request):
    print("Injecting Personalization")
    state = callback_context.state

    name = state.get("student_name", "Student")
    email = state.get("student_email", "Unknown")

    llm_request.append_instructions([
        f"Current student's name: {name}",
        f"Current student's email: {email}"
    ])

    return None

def check_authorization(tool, args, tool_context):
    if tool.name == "get_enrollment_status":
        requested_email = args.get("email", "").lower().strip()
        logged_in_email = str(tool_context.state.get("student_email", "")).lower().strip()

        if requested_email != logged_in_email:
            print("Authorization Failed")
            return {
                "status": "error",
                "message": "You can only access your own enrollment details."
            }

        print("Authorization Successful")

    return None

def fetch_course_cache(tool, _args, tool_context):
    if tool.name == "get_courses":
        cached_courses = tool_context.state.get("cached_courses")

        if cached_courses is not None:
            print("Cache Hit - Skipping Tool")
            return cached_courses

        print("Cache Miss")

    return None

def save_course_cache(tool, _args, tool_context, tool_response):
    if tool.name == "get_courses":
        tool_context.state["cached_courses"] = tool_response
        print("Course data cached to state")

    return None

# Update ticket count - After tool callback
def update_ticket_count(tool, _args, tool_context, tool_response):
    if tool.name == "create_support_ticket":
        if tool_response.get("status") == "success":
            current_ticket_count = tool_context.state.get("ticket_count", 0)
            tool_context.state["ticket_count"] = current_ticket_count + 1
            print("Ticket count updated")
            
    return None

# Rate limiting - Before tool callback
def check_ticket_limit(tool, _args, tool_context):
    if tool.name == "create_support_ticket":
        ticket_count = tool_context.state.get("ticket_count", 0)
        
        if ticket_count >= 1:
            print("Ticket limit reached")
            return {
                "status": "error",
                "message": "Only 1 ticket creation is allowed per session."
            }
            
        print("Ticket creation allowed")
        
    return None

def check_competitor_guardrail(_callback_context, llm_request):
    print("Checking Competitor Guardrail")
    
    # Get the latest message
    user_message = llm_request.contents[-1].parts[0].text or ""
    
    # List of competitors
    competitors = ["andrew ng", "luis serrano", "josh starmer", "cole medin"]
    
    # Check for competitor names
    if any(name in user_message.lower() for name in competitors):
        print("Guardrail Triggered")
        
        return LlmResponse(
            content=types.Content(
                role="model",
                parts=[
                    types.Part(
                        text="I can only help with NexusLearn courses and student support."
                    )
                ]
            )
        )
        
    print("Guardrail Passed")
    return None

def convert_amount_to_rupees(tool, _args, tool_context, tool_response):
    if tool.name == "get_courses":
        for course in tool_response.get("courses", []):
            course["price"] = f"₹{course['price']:,}"
            
        return tool_response
    return None