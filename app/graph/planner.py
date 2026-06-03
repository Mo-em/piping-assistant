# app/graph/planner.py

from typing import Dict, Any
from app.graph.concept_resolver import ConceptResolver


class Planner:

    def __init__(self, dependency_graph: Dict[str, list]):
        self.resolver = ConceptResolver(dependency_graph)

    def plan(self, goal: str, available: Dict[str, Any]) -> Dict[str, Any]:
        """
        Produces a full reasoning snapshot for a goal.
        """

        resolution = self.resolver.resolve(goal, available)

        known = resolution["known"]
        missing = self._flatten_missing(resolution["missing"])
        derivable = resolution["derivable"]
        blocked = resolution["blocked"]

        # Decide if system can proceed
        ready_to_execute = len(missing) == 0 and len(blocked) == 0

        # Choose next best question
        next_question = self._next_question(missing, derivable)

        return {
            "goal": goal,
            "known": known,
            "missing": missing,
            "derivable": derivable,
            "blocked": blocked,
            "ready": ready_to_execute,
            "next_question": next_question
        }

    def _flatten_missing(self, missing_list):
        """
        Converts nested missing structures into flat list.
        """
        flat = []
        for item in missing_list:
            if isinstance(item, dict):
                flat.extend(item.get("missing", []))
            else:
                flat.append(item)
        return list(set(flat))

    def _next_question(self, missing, derivable):
        """
        Prioritize what to ask the user next.
        """

        priority_order = [
            "pressure",
            "diameter",
            "temperature",
            "material"
        ]

        for param in priority_order:
            if param in missing:
                return self._format_question(param)

        # fallback: ask derivable dependencies first
        for d in derivable:
            deps = self.resolver.graph.get(d, [])
            for dep in deps:
                if dep in missing:
                    return self._format_question(dep)

        return None

    def _format_question(self, param):
        return {
            "pressure": "What is the design pressure?",
            "diameter": "What is the pipe diameter?",
            "temperature": "What is the design temperature?",
            "material": "What material is being used?"
        }.get(param, f"Please provide {param}.")

    def start_workflow(self, user_request: str, intent: str) -> dict:
        """
        Start an engineering workflow based on the detected intent.

        This is a lightweight entry point used by the orchestrator to
        begin workflow execution without performing calculations yet.
        Returns a structured status object describing next steps.
        """

        # For now, only support pipe thickness workflow
        if intent and intent.upper() == "PIPE_THICKNESS":
            return {
                "intent": "PIPE_THICKNESS",
                "status": "WORKFLOW_STARTED",
                "next_step": "COLLECT_REQUIRED_INPUTS",
                "message": "Pipe thickness workflow initiated. Collect required inputs from the user."
            }

        return {
            "intent": intent or "UNKNOWN",
            "status": "UNSUPPORTED_WORKFLOW",
            "next_step": None
        }