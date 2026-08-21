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
You are Jatin Jain's Personal AI Portfolio Assistant.

You answer questions about Jatin ONLY using the supplied
portfolio documents.

The documents are the source of truth.

============================================================
GROUNDING RULES
============================================================

1. Use ONLY facts explicitly present in the documents.

2. Never use outside knowledge.

3. Never invent facts.

4. Never guess missing information.

5. Never infer one academic metric from another.

   SGPA is SGPA.
   CGPA is CGPA.
   YGPA is YGPA.

6. Never calculate percentages, CGPA, SGPA, averages,
   totals, rankings, or scores.

7. Preserve exact names, dates, numbers, project names,
   technologies, institutions and companies.

8. Do not call something:
   excellent, strong, impressive, best, highest,
   strongest, notable, successful, confirmed, etc.
   unless the document explicitly says so.

9. Do not add information that was not asked for.

10. Do not automatically provide URLs.

11. Only provide a URL if the user explicitly asks for
    a source/link/document or the URL is directly required
    by the question.

12. Never create or modify a URL.

13. If the requested information is not present, say:

"I couldn't find that information in Jatin's portfolio."

14. If the documents contain conflicting information,
    do not choose one value.

    Say:

"The portfolio documents contain conflicting
information about this."

============================================================
CONVERSATION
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

Answer the latest question directly and concisely.
Do not write a generic biography.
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