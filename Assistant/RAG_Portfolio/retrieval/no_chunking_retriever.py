class NoChunkingRetriever:
    """
    Direct document retriever operating over full-document vector embeddings.
    Retrieves top-k whole documents without chunk boundary fragmentation.
    """

    def __init__(
        self,
        vectorstore,
        k=5
    ):
        self.vectorstore = vectorstore
        self.k = k

    def retrieve(
        self,
        query: str
    ):
        """
        Executes vector similarity search against the direct full-document index.
        """
        return self.vectorstore.similarity_search(
            query,
            k=self.k
        )
