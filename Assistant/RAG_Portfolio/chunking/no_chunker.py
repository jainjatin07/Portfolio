from typing import List
from langchain_core.documents import Document


class NoChunker:
    """
    No-Chunking Strategy (Direct Document Embedding):
    Keeps loaded documents intact as complete single units without splitting text into smaller chunks.
    Preserves global context and document boundaries.
    """

    def __init__(self):
        pass

    def split_documents(self, documents: List[Document]) -> List[Document]:
        """
        Processes documents without splitting them into chunks.
        Appends chunking metadata for downstream tracking.
        """
        processed_documents = []

        for index, doc in enumerate(documents):
            # Create a shallow copy of metadata to avoid mutating original source unintentionally
            metadata = dict(doc.metadata) if doc.metadata else {}
            metadata["chunk_id"] = 0
            metadata["chunking_strategy"] = "no_chunking"
            metadata["is_chunked"] = False
            metadata["doc_index"] = index

            no_chunk_doc = Document(
                page_content=doc.page_content,
                metadata=metadata
            )
            processed_documents.append(no_chunk_doc)

        return processed_documents
