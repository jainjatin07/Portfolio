import os

from dotenv import load_dotenv
from langchain_mistralai import MistralAIEmbeddings

from config import MISTRAL_EMBEDDING_MODEL


load_dotenv()


class EmbeddingModel:

    _model = None

    def __init__(self):

        if EmbeddingModel._model is None:

            api_key = os.getenv(
                "MISTRAL_API_KEY"
            )

            if not api_key:
                raise ValueError(
                    "MISTRAL_API_KEY is not configured."
                )

            EmbeddingModel._model = MistralAIEmbeddings(
                model=MISTRAL_EMBEDDING_MODEL,
                api_key=api_key
            )

    def get_model(self):

        return EmbeddingModel._model