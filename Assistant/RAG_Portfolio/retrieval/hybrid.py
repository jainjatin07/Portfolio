from config import HYBRID_TOP_K


class HybridRetriever:

    def __init__(
        self,
        vectorstore,
        bm25_store
    ):

        self.vectorstore = vectorstore

        self.bm25_store = bm25_store

    def retrieve(self, query):

        dense_documents = (
            self.vectorstore.similarity_search(
                query,
                k=HYBRID_TOP_K
            )
        )

        sparse_documents = (
            self.bm25_store.search(
                query,
                k=HYBRID_TOP_K
            )
        )

        results = []

        seen = set()

        for document in (
            dense_documents +
            sparse_documents
        ):

            content = (
                document.page_content
                .strip()
            )

            if not content:
                continue

            key = content[:500]

            if key in seen:
                continue

            seen.add(key)

            results.append(document)

            if len(results) >= HYBRID_TOP_K:

                break

        return results
