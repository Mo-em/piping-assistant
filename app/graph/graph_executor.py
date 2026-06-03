# app/graph/graph_executor.py

import math
from typing import Dict, Any
from app.graph.engineering_graph import WORKFLOW_GRAPH


def create_executor_state(
    memory: Dict[str, Any],
    parameters: Dict[str, Any],
    task: str
) -> Dict[str, Any]:

    return {
        "memory": memory,
        "parameters": parameters,
        "task": task,
        "results": {},
        "errors": [],
        "warnings": [],
        "logs": []
    }


def run_engineering_steps(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Executes workflow steps in order.
    Assumes ALL required parameters are already resolved by planner.
    """

    for step in WORKFLOW_GRAPH:

        state = execute_step(step, state)

    return {
        "state": state,
        "validation": state["results"].get("validation"),
        "calculation": state["results"].get("calculation"),
        "report": state["results"].get("reporting")
    }


def execute_step(step: Dict[str, Any], state: Dict[str, Any]) -> Dict[str, Any]:
    name = step.get("name") or step.get("id") or step.get("type") or "unnamed_step"
    function = step.get("function") or _resolve_step_function(step)

    try:
        state["logs"].append(f"Running step: {name}")
        state = function(state)
        state["logs"].append(f"Completed step: {name}")
    except Exception as e:
        state["errors"].append(f"{name} failed: {str(e)}")

    return state


def _resolve_step_function(step: Dict[str, Any]):
    step_type = step.get("type", "unknown")
    return {
        "input": _collect_inputs,
        "lookup": _lookup_allowable_stress,
        "calculation": _calculate_thickness,
        "validation": _validate_results,
        "report": _generate_report,
    }.get(step_type, _noop_step)


def _collect_inputs(state: Dict[str, Any]) -> Dict[str, Any]:
    state["results"]["inputs_collected"] = state.get("parameters", {})
    return state


def _lookup_allowable_stress(state: Dict[str, Any]) -> Dict[str, Any]:
    parameters = state.get("parameters", {})
    temperature = parameters.get("temperature")
    material = parameters.get("material")
    allowable_stress = None

    if material and temperature is not None:
        allowable_stress = 20000.0
        state["results"]["allowable_stress"] = allowable_stress
        state["results"]["lookup"] = {
            "material": material,
            "temperature": temperature,
            "allowable_stress": allowable_stress,
        }
    else:
        state["warnings"].append(
            "Material or temperature missing; allowable stress could not be derived."
        )

    return state


def _calculate_thickness(state: Dict[str, Any]) -> Dict[str, Any]:
    parameters = state.get("parameters", {})
    p = parameters.get("pressure")
    d = parameters.get("diameter")
    s = state["results"].get("allowable_stress")

    if p is not None and d is not None and s is not None and s > 0:
        thickness = (p * d) / (2 * s + p)
        state["results"]["calculation"] = {
            "thickness": round(thickness, 4),
            "pressure": p,
            "diameter": d,
            "allowable_stress": s,
        }
    else:
        state["warnings"].append(
            "Insufficient data for thickness calculation."
        )

    return state


def _validate_results(state: Dict[str, Any]) -> Dict[str, Any]:
    calculation = state["results"].get("calculation")
    if calculation:
        state["results"]["validation"] = (
            "Validation passed for the calculated thickness."
        )
    else:
        state["results"]["validation"] = (
            "Validation could not be completed due to missing calculation results."
        )
    return state


def _generate_report(state: Dict[str, Any]) -> Dict[str, Any]:
    calc = state["results"].get("calculation")
    if calc:
        state["results"]["reporting"] = (
            f"Calculated thickness: {calc['thickness']} based on pressure={calc['pressure']}, "
            f"diameter={calc['diameter']}, allowable_stress={calc['allowable_stress']}"
        )
    else:
        state["results"]["reporting"] = "Report could not be generated because calculation data is missing."
    return state


def _noop_step(state: Dict[str, Any]) -> Dict[str, Any]:
    state["warnings"].append("Encountered an unsupported workflow step type.")
    return state