from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Any, Dict, Optional

from openai import OpenAI, OpenAIError

logger = logging.getLogger(__name__)
logger.addHandler(logging.NullHandler())


class OpenAIClient:
    """A reusable OpenAI client wrapper for the Engineering AI Copilot.

    This class centralizes OpenAI configuration, request handling, and
    response extraction so the engineering agent can remain focused on
    task orchestration and reasoning.

    Attributes:
        api_key: API key for OpenAI authentication.
        model: OpenAI model name used for chat requests.
        timeout: Request timeout in seconds.
        base_url: Optional custom OpenAI base URL.
        config_path: Optional path used for future OpenAI client configuration.
        client: Instantiated OpenAI SDK client.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "gpt-4.1-mini",
        timeout: int = 60,
        base_url: Optional[str] = None,
        config_path: Optional[Path] = None,
    ) -> None:
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise EnvironmentError(
                "OPENAI_API_KEY environment variable is required for OpenAIClient"
            )

        self.model = model
        self.timeout = timeout
        self.base_url = base_url
        self.config_path = Path(config_path) if config_path else Path.home() / ".openai_client"
        self.client = self._build_client()

        logger.debug(
            "Initialized OpenAIClient(model=%s, timeout=%s, base_url=%s, config_path=%s)",
            self.model,
            self.timeout,
            self.base_url,
            self.config_path,
        )

    def _build_client(self) -> OpenAI:
        """Create a configured OpenAI SDK client instance."""
        client_kwargs: Dict[str, Any] = {"api_key": self.api_key}

        if self.base_url:
            client_kwargs["base_url"] = self.base_url

        return OpenAI(**client_kwargs)

    def chat(self, system_prompt: str, user_prompt: str) -> str:
        """Send the system and user prompts to OpenAI and return assistant text.

        Args:
            system_prompt: The system-level prompt describing the assistant role.
            user_prompt: The user message to forward to the model.

        Returns:
            The plain assistant response text.

        Raises:
            ValueError: When required prompts are missing.
            RuntimeError: When the OpenAI request fails.
        """
        if not system_prompt:
            raise ValueError("system_prompt must be a non-empty string")
        if not user_prompt:
            raise ValueError("user_prompt must be a non-empty string")

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

        logger.info("Sending OpenAI chat request using model=%s", self.model)

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                timeout=self.timeout,
            )
            assistant_text = self._extract_assistant_text(response)
            logger.debug("Received OpenAI assistant text of length=%s", len(assistant_text))
            return assistant_text
        except OpenAIError as exc:
            logger.exception("OpenAI API error during chat request")
            raise RuntimeError("OpenAI API error occurred during chat request") from exc
        except Exception as exc:
            print("\nOPENAI ERROR:")
            print(type(exc))
            print(exc)
            raise

    def _extract_assistant_text(self, response: Any) -> str:
        """Extract assistant text from the OpenAI chat response."""
        if not response:
            raise ValueError("OpenAI response is empty")

        choices = getattr(response, "choices", None)
        if choices is None and isinstance(response, dict):
            choices = response.get("choices")

        if not choices:
            raise ValueError("OpenAI response did not contain any choices")

        first_choice = choices[0]
        # Message can be an SDK model object (with `.content`) or a dict
        message = getattr(first_choice, "message", None)
        if message is None and isinstance(first_choice, dict):
            message = first_choice.get("message")

        if message is None:
            # Support older/alternate formats where text may be directly on the choice
            if isinstance(first_choice, dict):
                alt = first_choice.get("text") or first_choice.get("content")
                if isinstance(alt, str):
                    return alt.strip()
            raise ValueError("OpenAI response choice did not include a message")

        # Extract content from different message shapes
        content = None
        if isinstance(message, dict):
            content = message.get("content")
        else:
            # SDK message objects typically expose a `content` attribute
            content = getattr(message, "content", None)
            # Some SDK wrappers may expose `to_dict()`
            if content is None and hasattr(message, "to_dict"):
                try:
                    content = message.to_dict().get("content")
                except Exception:
                    content = None

        if not isinstance(content, str):
            raise ValueError("OpenAI response message content is missing or invalid")

        return content.strip()

    def extract_parameters(self, text: str) -> Dict[str, Any]:
        """Placeholder for future parameter extraction logic."""
        raise NotImplementedError("extract_parameters is not implemented yet")

    def classify_intent(self, text: str) -> str:
        """Placeholder for future intent classification logic."""
        raise NotImplementedError("classify_intent is not implemented yet")

    def summarize_report(self, report_text: str) -> str:
        """Placeholder for future report summarization logic."""
        raise NotImplementedError("summarize_report is not implemented yet")
