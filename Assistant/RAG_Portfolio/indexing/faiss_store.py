from pathlib import Path

from langchain_community.vectorstores import FAISS


class FAISSStore:

    def __init__(
        self,
        embedding_model,
        index_path
    ):

        self.embedding_model = (
            embedding_model.get_model()
        )

        self.index_path = Path(index_path)

    def exists(self):

        return (
            self.index_path.exists()
            and
            (self.index_path / "index.faiss").exists()
            and
            (self.index_path / "index.pkl").exists()
        )

    def build(self, documents):

        if not documents:

            raise ValueError(
                "Cannot build FAISS index "
                "from empty documents."
            )

        self.index_path.mkdir(
            parents=True,
            exist_ok=True
        )

        vectorstore = FAISS.from_documents(
            documents,
            self.embedding_model
        )

        vectorstore.save_local(
            str(self.index_path)
        )

        return vectorstore

    def load(self):

        if not self.exists():

            raise FileNotFoundError(
                f"FAISS index not found at: "
                f"{self.index_path}"
            )

        return FAISS.load_local(
            str(self.index_path),
            self.embedding_model,
            allow_dangerous_deserialization=True
        )