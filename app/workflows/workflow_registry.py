import json


class WorkflowRegistry:

    def __init__(self, workflow_file):

        with open(workflow_file, "r") as f:

            data = json.load(f)

        self.workflows = {}

        for workflow in data["workflows"]:

            self.workflows[
                workflow["id"]
            ] = workflow

    def get_workflow(self, workflow_id):

        return self.workflows.get(
            workflow_id
        )