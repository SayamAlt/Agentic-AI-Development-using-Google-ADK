from google.adk.tools import ToolContext

COURSES = [
    {"name": "Python Fundamentals", "price": 4999},
    {"name": "Machine Learning Mastery", "price": 7999},
    {"name": "AI Engineering Bootcamp", "price": 9999},
]

STUDENTS = {
    "mohit@example.com": {
        "name": "Mohit",
        "enrolled_courses": ["Python Fundamentals", "Machine Learning Mastery"]
    },
    "riya@example.com": {
        "name": "Riya",
        "enrolled_courses": ["AI Engineering Bootcamp"]
    }
}

def get_courses() -> dict:
    """ Return all available NexusLearn courses with pricing. """
    return {"courses": COURSES}

def get_enrollment_status(email: str) -> dict:
    """ Return enrollment details for a student by email. """
    student = STUDENTS.get(email.lower().strip())
    
    if not student:
        return {"status": "not_found", "message": "No student found with that email."}
    
    return {"status": "success", "student": student}

def create_support_ticket(issue: str, tool_context: ToolContext) -> dict:
    """ Create a support ticket and return a unique ticket ID. """
    count = tool_context.state.get("ticket_count", 0)
    tool_context.state["ticket_count"] = count + 1
    ticket_id = f"NX-{count + 1:03d}"
    return {"status": "success", "ticket_id": ticket_id, "issue": issue}