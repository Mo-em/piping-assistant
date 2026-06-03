import json


class DependencyEngine:

    def __init__(self, graph_file):

        with open(graph_file, "r") as f:
            graph_data = json.load(f)

        self.graph = {}

        for node in graph_data["nodes"]:

            self.graph[node["id"]] = node

    # -----------------------------------
    # GET DIRECT REQUIREMENTS
    # -----------------------------------

    def get_requirements(self, node_id):

        node = self.graph.get(node_id)

        if not node:
            return []

        return node.get("requires", [])

    # -----------------------------------
    # GET ALL REQUIREMENTS RECURSIVELY
    # -----------------------------------

    def get_all_requirements(self, node_id):

        requirements = set()

        self._walk_dependencies(
            node_id,
            requirements
        )

        return list(requirements)

    def _walk_dependencies(
        self,
        node_id,
        requirements
    ):

        direct = self.get_requirements(node_id)

        for dep in direct:

            if dep not in requirements:

                requirements.add(dep)

                self._walk_dependencies(
                    dep,
                    requirements
                )

    # -----------------------------------
    # FIND MISSING PARAMETERS
    # -----------------------------------

    def find_missing_requirements(
        self,
        target_node,
        available_parameters
    ):

        needed = self.get_all_requirements(
            target_node
        )

        missing = []

        for item in needed:

            if item not in available_parameters:

                missing.append(item)

        return missing