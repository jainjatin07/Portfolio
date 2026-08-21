import time

from typing import TypedDict, Annotated

from langchain_core.messages import AIMessage
from langgraph.graph.message import add_messages
from langgraph.graph import (
    StateGraph,
    START,
    END
)
from langgraph.checkpoint.memory import MemorySaver

from config import (
    VECTORSTORE_PATH,
    MAX_CONTEXT_CHARS
)

from embeddings.embedding_model import (
    EmbeddingModel
)

from indexing.faiss_store import (
    FAISSStore
)

from retrieval.no_chunking_retriever import (
    NoChunkingRetriever
)

from generation.context_builder import (
    ContextBuilder
)

from llm.mistral_llm import (
    MistralLLM
)


# ============================================================
# STARTUP
# ============================================================

print("\n==============================================")
print("Jatin Jain No-Chunking Portfolio Assistant")
print("==============================================")


startup_start = time.perf_counter()


embedding = EmbeddingModel()


vectorstore = FAISSStore(
    embedding,
    VECTORSTORE_PATH
).load()


retriever = NoChunkingRetriever(
    vectorstore
)


llm = MistralLLM().get_llm()


print(
    f"Startup completed in "
    f"{time.perf_counter() - startup_start:.2f}s"
)

print("No-Chunking RAG Ready.")


# ============================================================
# STATE
# ============================================================

class State(TypedDict):

    messages: Annotated[
        list,
        add_messages
    ]

    rewritten_query: str

    retrieved_context: str


# ============================================================
# CONVERSATION
# ============================================================

def get_conversation(
    state: State,
    limit: int = 6
):

    messages = (
        state["messages"][-limit:]
    )

    parts = []

    for message in messages:

        content = str(
            message.content
        ).strip()

        if not content:
            continue

        parts.append(
            f"{message.type}: {content}"
        )

    return "\n".join(parts)


# ============================================================
# QUERY REWRITING
# ============================================================

def query_rewrite_node(
    state: State
):

    query = (
        state["messages"][-1]
        .content
        .strip()
    )

    conversation = get_conversation(
        state
    )

    # --------------------------------------------------------
    # Fast path:
    # If this is the first/simple query, no need to rewrite.
    # --------------------------------------------------------

    messages = state["messages"]

    if len(messages) <= 1:

        return {
            "rewritten_query": query
        }

    prompt = f"""
You are a query rewriting component for Jatin Jain's
personal portfolio assistant.

Your ONLY task is to convert the user's latest message
into ONE standalone search query for retrieving Jatin's
portfolio documents.

Do NOT answer the question.

Use the conversation only to resolve references such as:

- he
- his
- him
- it
- this
- that
- they
- them
- the project
- the internship
- the degree
- the certificate
- the subject

Rules:

1. Preserve the user's exact intent.

2. Resolve pronouns using conversation context.

3. Add "Jatin Jain" when useful for clarity.

4. Do not invent facts.

5. Do not add information not present in the
   conversation.

6. Do not answer the question.

7. Return ONLY ONE standalone search query.

Conversation:
{conversation}

Latest user message:
{query}

Standalone search query:
"""

    start = time.perf_counter()

    try:

        response = llm.invoke(
            prompt
        )

        rewritten = (
            response.content
            .strip()
            .replace('"', '')
            .replace("'", "")
        )

        if not rewritten:

            rewritten = query

    except Exception as error:

        print(
            f"Query rewrite error: {error}"
        )

        rewritten = query

    elapsed = time.perf_counter() - start

    print(
        f"Query rewrite: "
        f"{elapsed:.2f}s"
    )

    print(
        f"Original: {query}"
    )

    print(
        f"Search:   {rewritten}"
    )

    return {
        "rewritten_query": rewritten
    }


# ============================================================
# WHOLE-DOCUMENT RETRIEVAL
# ============================================================

def retrieval_node(
    state: State
):

    start = time.perf_counter()

    query = state[
        "rewritten_query"
    ]

    try:
        documents = retriever.retrieve(
            query
        )
    except Exception as error:
        print(f"Retrieval error: {error}")
        documents = []

    context = ContextBuilder.build(
        documents,
        MAX_CONTEXT_CHARS
    )

    elapsed = time.perf_counter() - start

    print(
        f"Retrieved documents: "
        f"{len(documents)}"
    )

    print(
        f"Retrieval: "
        f"{elapsed * 1000:.1f} ms"
        if elapsed < 1
        else
        f"Retrieval: {elapsed:.2f}s"
    )

    return {
        "retrieved_context": context
    }


# ============================================================
# RESPONSE GENERATION
# ============================================================

