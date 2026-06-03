import json
from pathlib import Path
from typing import Any, Dict, List


def _load_workflow_graph() -> List[Dict[str, Any]]:
    root = Path(__file__).resolve().parents[2]
    workflow_path = root / "knowledge" / "workflows" / "workflow_graph.json"

    try:
        with open(workflow_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        return []

    workflows = data.get("workflows", [])
    if not workflows:
        return []

    return workflows[0].get("steps", [])


WORKFLOW_GRAPH = _load_workflow_graph()
