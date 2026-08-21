from pathlib import Path

from langchain_community.document_loaders import (
    PyMuPDFLoader,
    TextLoader,
    UnstructuredWordDocumentLoader
)

from config import (
    DATA_PATH,
    SUPPORTED_FILES
)


class PortfolioLoader:

    def __init__(self):

        self.data_path = Path(
            DATA_PATH
        )

    def load_documents(self):

        documents = []

        if not self.data_path.exists():

            raise FileNotFoundError(
                f"Data directory not found: "
                f"{self.data_path}"
            )

        for path in self.data_path.rglob("*"):

            if not path.is_file():
                continue

            suffix = path.suffix.lower()

            if suffix not in SUPPORTED_FILES:
                continue

            if suffix == ".pdf":

                loader = PyMuPDFLoader(
                    str(path)
                )

            elif suffix == ".txt":

                loader = TextLoader(
                    str(path),
                    encoding="utf-8"
                )

            elif suffix == ".docx":

                loader = UnstructuredWordDocumentLoader(
                    str(path)
                )

            else:
                continue

            loaded_documents = loader.load()

            for document in loaded_documents:

                document.metadata[
                    "source_file"
                ] = path.name

            documents.extend(
                loaded_documents
            )

        if not documents:

            raise ValueError(
                "No supported portfolio "
                "documents found."
            )

        return documents