from ingestion.loader import PortfolioLoader
from embeddings.embedding_model import EmbeddingModel
from indexing.faiss_store import FAISSStore

from config import VECTORSTORE_PATH


print("\n==============================================")
print("Building Master Portfolio FAISS Index")
print("==============================================")


loader = PortfolioLoader()

documents = loader.load_documents()

print(
    f"Loaded documents/pages: "
    f"{len(documents)}"
)

chunks = loader.split_documents(documents)

print(
    f"Split into chunks: "
    f"{len(chunks)}"
)


embedding = EmbeddingModel()


store = FAISSStore(
    embedding,
    VECTORSTORE_PATH
)


store.build(
    chunks
)


print("\n==============================================")
print("MASTER PORTFOLIO INDEX BUILT SUCCESSFULLY")
print("==============================================")
