from dotenv import load_dotenv

load_dotenv()

DATA_PATH = "data"

VECTORSTORE_PATH = "vectorstore"
NO_CHUNKING_VECTORSTORE_PATH = "vectorstore_no_chunking"
BM25_PATH = "bm25_store"

MISTRAL_EMBEDDING_MODEL = "mistral-embed"
MISTRAL_MODEL = "codestral-2508"

TEMPERATURE = 0.0

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150

CHUNK_TOP_K = 4
WHOLE_DOC_TOP_K = 1
HYBRID_TOP_K = 4

MAX_CONTEXT_CHARS = 10000

SUPPORTED_FILES = [
    ".pdf",
    ".txt",
    ".docx"
]