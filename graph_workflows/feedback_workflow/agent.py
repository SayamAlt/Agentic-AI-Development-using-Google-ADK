from google.adk import Agent, Workflow
from google.adk.workflow import START, JoinNode

# Node 1A: Sentiment Analysis
sentiment_analysis_agent = Agent(
    name="sentiment_analysis_agent",
    model="gemini-3.5-flash-lite",
    instruction="""
        Analyze the sentiment of a customer's feedback.

        Classify it as positive, negative, neutral, or mixed.
        Provide a brief justification.
    """
)

# Node 1B: Issues Extraction
issues_extraction_agent = Agent(
    name="issues_extraction_agent",
    model="gemini-3.5-flash-lite",
    instruction="""
        Identify the problems and complaints outlined in the customer's feedback.

        Neither assume anything nor invent any additional problems.
    """
)

# Node 1C: Suggestion Extraction
suggestions_extraction_agent = Agent(
    name="suggestions_extraction_agent",
    model="gemini-3.5-flash-lite",
    instruction="""
        Extract actionable insights and suggestions for improving the product based on the customer's feedback.
    """
)

# Node 2: Combine results of all 3 parallel agents
join_node = JoinNode(name="join_node")

# Node 3: Generate consolidated report
report_agent = Agent(
    name="report_agent",
    model="gemini-3.5-flash-lite",
    instruction="""
        You are a product quality analyst.

        You will receive sentiment analysis, extracted issues, and actionable improvement suggestions.

        Combine all of them into a well-structured, organized, systematic, and coherent feedback report.
    """
)

# Define the parallel workflow
root_agent = Workflow(
    name="feedback_workflow",
    edges=[
        # fan-out
        ("START", sentiment_analysis_agent, join_node),
        ("START", issues_extraction_agent, join_node),
        ("START", suggestions_extraction_agent, join_node),

        # fan-in
        (join_node, report_agent)
    ]
)
