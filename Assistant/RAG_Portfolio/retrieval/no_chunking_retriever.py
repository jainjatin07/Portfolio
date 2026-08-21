from config import TOP_K


class NoChunkingRetriever:

    def __init__(
        self,
        vectorstore,
        k=TOP_K
    ):

        self.vectorstore = vectorstore
        self.k = k

    def retrieve(self, query):

        return self.vectorstore.similarity_search(
            query,
            k=self.k
        )
