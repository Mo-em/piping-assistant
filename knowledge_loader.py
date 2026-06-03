import json
from pathlib import Path
from typing import Dict, List, Any


def load_dependency_graph(file_path: str = None) -> Dict[str, List[str]]:
    root = Path(__file__).resolve().parent
    dependency_file = Path(file_path) if file_path else root / "knowledge" / "dependencies" / "asme_b31_3_dependencies.json"

    with open(dependency_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    nodes = data.get("nodes", [])
    return {node["id"]: node.get("requires", []) for node in nodes}
