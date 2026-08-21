from pathlib import Path
import pickle

from rank_bm25 import BM25Okapi


class BM25Store:

    def __init__(self, path):

        self.path = Path(path)

        self.documents = []

        self.bm25 = None

    def build(self, documents):

        if not documents:

            raise ValueError(
                "Cannot build BM25 from empty documents."
            )

        self.documents = documents

        tokenized_documents = [
            document.page_content.lower().split()
            for document in documents
        ]

        self.bm25 = BM25Okapi(
            tokenized_documents
        )

        self.path.mkdir(
            parents=True,
            exist_ok=True
        )

        with open(
            self.path / "bm25.pkl",
            "wb"
        ) as file:

            pickle.dump(
                self.documents,
                file
            )

    def load(self):

        file_path = self.path / "bm25.pkl"

        if not file_path.exists():

            raise FileNotFoundError(
                f"BM25 index not found at: "
                f"{file_path}"
            )

        with open(
            file_path,
            "rb"
        ) as file:

            self.documents = pickle.load(
                file
            )

        tokenized_documents = [
            document.page_content.lower().split()
            for document in self.documents
        ]

        self.bm25 = BM25Okapi(
            tokenized_documents
        )

        return self

    def search(
        self,
        query,
        k=4
    ):

        if self.bm25 is None:

            return []

        scores = self.bm25.get_scores(
            query.lower().split()
        )

        ranked = sorted(
            zip(
                scores,
                self.documents
            ),
            key=lambda item: item[0],
            reverse=True
        )

        return [
            document
            for _, document
            in ranked[:k]
        ]
