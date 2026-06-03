# app/tools/router.py

def route_query(user_input: str) -> dict:
    """
    Simple intent router (can later become LLM-based).
    """

    input_lower = user_input.lower()

    if "pipe" in input_lower or "thickness" in input_lower:
        return {"tasks": ["pipe_thickness"]}

    return {"tasks": []}