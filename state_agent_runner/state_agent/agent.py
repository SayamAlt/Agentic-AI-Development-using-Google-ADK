from google.adk.agents.llm_agent import Agent
from google.adk.tools import ToolContext

PRODUCT_FEES = {
    "apple smartwatch": 57999,
    "cupboard": 43999,
    "necklace": 10999,
    "television": 34999,
}

def _lookup_fee(query: str) -> tuple[str | None, int | None]:
    q = query.strip().lower()
    
    for key, fee in PRODUCT_FEES.items():
        if q == key or q in key or key in q:
            return key, fee
        
    return None, None

def save_user_choice(product: str, tool_context: ToolContext) -> dict:
    """
        Save whatever product a user wants to purchase.
        Call this whenever a user chooses any product or changes their choice.
    """
    tool_context.state["selected_product"] = product.strip().lower()
    return {"status": "saved", "product": product}

def get_product_price(tool_context: ToolContext) -> dict:
    """ Get the total price of a product a user has selected. """
    selected_product = tool_context.state.get("selected_product")

    if selected_product is None:
        return {"status": "error", "message": "No product selected yet."}

    matched_key, fee = _lookup_fee(selected_product)

    if fee is None:
        return {"status": "error", "message": f"No price listed for {selected_product}"}

    return {"status": "success", "product": matched_key, "fee_inr": fee}

root_agent = Agent(
    model='gemini-3.5-flash-lite',
    name='root_agent',
    description='A helpful assistant for user questions.',
    instruction="""
        You are a helpful assistant who answers user queries to ensure seamless experience for them.
        The user under consideration is {name?}. Greet them with their name and personalize your responses accordingly.
        When a user asks about the quoted price of any product, kindly call get_product_price.
        
        Explanation level: {mode?}
        If user specifies an explanation mode, explain things at that level.
        
        Answer user questions to the best of your knowledge
    """,
    tools=[save_user_choice, get_product_price],
    output_key='final_reply'
)