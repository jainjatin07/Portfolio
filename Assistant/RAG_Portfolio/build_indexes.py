from ingestion.loader import PortfolioLoader
from embeddings.embedding_model import EmbeddingModel

from indexing.faiss_store import FAISSStore
from indexing.bm25_store import BM25Store

from config import (
    VECTORSTORE_PATH,
    NO_CHUNKING_VECTORSTORE_PATH,
    BM25_PATH
)


print("\n==============================================")
print("Building Portfolio Indexes")
print("==============================================")


# ============================================================
# LOAD
# ============================================================

loader = PortfolioLoader()

documents = loader.load_documents()

print(
    f"Loaded documents/pages: "
    f"{len(documents)}"
)


# ============================================================
# CHUNK
# ============================================================

chunks = loader.split_documents(
    documents
)

print(
    f"Created chunks: "
    f"{len(chunks)}"
)


# ============================================================
# EMBEDDINGS
# ============================================================

embedding = EmbeddingModel()


# ============================================================
# CHUNKED FAISS
# ============================================================

print(
    "\nBuilding chunked FAISS..."
)

FAISSStore(
    embedding,
    VECTORSTORE_PATH
).build(
    chunks
)


# ============================================================
# WHOLE DOCUMENT FAISS
# ============================================================

print(
    "Building whole-document FAISS..."
)

FAISSStore(
    embedding,
    NO_CHUNKING_VECTORSTORE_PATH
).build(
    documents
)


# ============================================================
# BM25
# ============================================================

print(
    "Building BM25..."
)

BM25Store(
    BM25_PATH
).build(
    chunks
)


print("\n==============================================")
print("ALL INDEXES BUILT SUCCESSFULLY")
print("==============================================")
