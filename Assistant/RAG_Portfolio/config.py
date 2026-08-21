from dotenv import load_dotenv

load_dotenv()

# ============================================================
# PATHS
# ============================================================

DATA_PATH = "data"

VECTORSTORE_PATH = "vectorstore_no_chunking"


# ============================================================
# MODELS
# ============================================================

MISTRAL_EMBEDDING_MODEL = "mistral-embed"

MISTRAL_MODEL = "codestral-2508"

TEMPERATURE = 0.0


# ============================================================
# RETRIEVAL
# ============================================================

# Retrieve top 10 most relevant chunks for full detail.
TOP_K = 10


# ============================================================
# CHUNKING
# ============================================================

CHUNK_SIZE = 1500

CHUNK_OVERLAP = 250


# ============================================================
# CONTEXT
# ============================================================

# Rich context window for comprehensive detailed responses.
MAX_CONTEXT_CHARS = 30000


# ============================================================
# SUPPORTED FILES
# ============================================================

SUPPORTED_FILES = [
    ".pdf",
    ".txt",
    ".docx"
]