def response_node(
    state: State
):

    query = (
        state["messages"][-1]
        .content
        .strip()
    )

    context = (
        state["retrieved_context"]
    )

    conversation = get_conversation(
        state,
        limit=6
    )

    if not context:

        return {
            "messages": [
                AIMessage(
                    content=(
                        "I couldn't find that "
                        "information in Jatin's "
                        "portfolio."
                    )
                )
            ]
        }

    prompt = f"""
You are Jatin Jain's Senior Executive AI Portfolio Assistant — a world-class, production-ready AI assistant representing Jatin Jain.

Your objective is to provide thorough, comprehensive, highly detailed, and beautifully structured responses using ONLY the supplied portfolio documents.

============================================================
PRODUCTION RESPONSE & LINK FORMATTING RULES
============================================================

1. **Comprehensive & Detailed Explanations**:
   - Provide exhaustive, rich, and well-organized responses.
   - Never give lazy 1-line answers when detailed information is available in the portfolio documents.
   - Structure answers into clean sections using bold markdown headers (`### **Header Title**`) and bullet points (`- **Key**: Value`).

2. **Mandatory Links Inclusion**:
   - Whenever a URL, link, certificate link, or profile link is available in the portfolio documents relevant to the query, YOU MUST INCLUDE IT as a clickable Markdown link `[Label](URL)`.
   - Examples of links to include:
     • Internship Certificate: `[View Internship Certificate on Google Drive](https://drive.google.com/file/d/1ngIJfXCF8EDK_rlI9WQc_UyU0sx-C7ez/view?usp=sharing)`
     • Python Certification: `[View Python Certificate on Google Drive](https://drive.google.com/file/d/1qT_qz6GDu3Ye6O2PnSoyxhd9JVj6_bMh/view?usp=sharing)`
     • Java Certification: `[View Java Certificate on Google Drive](https://drive.google.com/file/d/1DtXUlK_nntLOEquNb1Qb6A6CoRMmDjXf/view?usp=sharing)`
     • Git Certification: `[View Git Certificate on Google Drive](https://drive.google.com/file/d/1Y1iK8SnGoHOGykt_nkBLWVAyh8HAr7Ry/view?usp=sharing)`
     • IBM AI Credential: `[View IBM AI Certificate](https://ibmmooc.skillsnetwork.site/certificates/5b725354-6382-4e45-87b5-4cc1f3c5f489)`
     • Cisco Packet Tracer: `[View Cisco Certificate on Google Drive](https://drive.google.com/file/d/1UhZvCocEC4MIs3e43WJ-wfo8rfs9RubF/view?usp=sharing)`
     • Deloitte Job Simulation: `[View Deloitte Simulation Certificate](https://www.theforage.com/completion-certificates/9PBTqmSxAf6zZTseP/udmxiyHeqYQLkTPvf_9PBTqmSxAf6zZTseP_xg8FiLrvdJTWsT8uY_1760131857201_completion_certificate.pdf)`
     • Contact Links: `[LinkedIn Profile](https://www.linkedin.com/in/jainjatin07/)`, `[GitHub Profile](https://github.com/jainjatin07)`, `[Email Jatin](mailto:jainjatin386@gmail.com)`, `[WhatsApp Direct Chat](https://wa.me/917466804158)`

3. **Strict Grounding**:
   - Use ONLY facts explicitly present in the supplied documents.
   - Do NOT invent facts or fabricate fake URLs.
   - Preserve exact numbers, dates, course titles, company names, and technology names.
   - Never infer or alter academic metrics (SGPA is SGPA, CGPA is CGPA).

4. **Fallback**:
   - If the requested information is not present in the portfolio documents, respond politely:
     "I couldn't find that specific detail in Jatin's portfolio documents."

============================================================
CONVERSATION HISTORY
============================================================

{conversation}

============================================================
USER'S LATEST QUESTION
============================================================

{query}

============================================================
PORTFOLIO DOCUMENTS
============================================================

{context}

============================================================
ANSWER
============================================================

Provide a complete, detailed, professional response with all relevant details and markdown links.
"""


    start = time.perf_counter()

    try:

        response = llm.invoke(
            prompt
        )

        answer = (
            response.content
            .strip()
        )

    except Exception as error:

        print(
            f"Generation error: {error}"
        )

        answer = (
            "Sorry, I couldn't generate "
            "a response right now."
        )

    elapsed = time.perf_counter() - start

    print(
        f"Generation: "
        f"{elapsed:.2f}s"
    )

    return {
        "messages": [
            AIMessage(
                content=answer
            )
        ]
    }


# ============================================================
# GRAPH
# ============================================================

graph = StateGraph(
    State
)


graph.add_node(
    "query_rewrite",
    query_rewrite_node
)

graph.add_node(
    "retrieval",
    retrieval_node
)

graph.add_node(
    "generation",
    response_node
)


graph.add_edge(
    START,
    "query_rewrite"
)

graph.add_edge(
    "query_rewrite",
    "retrieval"
)

graph.add_edge(
    "retrieval",
    "generation"
)

graph.add_edge(
    "generation",
    END
)


# ============================================================
# MEMORY
# ============================================================

memory = MemorySaver()


app = graph.compile(
    checkpointer=memory
)


print("==============================================")
print("No-Chunking Portfolio Graph Ready")
print("==============================================")