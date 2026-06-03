# app/tools/report_generator.py

def generate_simple_report(state: dict) -> dict:
    """
    Formats final engineering output.
    """

    return {
        "summary": "Engineering calculation completed.",
        "parameters": state.get("parameters", {}),
        "results": state.get("results", {}),
        "errors": state.get("errors", []),
        "warnings": state.get("warnings", [])
    }