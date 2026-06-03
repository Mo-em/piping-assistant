from app.workflows.workflow_registry import WorkflowRegistry

registry = WorkflowRegistry(
    "knowledge/graphs/workflow_graph.json"
)

workflow = registry.get_workflow(
    "pipe_thickness"
)

print(workflow)