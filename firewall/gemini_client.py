
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

_client = None


def get_gemini_client():
    """Create the Gemini client lazily."""

    global _client

    if _client is None:
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise RuntimeError(
                "GEMINI_API_KEY is missing. Configure it in the backend .env file."
            )

        _client = genai.Client(api_key=api_key)

    return _client


async def generate_response(
    messages: list[dict],
    system_instruction: str | None = None,
) -> str:
    """
    Generate a response using Gemini.

    Messages should contain role and content fields.
    """

    client = get_gemini_client()

    contents = [
        types.Content(
            role="model" if message["role"] == "assistant" else "user",
            parts=[types.Part.from_text(text=message["content"])],
        )
        for message in messages
    ]

    config = types.GenerateContentConfig(
        system_instruction=system_instruction,
        temperature=0.3,
        max_output_tokens=1024,
    )

    response = await client.aio.models.generate_content(
        model=GEMINI_MODEL,
        contents=contents,
        config=config,
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty response.")

    return response.text
