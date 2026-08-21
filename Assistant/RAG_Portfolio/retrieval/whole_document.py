from config import WHOLE_DOC_TOP_K


class WholeDocumentRetriever:

    def __init__(self, vectorstore):

        self.vectorstore = vectorstore

    def retrieve(self, query):

        return self.vectorstore.similarity_search(
            query,
            k=WHOLE_DOC_TOP_K
        )
