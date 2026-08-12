import argparse
from config import (
    DATA_PATH,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    VECTORSTORE_PATH,
    NO_CHUNKING_VECTORSTORE_PATH,
    BM25_PATH,
)

from ingestion.loader import DocumentLoader
from ingestion.cleaner import DocumentCleaner
from ingestion.metadata import MetadataBuilder

from chunking.recursive_chunker import RecursiveChunker
from chunking.no_chunker import NoChunker

from embeddings.embedding_model import EmbeddingModel

from indexing.faiss_store import FAISSStore
from indexing.bm25_store import BM25Store


# =====================================================
# DOCUMENT LOADING
# =====================================================

def build_documents():
    print("\nLoading Documents...")
    loader = DocumentLoader(DATA_PATH)
    documents = loader.load()

    print(f"Loaded {len(documents)} documents.")

    processed = []
    print("\nCleaning Documents...")

    for document in documents:
        document.page_content = DocumentCleaner.clean(
            document.page_content
        )

        if not document.page_content.strip():
            continue

        processed.append(
            MetadataBuilder.build(document)
        )

    print(f"Processed {len(processed)} valid documents.")
    return processed


# =====================================================
# CHUNKING
# =====================================================

def build_chunks(documents):
    print("\nChunking Documents (Recursive Splitter)...")

    chunker = RecursiveChunker(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
    )

    chunks = chunker.split_documents(documents)

    chunks = [
        chunk for chunk in chunks
        if chunk.page_content.strip()
    ]

    print(f"Generated {len(chunks)} chunks.")
    return chunks


# =====================================================
# FAISS (CHUNKED)
# =====================================================

def build_faiss(chunks, force=False):
    print("\nBuilding Chunked FAISS Index...")

    embedding_model = EmbeddingModel()

    faiss_store = FAISSStore(
        embedding_model=embedding_model,
        index_path=VECTORSTORE_PATH,
    )

    if not force and faiss_store.exists():
        print("Existing Chunked FAISS Index Found.")
        print("Loading Existing FAISS Index...")
        return faiss_store.load()

    print("Generating Chunk Embeddings...")
    vectorstore = faiss_store.build(chunks)
    print("Chunked FAISS Index Created Successfully.")
    return vectorstore


# =====================================================
# FAISS (NO CHUNKING)
# =====================================================

def build_no_chunking_faiss(documents, force=False):
    print("\nBuilding No-Chunking Direct FAISS Index...")

    chunker = NoChunker()
    no_chunk_docs = chunker.split_documents(documents)
    no_chunk_docs = [doc for doc in no_chunk_docs if doc.page_content.strip()]

    embedding_model = EmbeddingModel()

    faiss_store = FAISSStore(
        embedding_model=embedding_model,
        index_path=NO_CHUNKING_VECTORSTORE_PATH,
    )

    if not force and faiss_store.exists():
        print("Existing No-Chunking FAISS Index Found.")
        return faiss_store.load()

    print("Generating Direct Full-Document Embeddings...")
    vectorstore = faiss_store.build(no_chunk_docs)
    print("No-Chunking FAISS Index Created Successfully.")
    return vectorstore


# =====================================================
# BM25
# =====================================================

def build_bm25(chunks, force=False):
    print("\nBuilding BM25 Index...")

    bm25_store = BM25Store(
        index_path=BM25_PATH
    )

    if not force and bm25_store.exists():
        print("Existing BM25 Index Found.")
        print("Loading Existing BM25 Index...")
        return bm25_store.load()

    bm25 = bm25_store.build(chunks)
    print("BM25 Index Created Successfully.")
    return bm25


# =====================================================
# MAIN
# =====================================================

def main():
    parser = argparse.ArgumentParser(description="Build Portfolio RAG Indexes")
    parser.add_argument(
        "--mode",
        choices=["all", "chunked", "no-chunking"],
        default="all",
        help="Select indexing mode: 'all', 'chunked', or 'no-chunking'"
    )
    args = parser.parse_args()

    print("\n" + "=" * 80)
    print(f"PORTFOLIO RAG INDEX BUILDER (Mode: {args.mode.upper()})")
    print("=" * 80)

    # Load + clean
    documents = build_documents()

    if not documents:
        print("\n❌ No valid documents found.")
        return

    if args.mode in ["all", "chunked"]:
        chunks = build_chunks(documents)
        if chunks:
            build_faiss(chunks, force=True)
            build_bm25(chunks, force=True)

    if args.mode in ["all", "no-chunking"]:
        build_no_chunking_faiss(documents, force=True)

    print("\n" + "=" * 80)
    print("[OK] Indexing Completed Successfully")
    print("=" * 80)


# =====================================================
# ENTRY POINT
# =====================================================

if __name__ == "__main__":
    main()