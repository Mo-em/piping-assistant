# app/tools/parameter_extractor.py

import re

def extract_parameters(text: str) -> dict:
    """
    Very simple rule-based extractor (LLM can replace later).
    """

    params = {}

    # pressure
    pressure = re.search(r"(\d+)\s*(bar|mpa)", text.lower())
    if pressure:
        params["pressure"] = float(pressure.group(1))

    # diameter
    diameter = re.search(r"(\d+)\s*(inch|in|mm)", text.lower())
    if diameter:
        params["diameter"] = float(diameter.group(1))

    # temperature
    temp = re.search(r"(\d+)\s*(c|celcius|celsius)", text.lower())
    if temp:
        params["temperature"] = float(temp.group(1))

    return params