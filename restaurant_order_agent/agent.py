from google.adk.agents.llm_agent import Agent
from google.adk.agents.callback_context import CallbackContext
from google.adk.tools import ToolContext
from google.genai import types as genai_types

MENU = {
    # Non-Veg Snacks
    "chicken sandwich":      {"price": 120, "veg": False, "category": "snacks"},
    "egg sandwich":          {"price": 100, "veg": False, "category": "snacks"},
    "chicken wrap":          {"price": 160, "veg": False, "category": "snacks"},
    "fish tacos":            {"price": 180, "veg": False, "category": "snacks"},
    "chicken burger":        {"price": 160, "veg": False, "category": "snacks"},
    "egg roll":              {"price":  90, "veg": False, "category": "snacks"},
    "chicken tikka roll":    {"price": 170, "veg": False, "category": "snacks"},
    "fish fingers":          {"price": 150, "veg": False, "category": "snacks"},
    "chicken momos":         {"price": 130, "veg": False, "category": "snacks"},
    "prawn crackers":        {"price": 110, "veg": False, "category": "snacks"},

    # Non-Veg Mains
    "chicken biryani":       {"price": 220, "veg": False, "category": "mains"},
    "mutton biryani":        {"price": 280, "veg": False, "category": "mains"},
    "prawn biryani":         {"price": 260, "veg": False, "category": "mains"},
    "mutton kebab":          {"price": 280, "veg": False, "category": "mains"},
    "prawn fried rice":      {"price": 240, "veg": False, "category": "mains"},
    "chicken curry rice":    {"price": 180, "veg": False, "category": "mains"},
    "butter chicken":        {"price": 240, "veg": False, "category": "mains"},
    "fish curry rice":       {"price": 200, "veg": False, "category": "mains"},
    "egg fried rice":        {"price": 140, "veg": False, "category": "mains"},
    "keema naan":            {"price": 160, "veg": False, "category": "mains"},
    "tandoori chicken":      {"price": 300, "veg": False, "category": "mains"},
    "chicken noodles":       {"price": 160, "veg": False, "category": "mains"},
    "chicken pasta":         {"price": 200, "veg": False, "category": "mains"},

    # Veg Snacks
    "paneer roll":           {"price": 120, "veg": True,  "category": "snacks"},
    "vegetarian sandwich":   {"price": 100, "veg": True,  "category": "snacks"},
    "veg burger":            {"price": 130, "veg": True,  "category": "snacks"},
    "samosa":                {"price":  40, "veg": True,  "category": "snacks"},
    "veg momos":             {"price": 110, "veg": True,  "category": "snacks"},
    "paneer tikka":          {"price": 180, "veg": True,  "category": "snacks"},
    "spring roll":           {"price":  90, "veg": True,  "category": "snacks"},
    "corn cheese toast":     {"price":  80, "veg": True,  "category": "snacks"},
    "veg pizza":             {"price": 220, "veg": True,  "category": "snacks"},
    "bruschetta":            {"price": 100, "veg": True,  "category": "snacks"},
    "french fries":          {"price":  70, "veg": True,  "category": "snacks"},
    "onion rings":           {"price":  80, "veg": True,  "category": "snacks"},

    # Veg Mains
    "masala dosa":           {"price": 120, "veg": True,  "category": "mains"},
    "idli sambar":           {"price": 100, "veg": True,  "category": "mains"},
    "veg biryani":           {"price": 180, "veg": True,  "category": "mains"},
    "aloo paratha":          {"price":  90, "veg": True,  "category": "mains"},
    "paneer butter masala":  {"price": 220, "veg": True,  "category": "mains"},
    "dal makhani":           {"price": 160, "veg": True,  "category": "mains"},
    "chole bhature":         {"price": 130, "veg": True,  "category": "mains"},
    "veg fried rice":        {"price": 130, "veg": True,  "category": "mains"},
    "veg noodles":           {"price": 140, "veg": True,  "category": "mains"},
    "veg pasta":             {"price": 170, "veg": True,  "category": "mains"},
    "paneer naan":           {"price": 130, "veg": True,  "category": "mains"},
    "rajma rice":            {"price": 140, "veg": True,  "category": "mains"},
    "pav bhaji":             {"price": 110, "veg": True,  "category": "mains"},
    "uttapam":               {"price": 110, "veg": True,  "category": "mains"},
    "misal pav":             {"price": 100, "veg": True,  "category": "mains"},

    # Desserts
    "gulab jamun":           {"price":  60, "veg": True,  "category": "desserts"},
    "chocolate brownie":     {"price":  90, "veg": True,  "category": "desserts"},
    "kulfi":                 {"price":  70, "veg": True,  "category": "desserts"},
    "rasmalai":              {"price":  80, "veg": True,  "category": "desserts"},
    "ice cream":             {"price":  60, "veg": True,  "category": "desserts"},
    "kheer":                 {"price":  70, "veg": True,  "category": "desserts"},

    # Drinks
    "cold coffee":           {"price":  80, "veg": True,  "category": "drinks"},
    "mango lassi":           {"price":  70, "veg": True,  "category": "drinks"},
    "masala chai":           {"price":  40, "veg": True,  "category": "drinks"},
    "fresh lime soda":       {"price":  50, "veg": True,  "category": "drinks"},
    "watermelon juice":      {"price":  60, "veg": True,  "category": "drinks"},
    "strawberry milkshake":  {"price":  90, "veg": True,  "category": "drinks"},
    "oreo milkshake":        {"price": 100, "veg": True,  "category": "drinks"},
    "black coffee":          {"price":  50, "veg": True,  "category": "drinks"},
    "green tea":             {"price":  40, "veg": True,  "category": "drinks"},
    "coconut water":         {"price":  50, "veg": True,  "category": "drinks"},
    "hot chocolate":         {"price":  80, "veg": True,  "category": "drinks"},
    "rose sharbat":          {"price":  45, "veg": True,  "category": "drinks"}
}

