from config import CHUNK_TOP_K


class ChunkedRetriever:

    def __init__(self, vectorstore):

        self.vectorstore = vectorstore

    def retrieve(self, query):

        return self.vectorstore.similarity_search(
            query,
            k=CHUNK_TOP_K
        )
