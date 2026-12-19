from google.adk import Agent, Workflow, Event
from pydantic import BaseModel, Field

MAX_REVISIONS = 5

# Define the writeup review schema
class Review(BaseModel):
    article: str
    score: int = Field(ge=0, le=10)
    feedback: str

# Node 1: Generate or revise an article
writer_agent = Agent(
    name="writer_agent",
    model="gemini-3.5-flash-lite",
    instruction="""
        You are a professional article writer.

        If you receive a topic, write a short article on it.

        If you receive an existing article along with feedback for optimization,
        revise it by incorporating the entire feedback in a proactive and pragmatic manner.

        Return only the article once done.
    """
)

# Node 2: Article reviewer
reviewer_agent = Agent(
    name="reviewer_agent",
    model="gemini-3.5-flash-lite",
    instruction="""
        You are a strict and impartial article reviewer.

        Evaluate the provided article on exactly 6 criteria, each worth 0–10 points:

        1. Clarity       — Is the writing clear and unambiguous?
        2. Conciseness   — Is every sentence necessary? No padding or repetition?
        3. Accuracy      — Are all facts and claims correct and well-supported?
        4. Readability   — Is the flow natural and easy to follow?
        5. Depth         — Does the article explore the topic sufficiently?
        6. Coherence     — Do the ideas connect logically from start to finish?

        Score each criterion individually (0–10), then compute the overall score as the integer average of the 6 criteria scores.
        Do not round up. Do not inflate scores.
        A score of 8 or above on any criterion means it is genuinely excellent with no meaningful room for improvement.
        A score below 5 means the criterion has a serious deficiency that must be addressed.

        Provide specific, actionable feedback for every criterion that scores below 8.
        Include the original article unchanged in your output.
    """,
    output_schema=Review
)

# Node 3: Decide whether to revise or finish
def route_review(node_input: Review, revision_count: int = 0):
    if (node_input.score >= 8 or revision_count >= MAX_REVISIONS):
        return Event(route="finish", output=node_input)

    return Event(
        route="revise",
        output=node_input,
        state={
            "revision_count": revision_count + 1
        }
    )

# Node 4: Display the final revised article
def display_article(node_input: Review, revision_count: int = 0):
    status = ("Article approved" if node_input.score >= 8 else "Maximum revisions reached")

    return Event(
        message=f"{node_input.article}\n\n"
        f"Status: {status}\n"
        f"Quality Score: {node_input.score}/10\n"
        f"Total Revisions: {revision_count}",
        state={"revision_count": 0}
    )

# Define the iterative workflow
root_agent = Workflow(
    name="article_refinement_workflow",
    edges=[
        ("START", writer_agent, reviewer_agent, route_review),
        (route_review, {
            "revise": writer_agent,
            "finish": display_article
        })
    ]
)
