# app/graph/concept_resolver.py

from typing import Dict, Any, List


class ConceptResolver:

    def __init__(self, dependency_graph: Dict[str, List[str]]):
        """
        dependency_graph format:
        {
            "allowable_stress": ["material", "temperature"],
            "required_thickness": ["pressure", "diameter", "allowable_stress"]
        }
        """
        self.graph = dependency_graph

    def resolve(self, concept: str, available: Dict[str, Any]) -> Dict[str, Any]:
        """
        Returns:
            {
                "known": [],
                "missing": [],
                "derivable": [],
                "blocked": []
            }
        """

        result = {
            "known": [],
            "missing": [],
            "derivable": [],
            "blocked": []
        }

        self._resolve_recursive(concept, available, result, set())

        return result

    def _resolve_recursive(
        self,
        concept: str,
        available: Dict[str, Any],
        result: Dict[str, List[str]],
        visited: set
    ):

        if concept in visited:
            return

        visited.add(concept)

        # ---------------------------------------
        # Case 1: already known
        # ---------------------------------------
        if concept in available:
            result["known"].append(concept)
            return

        # ---------------------------------------
        # Case 2: can be derived
        # ---------------------------------------
        if concept in self.graph:
            dependencies = self.graph[concept]

            unresolved = []

            for dep in dependencies:
                if dep not in available:
                    unresolved.append(dep)

            if not unresolved:
                result["derivable"].append(concept)
            else:
                result["blocked"].append({
                    "concept": concept,
                    "missing": unresolved
                })

            # recursively resolve dependencies
            for dep in dependencies:
                self._resolve_recursive(dep, available, result, visited)

        else:
            # ---------------------------------------
            # Case 3: unknown concept
            # ---------------------------------------
            result["missing"].append(concept)