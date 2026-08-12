import argparse
from config import (
    DATA_PATH,
    NO_CHUNKING_VECTORSTORE_PATH,
)

from ingestion.loader import DocumentLoader
from ingestion.cleaner import DocumentCleaner
from ingestion.metadata import MetadataBuilder

from chunking.no_chunker import NoChunker
from embeddings.embedding_model import EmbeddingModel
from indexing.faiss_store import FAISSStore


# =====================================================
# DOCUMENT LOADING
# =====================================================

def build_documents():
    print("\nLoading Documents...")
    loader = DocumentLoader(DATA_PATH)
    documents = loader.load()

    print(f"Loaded {len(documents)} raw document pages/files.")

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
# NO CHUNKING PROCESSOR
# =====================================================

def process_no_chunking(documents):
    print("\nApplying No-Chunking Strategy (Direct Document Embedding)...")
    chunker = NoChunker()
    docs = chunker.split_documents(documents)

    docs = [
        doc for doc in docs
        if doc.page_content.strip()
    ]

    print(f"Prepared {len(docs)} full documents for direct embedding.")
    return docs


# =====================================================
# NO-CHUNKING FAISS BUILDER
# =====================================================

def build_no_chunking_faiss(documents, force=True):
    print(f"\nBuilding Direct Full-Document FAISS Index at '{NO_CHUNKING_VECTORSTORE_PATH}'...")

    embedding_model = EmbeddingModel()

    faiss_store = FAISSStore(
        embedding_model=embedding_model,
        index_path=NO_CHUNKING_VECTORSTORE_PATH,
    )

    if not force and faiss_store.exists():
        print("Existing No-Chunking FAISS Index Found.")
        print("Loading Existing Index...")
        return faiss_store.load()

    print("Generating Direct Full-Document Embeddings...")
    vectorstore = faiss_store.build(documents)
    print("No-Chunking Direct FAISS Index Created Successfully.")
    return vectorstore


# =====================================================
# MAIN
# =====================================================

def main():
    parser = argparse.ArgumentParser(description="Build Direct No-Chunking RAG Index")
    parser.add_argument("--force", action="store_true", default=True, help="Force rebuild index")
    args = parser.parse_args()

    print("\n" + "=" * 80)
    print("PORTFOLIO DIRECT NO-CHUNKING RAG INDEX BUILDER")
    print("=" * 80)

    # 1. Load + Clean
    documents = build_documents()
    if not documents:
        print("\n❌ No valid documents found.")
        return

    # 2. No-Chunking pass
    full_docs = process_no_chunking(documents)
    if not full_docs:
        print("\n❌ No valid direct documents to index.")
        return

    # 3. Build FAISS vectorstore for full documents
    build_no_chunking_faiss(full_docs, force=args.force)

    print("\n" + "=" * 80)
    print("[OK] Direct No-Chunking Indexing Completed Successfully")
    print("=" * 80)


if __name__ == "__main__":
    main()
