# engineering_orchestrator.py

import logging

from tools.router import route_query
from tools.parameter_extractor import extract_parameters

from app.graph.planner import Planner
from app.graph.graph_executor import run_engineering_steps
from app.llm.openai_client import OpenAIClient
from knowledge_loader import load_dependency_graph  # assumed loader

logger = logging.getLogger(__name__)
openai_client = OpenAIClient()
_orchestrator_memory = {}


# Load dependency graph once
dependency_graph = load_dependency_graph()
planner = Planner(dependency_graph)


def handle_user_request(user_input):
    """Route a user message through the EngineeringOrchestrator."""
    logger.info("User message received")

    result = run_engineering_agent(user_input, _orchestrator_memory, retrieved_chunks=None)
    logger.info("Request sent to orchestrator")

    task = result.get("task")
    logger.info("Intent detected: %s", task)

    if result.get("report") or result.get("calculation") or result.get("validation"):
        logger.info("Routing destination selected: Engineering workflow")
        return result.get("report") or result.get("calculation") or result.get("validation")

    if result.get("question"):
        logger.info("Routing destination selected: Engineering workflow follow-up question")
        return result.get("question")

    logger.info("Routing destination selected: OpenAI fallback")
    return openai_client.chat(
        system_prompt="You are an engineering assistant for an Engineering AI Copilot.",
        user_prompt=user_input,
    )


def run_engineering_agent(user_input, memory, retrieved_chunks):

    # -----------------------------------
    # 1. ROUTING
    # -----------------------------------
    routing = route_query(user_input)
    task = routing.get("tasks", [None])[0]

    if task:
        memory["task"] = task

    task = memory.get("task")

    # -----------------------------------
    # 2. PARAMETER EXTRACTION
    # -----------------------------------
    new_params = extract_parameters(user_input)

    if new_params:
        memory.setdefault("parameters", {}).update(new_params)

    parameters = memory.get("parameters", {})

    # -----------------------------------
    # 3. PLANNING (NEW CORE LOGIC)
    # -----------------------------------

    if task == "pipe_thickness":

        plan = planner.plan(
            goal="required_thickness",
            available=parameters
        )

        memory["plan"] = plan

        # -----------------------------------
        # CASE 1: Missing inputs → ask user
        # -----------------------------------
        if not plan["ready"]:

            return {
                "task": task,
                "question": plan["next_question"],
                "missing": plan["missing"],
                "memory": memory
            }

        # -----------------------------------
        # CASE 2: Ready → execute workflow
        # -----------------------------------
        engine_output = run_engineering_steps(
            state={
                "parameters": parameters,
                "task": task
            }
        )

        memory["results"] = engine_output["state"]["results"]

        return {
            "task": task,
            "validation": engine_output.get("validation"),
            "calculation": engine_output.get("calculation"),
            "report": engine_output.get("report"),
            "memory": memory
        }

    # -----------------------------------
    # DEFAULT RESPONSE
    # -----------------------------------
    return {
        "task": task,
        "question": None,
        "memory": memory
    }