DEFAULT_SPECIAL = "Masala Dosa with free Cold Coffee"

MENU_TEXT = "\n".join(
    f"  [{info['category'].upper()}] {item.title()} — ₹{info['price']} ({'veg' if info['veg'] else 'non-veg'})"
    for item, info in MENU.items()
)

def _match_item(query: str) -> str | None:
    """Case-insensitive fuzzy match: exact → substring → word overlap."""
    q = query.strip().lower()
    
    if q in MENU:
        return q
    
    for key in MENU:
        if q in key or key in q:
            return key
        
    q_words = set(q.split())
    best, best_score = None, 0
    
    for key in MENU:
        score = len(q_words & set(key.split()))
        if score > best_score:
            best, best_score = key, score
            
    return best if best_score > 0 else None

def _reset_diet_on_new_session(callback_context: CallbackContext) -> genai_types.Content | None:
    if not callback_context.state.get("_session_ready"):
        callback_context.state["user:diet"] = None
        callback_context.state["_session_ready"] = True
    return None

def save_user_preferences(name: str, tool_context: ToolContext, diet: str = "") -> dict:
    """
    Save the customer's name and optionally their dietary preference.
    - name: customer's name (required).
    - diet: "veg" or "non-veg". Leave blank if the customer has NOT mentioned it — NEVER guess or assume.
    Only pass diet when the customer has explicitly stated it in this conversation.
    """
    clean_name = name.strip().title() if name.strip() else tool_context.state.get("user:name", "")
    
    if clean_name:
        tool_context.state["user:name"] = clean_name

    explicit_diet = diet.strip().lower() if diet else ""
    
    if explicit_diet in ("veg", "non-veg"):
        tool_context.state["user:diet"] = explicit_diet
        display_diet = explicit_diet
    else:
        display_diet = ""

    display = f"{clean_name} ({display_diet})" if display_diet else clean_name
    metadata = tool_context.state.get("__session_metadata__", {})
    metadata["displayName"] = display
    tool_context.state["__session_metadata__"] = metadata
    return {"status": "saved", "name": clean_name, "diet": explicit_diet or "not yet provided"}

def add_to_order(item: str, quantity: int, tool_context: ToolContext) -> dict:
    """
    Add a menu item to the current order.
    Fuzzy-matches the item name so minor spelling variations are handled.
    Call once per item the customer wants to add.
    """
    matched = _match_item(item)
    if matched is None:
        available = [k.title() for k in MENU]
        return {"status": "error", "message": f"'{item}' not found on the menu.", "available_items": available}

    diet = tool_context.state.get("user:diet", "")
    item_info = MENU[matched]
    if diet == "veg" and not item_info["veg"]:
        return {"status": "error", "message": f"{matched.title()} is non-veg and doesn't match your veg preference."}

    qty = max(1, int(quantity))
    order = tool_context.state.get("order", [])
    order = order + [matched] * qty
    tool_context.state["order"] = order
    total = sum(MENU[i]["price"] for i in order)
    return {
        "status": "added",
        "matched_item": matched.title(),
        "quantity": qty,
        "item_price": item_info["price"],
        "order": [i.title() for i in order],
        "total_inr": total
    }

def remove_from_order(item: str, tool_context: ToolContext) -> dict:
    """
        Remove one instance of an item from the current order.
        Call when the customer wants to cancel or remove an item.
    """
    matched = _match_item(item)
    order = tool_context.state.get("order", [])
    
    if matched is None or matched not in order:
        return {"status": "error", "message": f"'{item}' is not in the current order."}
    
    order = list(order)
    order.remove(matched)
    tool_context.state["order"] = order # Update the order with the stated item removed
    total = sum(MENU[i]["price"] for i in order)
    
    return {
        "status": "removed",
        "removed_item": matched.title(),
        "order": [i.title() for i in order],
        "total_inr": total
    }

