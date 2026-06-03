import logging

from app.tools.router import route_query
from app.graph.planner import Planner
from app.llm.openai_client import OpenAIClient
from knowledge_loader import load_dependency_graph

logger = logging.getLogger(__name__)

# Initialize clients and planner
openai_client = None
try:
    openai_client = OpenAIClient()
except Exception:
    # OpenAI key may not be set in test contexts; keep client optional
    openai_client = None

dependency_graph = load_dependency_graph()
planner = Planner(dependency_graph)


def handle_user_request(user_message: str):
    """Main controller: routes message to engineering workflows or OpenAI.

    Returns either a structured dict (for workflows) or an assistant string from OpenAI.
    """
    try:
        logger.info("USER MESSAGE: %s", user_message)

        routing = route_query(user_message)
        task = routing.get("tasks", [None])[0]
        intent = task.upper() if task else None

        logger.info("INTENT: %s", intent)

        # Engineering route
        if intent == "PIPE_THICKNESS":
            logger.info("ROUTE: ENGINEERING")
            return planner.start_workflow(user_message, intent)

        # Fallback to OpenAI for general conversation
        logger.info("ROUTE: OPENAI")
        if openai_client is None:
            return "OpenAI client not configured."

        return openai_client.chat(
            system_prompt="You are an engineering assistant for an Engineering AI Copilot.",
            user_prompt=user_message,
        )
    except Exception:
        logger.exception("Orchestrator encountered an error while handling request")
        # Try OpenAI as a last-resort fallback if available
        try:
            if openai_client is not None:
                return openai_client.chat(
                    system_prompt="You are an engineering assistant for an Engineering AI Copilot.",
                    user_prompt=user_message,
                )
        except Exception:
            logger.exception("OpenAI fallback also failed")

        # Return a friendly message for UI
        return "Sorry, the orchestrator encountered an internal error."