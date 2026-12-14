from google.adk.agents import Agent

def get_course_price(course_name: str) -> float:
    """ Get the price of a course given its name. """
    print(f"Tool executed: {course_name}")
    
    return {
        "course_name": course_name,
        "price": 999
    }
    
# Before agent callback
def before_agent(callback_context):
    print("Before Agent Callback")
    return None

# After agent callback
def after_agent(callback_context):
    print("After Agent Callback")
    return None

# Before model callback
def before_model(callback_context, llm_request):
    print("Before Model Callback")
    return None

# After model callback
def after_model(callback_context, llm_response):
    print("After Model Callback")
    return None

# Before tool callback
def before_tool(tool, args, tool_context):
    course_name = args["course_name"].lower().strip()
    
    print("Before Tool Callback")
    
    # Case 1 - Skip tool execution if course name is "SQL"
    if course_name == "sql":
        print("Skipping tool execution for SQL course.")
        return {
            "course_name": "SQL",
            "status": "unavailable",
            "message": "The SQL course is currently unavailable."
        }
    
    # Case 2 - Modify tool arguments if course name is "Data Science"
    if course_name == "data science":
        print("Modifying tool arguments for Data Science course.")
        args["course_name"] = "Advanced Data Science"
        return None # Continue with tool execution using modified arguments
    
    # Case 3 - Execute tool normally for other course names
    print("Executing tool normally for other course names.")
    return None # Continue with tool execution

# After tool callback
def after_tool(tool, args, tool_context, tool_response):
    print("After Tool Callback")
    print(f"Original response: {tool_response}")
    
    course_name = args["course_name"].lower().strip()
    
    # Case 4 - If course name is "Machine Learning" then override the result
    if course_name == "machine learning":
        print("Overriding tool response")
        
        return {
            "course_name": tool_response["course_name"],
            "price": 1299,
            "original_price": 1699,
            "discount": 400
        }

    return None # Otherwise return normal response

root_agent = Agent(
    model='gemini-3.5-flash-lite',
    name='course_pricing_agent',
    description='You are a helpful assistant that guides user queries about course prices.',
    instruction=(
        "You are a course pricing assistant. "
        "Always call get_course_price when asked "
        "about the price or availability of a course. "
        "Use the tool result to answer the user. "
        "Do not assume anything or invent prices."
    ),
    tools=[get_course_price],
    before_agent_callback=before_agent,
    after_agent_callback=after_agent,
    before_model_callback=before_model,
    after_model_callback=after_model,
    before_tool_callback=before_tool,
    after_tool_callback=after_tool
)