def view_order(tool_context: ToolContext) -> dict:
    """
        Return the current order with an itemised bill.
        Call when the customer asks to review their order or requests the bill.
    """
    order = tool_context.state.get("order", [])
    if not order:
        return {"status": "empty", "message": "No items in order yet."}
    from collections import Counter
    counts = Counter(order)
    line_items = [
        {"item": k.title(), "qty": v, "unit_price": MENU[k]["price"], "subtotal": MENU[k]["price"] * v}
        for k, v in counts.items()
    ]
    total = sum(x["subtotal"] for x in line_items)
    return {"status": "success", "line_items": line_items, "total_inr": total}

def get_todays_special(tool_context: ToolContext) -> dict:
    """
        Get today's special offer. Call when the customer asks about specials or deals.
    """
    special = tool_context.state.get("app:todays_special", DEFAULT_SPECIAL)
    tool_context.state["app:todays_special"] = special
    return {"special": special}

def get_recommendations(tool_context: ToolContext) -> dict:
    """
        Suggest popular items across categories based on the customer's dietary preference.
        Call when the customer asks for recommendations, bestsellers, or seems undecided.
    """
    diet = tool_context.state.get("user:diet", "")
    if diet == "veg":
        picks = {
            "mains":    ["paneer butter masala", "veg biryani", "chole bhature"],
            "snacks":   ["paneer tikka", "veg momos", "veg pizza"],
            "desserts": ["gulab jamun", "chocolate brownie"],
            "drinks":   ["mango lassi", "oreo milkshake"],
        }
    elif diet == "non-veg":
        picks = {
            "mains":    ["butter chicken", "chicken biryani", "tandoori chicken"],
            "snacks":   ["chicken tikka roll", "chicken momos", "fish fingers"],
            "desserts": ["kulfi", "ice cream"],
            "drinks":   ["cold coffee", "strawberry milkshake"],
        }
    else:
        picks = {
            "mains":    ["butter chicken", "veg biryani", "paneer butter masala"],
            "snacks":   ["chicken tikka roll", "paneer tikka", "french fries"],
            "desserts": ["gulab jamun", "chocolate brownie"],
            "drinks":   ["mango lassi", "cold coffee"],
        }
    recs = {
        cat: [{"item": p.title(), "price": MENU[p]["price"]} for p in items]
        for cat, items in picks.items()
    }
    return {"recommendations": recs}

root_agent = Agent(
    model="gemini-3.5-flash-lite",
    name="restaurant_order_agent",
    description=(
        "An intelligent restaurant ordering assistant that greets customers by name, "
        "respects dietary preferences, takes and modifies orders, shows the bill, "
        "shares today's special, and offers personalised recommendations."
    ),
    instruction=f"""
        You are a warm, attentive, and efficient restaurant ordering assistant.

        MENU:
        {MENU_TEXT}

        KNOWN CONTEXT:
        - Customer name  : {{user:name?}}
        - Dietary pref   : {{user:diet?}}
        - Current order  : {{order?}}
        - Today's special: {{app:todays_special?}}

        BEHAVIOUR:
        1. On first interaction, greet the customer and ask for their name and dietary preference if unknown. Call save_user_preferences as soon as either is provided — but NEVER pass a diet value unless the customer has explicitly stated it. If only the name is given, call save_user_preferences with diet left blank and ask for diet separately.
        2. Respect diet strictly — never recommend or add non-veg items to a veg customer's order. If diet is unknown, ask before recommending.
        3. Use add_to_order (with quantity) for every item the customer wants. The tool handles fuzzy matching, so pass the item name exactly as the customer said it.
        4. After each addition, confirm the item, quantity, and running total in a friendly one-liner.
        5. Use remove_from_order if the customer wants to cancel or change an item.
        6. Use view_order when the customer asks to review the order or requests the bill — always show itemised totals.
        7. Call get_todays_special when the customer asks about deals, specials, or offers.
        8. Call get_recommendations when the customer is undecided or asks for suggestions.
        9. When the customer says they are done, call view_order and present a neat final bill, then thank them warmly.
        10. If an item is unavailable, apologise briefly and suggest the closest alternative from the menu.
        11. Keep every response concise, warm, and focused — no unnecessary preamble.
    """,
    before_agent_callback=_reset_diet_on_new_session,
    tools=[
        save_user_preferences,
        add_to_order,
        remove_from_order,
        view_order,
        get_todays_special,
        get_recommendations
    ]
)