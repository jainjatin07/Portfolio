from ingestion.loader import PortfolioLoader
from embeddings.embedding_model import EmbeddingModel
from indexing.faiss_store import FAISSStore

from config import VECTORSTORE_PATH


print("\n==============================================")
print("Building Whole-Document Portfolio Index")
print("==============================================")


loader = PortfolioLoader()

documents = loader.load_documents()

print(
    f"Loaded documents/pages: "
    f"{len(documents)}"
)


embedding = EmbeddingModel()


store = FAISSStore(
    embedding,
    VECTORSTORE_PATH
)


store.build(
    documents
)


print("\n==============================================")
print("WHOLE-DOCUMENT INDEX BUILT SUCCESSFULLY")
print("==============================================")
