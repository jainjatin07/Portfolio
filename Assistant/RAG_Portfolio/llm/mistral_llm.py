import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from config import (
    GEMINI_MODEL,
    TEMPERATURE
)


load_dotenv()


class GeminiLLM:

    _llm = None

    def __init__(self):

        if GeminiLLM._llm is None:

            api_key = os.getenv(
                "GEMINI_API_KEY"
            )

            if not api_key:
                raise ValueError(
                    "GEMINI_API_KEY is not configured."
                )

            GeminiLLM._llm = ChatGoogleGenerativeAI(
                model=GEMINI_MODEL,
                temperature=TEMPERATURE,
                api_key=api_key,
                max_retries=2,
                timeout=30
            )

    def get_llm(self):

        return GeminiLLM._llm


# Backward compatibility with existing imports
MistralLLM = GeminiLLM
