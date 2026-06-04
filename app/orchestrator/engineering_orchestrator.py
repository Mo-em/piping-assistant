import logging
from typing import Any, Dict, List, Optional

from app.tools.router import route_query
from app.tools.parameter_extractor import ParameterExtractor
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
extractor = ParameterExtractor()

_WORKFLOW_TEMPLATE: Dict[str, Optional[Any]] = {
    "material": None,
    "outside_diameter": None,
    "design_pressure": None,
    "design_temperature": None,
    "pressure_type": "unknown",
    "corrosion_allowance": None,
    "joint_efficiency": None,
    "mill_tolerance": None,
}

_workflow_state: Dict[str, Any] = {
    "current_workflow": None,
    "workflow_status": None,
    "workflow_parameters": _WORKFLOW_TEMPLATE.copy(),
    "missing_parameters": [],
    "workflow_history": [],
}


def _reset_workflow_state() -> None:
    _workflow_state["current_workflow"] = None
    _workflow_state["workflow_status"] = None
    _workflow_state["workflow_parameters"] = _WORKFLOW_TEMPLATE.copy()
    _workflow_state["missing_parameters"] = []
    _workflow_state["workflow_history"] = []


def _start_pipe_thickness_workflow() -> None:
    _workflow_state["current_workflow"] = "PIPE_THICKNESS"
    _workflow_state["workflow_status"] = "COLLECTING_INPUTS"
    _workflow_state["workflow_parameters"] = _WORKFLOW_TEMPLATE.copy()
    _workflow_state["workflow_history"] = ["Started PIPE_THICKNESS workflow"]


def _update_workflow_parameters(extracted_parameters: Dict[str, Any]) -> List[str]:
    updated: List[str] = []
    params = _workflow_state["workflow_parameters"]

    for key, value in extracted_parameters.items():
        if key not in params or value is None:
            continue
        if params[key] != value:
            params[key] = value
            updated.append(key)

    _workflow_state["missing_parameters"] = _compute_missing_parameters()
    return updated


def _compute_missing_parameters() -> List[str]:
    params = _workflow_state["workflow_parameters"]
    missing = [
        field
        for field in ["material", "outside_diameter", "design_pressure", "design_temperature", "pressure_type"]
        if not params.get(field) or params.get(field) == "unknown"
    ]
    return missing


def _format_workflow_message(title: str, updated: List[str], missing: List[str]) -> str:
    lines = [
        f"Engineering Task {title}:",
        "",
        "Task:",
        "Pipe Wall Thickness Calculation",
        "",
        "Status:",
        "Collecting Required Inputs",
        "",
        "Required Inputs:",
    ]
    for field in ["material", "outside_diameter", "design_pressure", "design_temperature", "pressure_type"]:
        marker = "□"
        if field not in missing:
            marker = "✓"
        lines.append(f"{marker} {field.replace('_', ' ').title()}")
    lines.append("")
    if updated:
        lines.append("Updated:")
        for field in updated:
            value = _workflow_state["workflow_parameters"].get(field)
            lines.append(f"✓ {field.replace('_', ' ').title()}: {value}")
        lines.append("")
    if missing:
        lines.append("Still Required:")
        for field in missing:
            lines.append(f"□ {field.replace('_', ' ').title()}")
        lines.append("")
        lines.append("Please provide the missing information.")

    return "\n".join(lines)


def get_workflow_status() -> Dict[str, Any]:
    params = _workflow_state["workflow_parameters"]
    missing = _workflow_state["missing_parameters"]
    completed = [
        field for field in ["material", "outside_diameter", "design_pressure", "design_temperature", "pressure_type"]
        if params.get(field) and params.get(field) != "unknown"
    ]

    return {
        "task": _workflow_state["current_workflow"],
        "status": _workflow_state["workflow_status"],
        "completed_inputs": completed,
        "missing_inputs": missing,
    }


def handle_user_request(user_message: str):
    """Main controller: routes message to engineering workflows or OpenAI.

    Returns either a structured dict (for workflows) or an assistant string from OpenAI.
    """
    try:
        logger.info("USER MESSAGE: %s", user_message)

        normalized = (user_message or "").strip().lower()
        routing = route_query(user_message)
        task = routing.get("tasks", [None])[0]
        intent = task.upper() if task else None

        logger.info("INTENT: %s", intent)

        if normalized == "cancel calculation":
            _reset_workflow_state()
            return "Engineering workflow canceled. The previous task has been reset."

        if normalized == "continue calculation":
            if _workflow_state["current_workflow"] is None:
                return "There is no engineering workflow to continue."
            status = get_workflow_status()
            return _format_workflow_message("Continue", status["completed_inputs"], status["missing_inputs"])

        if intent == "PIPE_THICKNESS" and _workflow_state["current_workflow"] is None:
            logger.info("ROUTE: ENGINEERING")
            _start_pipe_thickness_workflow()
            extracted = extractor.extract_parameters(user_message, intent)
            updated = _update_workflow_parameters(extracted["parameters"])
            _workflow_state["workflow_history"].append("Received initial PIPE_THICKNESS inputs")
            _workflow_state["workflow_status"] = "COLLECTING_INPUTS"
            return _format_workflow_message("Started", updated, _workflow_state["missing_parameters"])

        if _workflow_state["current_workflow"] == "PIPE_THICKNESS":
            extracted = extractor.extract_parameters(user_message, "PIPE_THICKNESS")
            updated = _update_workflow_parameters(extracted["parameters"])
            if updated:
                _workflow_state["workflow_history"].append(f"Updated {updated}")
                _workflow_state["workflow_status"] = "COLLECTING_INPUTS"
                return _format_workflow_message("Updated", updated, _workflow_state["missing_parameters"])

            # The message did not advance the current workflow, treat as a pause or unrelated question.
            if intent != "PIPE_THICKNESS":
                logger.info("ROUTE: OPENAI (paused workflow)")
                openai_answer = ""
                if openai_client is not None:
                    openai_answer = openai_client.chat(
                        system_prompt="You are an engineering assistant for an Engineering AI Copilot.",
                        user_prompt=user_message,
                    )
                else:
                    openai_answer = "OpenAI client not configured."

                status = get_workflow_status()
                current_task_msg = (
                    "\n\nCurrent engineering task remains:\n"
                    "Pipe Wall Thickness Calculation\n\n"
                    "Status:\n"
                    "Collecting Inputs"
                )
                return f"{openai_answer}{current_task_msg}"

        # No active workflow or different task: fallback to OpenAI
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