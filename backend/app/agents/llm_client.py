import json
import logging
from typing import Any

from google import genai
from google.genai import types

from app.config import settings

logger = logging.getLogger(__name__)

DEFAULT_MODEL = "gemini-3.5-flash-lite"


class LLMConfigurationError(Exception):
    pass


def get_gemini_client() -> genai.Client:
    if not settings.GEMINI_API_KEY or settings.GEMINI_API_KEY.startswith("your_"):
        raise LLMConfigurationError(
            "GEMINI_API_KEY is not configured. Please set a valid Gemini API key in .env."
        )
    return genai.Client(api_key=settings.GEMINI_API_KEY)


def generate_json(system_instruction: str, user_prompt: str, temperature: float = 0.2) -> dict[str, Any]:
    """Call Gemini API and parse structured JSON output."""
    client = get_gemini_client()
    response = client.models.generate_content(
        model=DEFAULT_MODEL,
        contents=user_prompt,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=temperature,
            response_mime_type="application/json",
        ),
    )
    text = (response.text or "").strip()
    if not text:
        raise ValueError("Empty response received from Gemini API.")
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        # Attempt to strip markdown code fences if present
        cleaned = text.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            logger.error("Failed to parse JSON from Gemini: %s", text[:500])
            raise ValueError(f"Invalid JSON returned by LLM: {exc}") from exc
