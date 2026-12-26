# Agentic AI Development using Google ADK

A hands-on learning project built while learning [Google ADK](https://google.github.io/adk-docs/). Each folder is a separate AI agent demonstrating a specific concept or use case — from basic tool use to session management, structured output, MCP integration, and stateful multi-session ordering systems.

## Agents

### ai_chatbot
Simple AI chatbot. Answers user questions conversationally. Good starting point for understanding how ADK agents work.

### google_agent
Uses Google Search to find real-time information. Built on Gemini 2.5 Flash Lite. Useful when questions need up-to-date facts.

### tavily_search_agent
Like the Google agent but uses Tavily as the search tool. Shows how to plug in a third-party LangChain tool into an ADK agent.

### code_execution_agent
Writes and runs code to answer questions. Great for math problems, data tasks, or anything needing actual computation.

### world_clock_agent
Tells the current date and time in any timezone. Uses a custom Python function as a tool.

### combined_tool_agent
Most complete single-agent example. Combines code execution, timezone lookup, Tavily web search, and a Google Search sub-agent. Shows multi-tool agents with both function tools and sub-agents.

### nexuslearn_refund_agent
Refund assistant for a demo learning platform (NexusLearn). Checks eligibility based on a 7-day window and 20% completion limit. Uses a local SQLite database with students, courses, and enrollments. Shows tool-heavy agents with real database interactions and user confirmation flows.

### coding_agent
AI coding assistant powered via MCP (Model Context Protocol). Integrates a filesystem shell server so the agent can read, write, and execute code in a sandboxed workspace directory. Uses LiteLLM for model routing.

### mcp_agent
Demonstrates MCP toolset integration with a GitHub MCP server. The agent can browse repositories, read files, and perform GitHub operations via STDIO MCP connection. Requires a `GITHUB_TOKEN` in `.env`.

### structured_output_agent
Shows how to get structured, schema-validated output from an ADK agent using Pydantic models. Captures customer enquiry fields (name, email, interests, budget) and accumulates them across turns via an `after_agent_callback`.

### ticket_classifier_agent
Classifies customer support tickets into categories (refund, technical, product_query, payment, other), assigns urgency (low/medium/high), and flags tickets that need human intervention. Uses Pydantic structured output.

### session_agent_runner
Demonstrates ADK session management via `Runner` and `InMemorySessionService` in a standalone Python script (outside `adk web`). Shows how to create sessions, send messages, and observe that memory is scoped to a session.

### state_agent_runner
Demonstrates ADK state management. Stores user-scoped state (name, explanation mode) and product selections across turns. Uses fuzzy matching to look up product prices. Shows `state_delta` injection and scoped state keys.

### chatbot_agent_runner
Full Streamlit chatbot UI backed by a persistent `DatabaseSessionService` (SQLite). Features:
- Session list in sidebar with create/delete per session
- Dark gradient UI (purple theme, Inter font)
- Persistent chat history across page refreshes via SQLite
- `chat_service.py` exposing `create_session`, `send_message`, `get_messages`, `list_sessions`, `delete_session`, `add_event`

### restaurant_order_agent
World-class restaurant ordering assistant. Full stateful agent with:
- **72-item menu** across 6 categories: non-veg snacks, non-veg mains, veg snacks, veg mains, desserts, drinks
- **6 tools**: `save_user_preferences`, `add_to_order`, `remove_from_order`, `view_order`, `get_todays_special`, `get_recommendations`
- **Fuzzy item matching** (3-tier: exact → substring → word overlap)
- **Diet enforcement**: blocks non-veg items for veg customers
- **User-scoped state**: name and diet preference persist across sessions per user via `user:` state prefix
- **Itemised billing** with Counter-based quantity grouping
- **Category-grouped recommendations** tailored to dietary preference
- Model: `gemini-2.0-flash-lite`

### callback_agent
Demonstrates ADK lifecycle callbacks. Shows all four hook points — `before_agent`, `after_agent`, `before_model`, `after_model`, `before_tool`, `after_tool` — with practical examples including tool skipping (SQL course bypass), result overriding, and guardrail injection via callbacks.

### customer_support_agent
NexusLearn student support agent built on top of callbacks. Features:
- **3 tools**: `get_courses`, `get_enrollment_status`, `create_support_ticket`
- **8 callbacks**: session initialisation, personalisation injection, competitor guardrail, course cache (fetch/save), authorization check, ticket limit enforcement (1 per session), INR currency conversion
- Demonstrates real-world callback orchestration — caching, rate-limiting, and content filtering via hooks
- Model: `gemini-3.5-flash-lite`

### streaming_agent
Demonstrates ADK streaming with async generator tools. The `get_weather` tool yields partial `Event(message=..., partial=True)` progress updates before returning the final dict result. Includes a Streamlit chat UI (`app.py`) and a standalone streaming runner (`run_stream.py`). Shows `after_model_callback` skipping partial events.

### memory_agent_runner
Explores ADK memory persistence across four storage backends:
- **In-memory RAM** (`run_agent_inmemory_ram.py`) — baseline, ephemeral
- **SQLite** (`run_agent_sqlite_memory.py`) — local persistent memory bank
- **PostgreSQL** (`run_agent_postgres_memory.py`) — production-grade memory service
- **Memory bank** (`run_agent_memory_bank.py`) — ADK `MemoryBankService` with `load_memory` tool
- Utility scripts to create, view, and delete memories from the memory bank

### collaborative_agents
Two sub-examples showing ADK multi-agent hierarchy patterns:

**flat_hierarchy_agent** — single orchestrator delegates directly to specialist sub-agents. Shows basic agent-as-tool composition.

**multi_level_hierarchy_agent** — 3-level hierarchy: root orchestrator → support manager → specialist agents (`course_agent`, `career_agent`, `refund_agent`, `payment_agent`). Each level has a narrower scope. Includes `explore_agent_hierarchy.py` to inspect the tree programmatically.

### graph_workflows
ADK `Workflow`-based graph agents demonstrating sequential, conditional, iterative, and parallel execution patterns. Each sub-folder is a standalone workflow:

**maths_workflow** — simple 3-node sequential pipeline: `double → add_fifty → square`. Baseline example of linear node chaining.

**city_reporting_workflow** — fan-out workflow: parallel `time_agent` and `fact_agent` nodes joined by a `JoinNode`, then a `report_node` combines outputs into a formatted city report.

**ticket_workflow** — conditional routing: `ticket_classifier_agent` (structured output via `Ticket` Pydantic schema) → `route_ticket` function → one of `technical_support_agent`, `billing_support_agent`, or `general_support_agent` based on category.

**feedback_workflow** — parallel fan-out / fan-in: `sentiment_analysis_agent`, `issues_extraction_agent`, and `suggestions_extraction_agent` run in parallel → `JoinNode` → `report_agent` synthesises a consolidated feedback report.

**article_refinement_workflow** — iterative loop with scoring: `writer_agent` → `reviewer_agent` (outputs structured `Review` with per-criterion scores) → `route_review` gate — loops back to writer if score < 8 or revision count < 5, otherwise exits to `display_article`. Demonstrates stateful iteration via `revision_count` in workflow state.

## Setup

1. Clone the repo
2. Create a virtual environment and activate it
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```
3. Install Google ADK
   ```bash
   pip install google-adk
   ```
4. Go into any agent folder and create a `.env` file with your API keys
5. Run the agent
   ```bash
   adk web
   ```

For standalone runner scripts (`session_agent_runner`, `state_agent_runner`):
```bash
python run_agent.py
```

For the Streamlit chatbot UI (`chatbot_agent_runner`):
```bash
streamlit run app.py
```

## Notes

- `.env` files are excluded from git for security
- Each agent folder has its own `agent.py` as the entry point
- `nexuslearn_refund_agent` needs the database set up first by running `setup_database.py`
- `coding_agent` requires Node.js and `npx` for the MCP shell server
- `mcp_agent` requires a valid `GITHUB_TOKEN` in its `.env`
- Runner scripts (`*_runner`) use `adk Runner` directly — no `adk web` needed
- `memory_agent_runner` PostgreSQL backend requires a running Postgres instance and `DATABASE_URL` in `.env`
- `graph_workflows` sub-folders are standalone ADK `Workflow` apps — run each with `adk web` from inside its folder
- `collaborative_agents` sub-folders each have their own `__init__.py` and can be run independently with `adk web`
- `streaming_agent` Streamlit UI requires `streamlit` installed; run with `streamlit run app.py`

## License

MIT
