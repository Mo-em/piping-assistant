from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List


class StandardLoaderError(Exception):
    """Base exception for standard loader failures."""


class StandardNotFoundError(StandardLoaderError):
    """Raised when a requested standard file cannot be found."""


class InvalidStandardFileError(StandardLoaderError):
    """Raised when a standard JSON file is unreadable or missing expected content."""


class StandardLoader:
    """Loader for engineering standard knowledge files.

    This loader locates JSON files beneath the knowledge/standards directory,
    loads the file contents as structured Python dictionaries, validates
    required schema keys, and exposes available standards and topics.
    """

    REQUIRED_KEYS = {
        "standard",
        "section",
        "title",
        "concept",
        "required_inputs",
        "derived_inputs",
        "formula_references",
        "validation_rules",
        "assumptions",
        "limitations",
        "engineering_notes",
        "workflow_requirements",
        "references",
    }

    def __init__(self, standards_root: Path | None = None) -> None:
        """Initialize the loader with an optional standards root path.

        If no root path is provided, the loader resolves the standards
        directory relative to this module file. If the package-level path
        does not exist, it falls back to a repository-level knowledge path.
        """
        if standards_root is None:
            standards_root = self._find_default_standards_root()
        self.standards_root = standards_root

    def _find_default_standards_root(self) -> Path:
        module_standard_path = Path(__file__).resolve().parent / "standards"
        if module_standard_path.is_dir():
            return module_standard_path

        repo_root = Path(__file__).resolve().parents[2]
        fallback_path = repo_root / "knowledge" / "standards"
        if fallback_path.is_dir():
            return fallback_path

        return module_standard_path

    def load_standard(self, standard: str, topic: str) -> Dict[str, Any]:
        """Load a standard topic JSON file and return its structured contents.

        Parameters:
            standard: The standard identifier, e.g. "ASME B31.3" or "ASME_B31_3".
            topic: The topic identifier, e.g. "PIPE_THICKNESS" or "pipe_thickness".

        Returns:
            A Python dictionary representing the standard JSON contents.

        Raises:
            StandardNotFoundError: If the requested standard/topic file does not exist.
            InvalidStandardFileError: If the JSON file is invalid or missing required keys.
        """
        standard_path = self._resolve_standard_path(standard, topic)

        if not standard_path.is_file():
            raise StandardNotFoundError(
                f"Standard file not found: {standard_path}"
            )

        data = self._load_json(standard_path)
        self._validate_standard_schema(data, standard_path)
        return data

    def standard_exists(self, standard: str, topic: str) -> bool:
        """Return True when the requested standard/topic file exists."""
        return self._resolve_standard_path(standard, topic).is_file()

    def list_available_standards(self) -> List[str]:
        """Return a sorted list of standard identifiers available in the standards root."""
        standards: List[str] = []
        seen: set[str] = set()

        for path in self._discover_standard_files():
            try:
                payload = self._load_json(path)
            except InvalidStandardFileError:
                continue

            standard_value = payload.get("standard")
            if isinstance(standard_value, str) and standard_value not in seen:
                seen.add(standard_value)
                standards.append(standard_value)

        return sorted(standards)

    def list_topics(self, standard: str) -> List[str]:
        """Return a sorted list of topic identifiers for the requested standard."""
        normalized_standard = self._normalize_name(standard)
        vendor_folder = self._derive_vendor(normalized_standard)
        standard_folder = self.standards_root / vendor_folder

        if not standard_folder.is_dir():
            return []

        topics: List[str] = []
        prefix = f"{normalized_standard}_"

        for path in standard_folder.glob("*.json"):
            stem = path.stem
            if stem.startswith(prefix):
                topic_name = stem[len(prefix) :]
                if topic_name:
                    topics.append(topic_name)

        return sorted(topics)

    def _resolve_standard_path(self, standard: str, topic: str) -> Path:
        normalized_standard = self._normalize_name(standard)
        normalized_topic = self._normalize_name(topic)
        vendor_folder = self._derive_vendor(normalized_standard)
        filename = f"{normalized_standard}_{normalized_topic}.json"
        return self.standards_root / vendor_folder / filename

    def _discover_standard_files(self) -> List[Path]:
        if not self.standards_root.is_dir():
            return []
        return sorted(self.standards_root.rglob("*.json"))

    def _load_json(self, path: Path) -> Dict[str, Any]:
        try:
            text = path.read_text(encoding="utf-8-sig")
        except OSError as exc:
            raise InvalidStandardFileError(
                f"Unable to read standard file: {path}: {exc}"
            ) from exc

        try:
            payload = json.loads(text)
        except json.JSONDecodeError as exc:
            raise InvalidStandardFileError(
                f"Invalid JSON in standard file: {path}: {exc}"
            ) from exc

        if not isinstance(payload, dict):
            raise InvalidStandardFileError(
                f"Standard file content must be a JSON object: {path}"
            )

        return payload

    def _validate_standard_schema(self, payload: Dict[str, Any], path: Path) -> None:
        missing_keys = sorted(self.REQUIRED_KEYS - payload.keys())
        if missing_keys:
            raise InvalidStandardFileError(
                f"Standard file is missing required keys {missing_keys}: {path}"
            )

    @staticmethod
    def _normalize_name(value: str) -> str:
        normalized = value.strip().lower()
        normalized = normalized.replace(".", "_")
        normalized = normalized.replace(" ", "_")
        normalized = "_".join(part for part in normalized.split("_") if part)
        return normalized

    @staticmethod
    def _derive_vendor(normalized_standard: str) -> str:
        return normalized_standard.split("_")[0]


__all__ = [
    "StandardLoader",
    "StandardLoaderError",
    "StandardNotFoundError",
    "InvalidStandardFileError",
]
