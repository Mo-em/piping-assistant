# app/tools/parameter_extractor.py
import logging
import re
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class ParameterExtractor:
    """Extract engineering parameters from free-text user messages.

    Extensible for multiple engineering tasks. Focuses on `PIPE_THICKNESS`
    extraction while remaining generic for future tasks.
    """

    # Patterns
    _PAT_MATERIAL = re.compile(r"\b(ASTM[^,;:\n]+|A\s?\d+[^,;:\n]+|\bGr\b[^,;:\n]+)", re.IGNORECASE)
    _PAT_OD = re.compile(
        r"\b(?:OD|outside diameter)\s*[:=]?\s*([0-9]+(?:\.[0-9]+)?\s*(?:mm|cm|inches|inch|in))",
        re.IGNORECASE,
    )
    _PAT_GENERIC_DIAMETER = re.compile(
        r"\boutside\s*diameter\b.*?([0-9]+(?:\.[0-9]+)?\s*(?:mm|cm|in|inch|inches))", re.IGNORECASE
    )
    _PAT_PRESSURE = re.compile(r"([0-9]+(?:\.[0-9]+)?)\s*(bar|mpa|kpa|pa|psi)", re.IGNORECASE)
    _PAT_TEMPERATURE = re.compile(r"([0-9]+(?:\.[0-9]+)?)\s*(?:°?\s*)?(C|celsius|celcius)", re.IGNORECASE)
    _PAT_CORROSION = re.compile(
        r"corrosion allowance\s*[:=]?\s*([0-9]+(?:\.[0-9]+)?\s*(?:mm|in|inch))", re.IGNORECASE
    )
    _PAT_JOINT_EFF = re.compile(r"joint efficiency\s*[:=]?\s*([0-9]+(?:\.[0-9]+)?)", re.IGNORECASE)
    _PAT_MILL_TOL = re.compile(r"mill tolerance\s*[:=]?\s*([0-9]+(?:\.[0-9]+)?%?)", re.IGNORECASE)

    _PAT_INTERNAL = re.compile(r"\b(internal pressure|internal)\b", re.IGNORECASE)
    _PAT_EXTERNAL = re.compile(r"\b(external pressure|external|vacuum|collapse)\b", re.IGNORECASE)

    def extract_parameters(self, user_message: str, engineering_task: str) -> Dict[str, Any]:
        """Extract parameters for the given engineering task.

        Returns a dict with keys:
          - task
          - parameters (dict)
          - missing_parameters (list)
          - clarifications_required (list)
        """
        task = (engineering_task or "").upper()

        # Base parameters with pressure_type defaulting to 'unknown'
        parameters: Dict[str, Optional[Any]] = {
            "material": None,
            "outside_diameter": None,
            "design_pressure": None,
            "design_temperature": None,
            "pressure_type": "unknown",
            # optional
            "corrosion_allowance": None,
            "joint_efficiency": None,
            "mill_tolerance": None,
        }

        clarifications_required: List[str] = []

        text = user_message or ""

        if task == "PIPE_THICKNESS":
            # material
            m = self._PAT_MATERIAL.search(text)
            if m:
                parameters["material"] = m.group(0).strip()

            # outside diameter (prefer explicit OD)
            od = None
            m_od = self._PAT_OD.search(text)
            if m_od:
                od = m_od.group(1).strip()
            else:
                m_od = self._PAT_GENERIC_DIAMETER.search(text)
                if m_od:
                    od = m_od.group(1).strip()
            if od:
                parameters["outside_diameter"] = od

            # design pressure (try to prefer pressure mentions)
            design_p = None
            for match in re.finditer(self._PAT_PRESSURE, text):
                span_start = match.start()
                window = text[max(0, span_start - 20) : match.end() + 20].lower()
                if "pressure" in window or design_p is None:
                    design_p = f"{match.group(1)} {match.group(2)}"
                    break
            if design_p:
                parameters["design_pressure"] = design_p

            # design temperature
            t = self._PAT_TEMPERATURE.search(text)
            if t:
                parameters["design_temperature"] = f"{t.group(1)} {t.group(2)}"

            # optional fields
            c = self._PAT_CORROSION.search(text)
            if c:
                parameters["corrosion_allowance"] = c.group(1).strip()

            j = self._PAT_JOINT_EFF.search(text)
            if j:
                try:
                    parameters["joint_efficiency"] = float(j.group(1))
                except Exception:
                    parameters["joint_efficiency"] = j.group(1)

            mt = self._PAT_MILL_TOL.search(text)
            if mt:
                parameters["mill_tolerance"] = mt.group(1).strip()

            # pressure type detection
            if self._PAT_INTERNAL.search(text):
                parameters["pressure_type"] = "internal"
            elif self._PAT_EXTERNAL.search(text):
                parameters["pressure_type"] = "external"

            # Clarification: if pressure exists but pressure_type unknown
            if parameters["design_pressure"] and parameters["pressure_type"] == "unknown":
                clarifications_required.append(
                    "Is the pressure internal pressure or external pressure?"
                )

        else:
            # Generic fallback extraction for other task types
            m = self._PAT_MATERIAL.search(text)
            if m:
                parameters["material"] = m.group(0).strip()
            m_od = self._PAT_OD.search(text)
            if m_od:
                parameters["outside_diameter"] = m_od.group(1).strip()
            p = self._PAT_PRESSURE.search(text)
            if p:
                parameters["design_pressure"] = f"{p.group(1)} {p.group(2)}"
            t = self._PAT_TEMPERATURE.search(text)
            if t:
                parameters["design_temperature"] = f"{t.group(1)} {t.group(2)}"

            if self._PAT_INTERNAL.search(text):
                parameters["pressure_type"] = "internal"
            elif self._PAT_EXTERNAL.search(text):
                parameters["pressure_type"] = "external"

            if parameters["design_pressure"] and parameters["pressure_type"] == "unknown":
                clarifications_required.append(
                    "Is the pressure internal pressure or external pressure?"
                )

        # Required fields (keeps future-proof; same set used for unknown tasks)
        required_fields = (
            ["material", "outside_diameter", "design_pressure", "design_temperature"]
        )

        missing_parameters = [f for f in required_fields if not parameters.get(f)]

        # Logging
        logger.info("Extracted parameters: %s", {k: v for k, v in parameters.items() if v is not None})
        logger.info("Missing parameters: %s", missing_parameters)
        if clarifications_required:
            logger.info("Required clarification: %s", clarifications_required)

        return {
            "task": task,
            "parameters": parameters,
            "missing_parameters": missing_parameters,
            "clarifications_required": clarifications_required,
        }


__all__ = ["ParameterExtractor"]