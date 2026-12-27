import os

from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from config import GEMINI_EMBEDDING_MODEL


load_dotenv()


class EmbeddingModel:

    _model = None

    def __init__(self):

        if EmbeddingModel._model is None:

            api_key = os.getenv(
                "GEMINI_API_KEY"
            )

            if not api_key:
                raise ValueError(
                    "GEMINI_API_KEY is not configured."
                )

            EmbeddingModel._model = GoogleGenerativeAIEmbeddings(
                model=GEMINI_EMBEDDING_MODEL,
                google_api_key=api_key,
                output_dimensionality=768
            )

    def get_model(self):

        return EmbeddingModel._model
