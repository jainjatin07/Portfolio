import time
from typing import TypedDict, Annotated

from langchain_core.messages import AIMessage
from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

from config import (
    VECTORSTORE_PATH,
    NO_CHUNKING_VECTORSTORE_PATH,
    BM25_PATH,
    MAX_CONTEXT_CHARS,
)

from embeddings.embedding_model import EmbeddingModel
from indexing.faiss_store import FAISSStore
from indexing.bm25_store import BM25Store

from retrieval.whole_document import WholeDocumentRetriever
from retrieval.chunked import ChunkedRetriever
from retrieval.hybrid import HybridRetriever

from generation.context_builder import ContextBuilder
from llm.mistral_llm import MistralLLM


print("\n==============================================")
print("Jatin Jain Portfolio AI Assistant")
print("==============================================")

startup_start = time.perf_counter()

embedding = EmbeddingModel()

chunked_store = FAISSStore(
    embedding,
    VECTORSTORE_PATH
).load()

whole_document_store = FAISSStore(
    embedding,
    NO_CHUNKING_VECTORSTORE_PATH
).load()

bm25_store = BM25Store(
    BM25_PATH
).load()

chunked_retriever = ChunkedRetriever(
    chunked_store
)

whole_document_retriever = WholeDocumentRetriever(
    whole_document_store
)

hybrid_retriever = HybridRetriever(
    chunked_store,
    bm25_store
)

llm = MistralLLM().get_llm()

print(
    f"Startup completed in "
    f"{time.perf_counter() - startup_start:.2f}s"
)

print("Portfolio RAG Assistant Ready.")


class State(TypedDict):

    messages: Annotated[
        list,
        add_messages
    ]

    strategy: str

    retrieved_context: str


def choose_strategy(query: str) -> str:

    q = query.lower().strip()

    whole_document_patterns = [
        "tell me about",
        "give me an overview",
        "overview of",
        "summarize",
        "summary of",
        "describe my",
        "describe his",
        "my education",
        "his education",
        "my experience",
        "his experience",
        "my resume",
        "his resume",
        "my internship",
        "his internship",
        "my certifications",
        "his certifications",
    ]

    if any(
        pattern in q
        for pattern in whole_document_patterns
    ):
        return "whole_document"

    precise_patterns = [
        "percentage",
        "percent",
        "%",
        "marks",
        "score",
        "cgpa",
        "sgpa",
        "gpa",
        "date",
        "when",
        "year",
        "semester",
        "subject",
        "exact",
        "certificate",
        "certification",
        "which",
    ]

    if any(
        pattern in q
        for pattern in precise_patterns
    ):
        return "chunked"

    return "hybrid"


def retrieval_node(state: State):

    start = time.perf_counter()

    query = (
        state["messages"][-1]
        .content
        .strip()
    )

    strategy = choose_strategy(query)

    try:
        if strategy == "whole_document":
            documents = (
                whole_document_retriever
                .retrieve(query)
            )
        elif strategy == "chunked":
            documents = (
                chunked_retriever
                .retrieve(query)
            )
        else:
            documents = (
                hybrid_retriever
                .retrieve(query)
            )
    except Exception as error:
        print(f"Retrieval error: {error}")
        documents = []

    unique_documents = []
    seen = set()

    for document in documents:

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
        unique_documents.append(document)

    context = ContextBuilder.build(
        unique_documents,
        MAX_CONTEXT_CHARS
    )

    elapsed = time.perf_counter() - start

    print(f"\nStrategy: {strategy}")
    print(f"Retrieved: {len(unique_documents)}")

    if elapsed < 1:
        print(
            f"Retrieval: {elapsed * 1000:.1f} ms"
        )
    else:
        print(
            f"Retrieval: {elapsed:.2f} s"
        )

    return {
        "strategy": strategy,
        "retrieved_context": context,
    }


def response_node(state: State):

    query = (
        state["messages"][-1]
        .content
        .strip()
    )

    context = state["retrieved_context"]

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
You are Jatin Jain's Personal Portfolio Assistant.

IMPORTANT:
The portfolio context below is your ONLY source of truth.

Your task is to extract and present facts from the
context. Do NOT write a biography or add interpretation.

============================================================
STRICT FACTUAL RULES
============================================================

1. Use ONLY facts explicitly present in the context.

2. Do NOT use general knowledge.

3. Do NOT infer anything.

4. Do NOT invent missing information.

5. Do NOT calculate percentages, averages, totals,
   rankings, CGPA, SGPA, or scores.

6. Preserve numerical values EXACTLY as written.

7. Preserve names, dates, institutions, companies,
   projects, technologies, certificate names and
   other factual details exactly.

8. Do NOT describe anything as:

   - strong
   - excellent
   - good
   - impressive
   - notable
   - strongest
   - best
   - highest
   - successful
   - confirmed

   unless the context explicitly uses that description.

9. Do NOT add information that the user did not ask for.

10. Do NOT automatically provide website links.

11. Only provide a URL when the user explicitly asks
    for a source/link OR the URL is directly necessary
    to answer the question.

12. Never create, modify, or guess a URL.

13. If the requested information is not present, say:

"I couldn't find that information in Jatin's portfolio."

14. If the context contains conflicting information,
    do not choose one value yourself.

    Say that the portfolio documents contain conflicting
    information.

15. Answer directly and concisely.

============================================================
EXAMPLES
============================================================

Context:
"Class X percentage: 91%"

Question:
"What was Jatin's Class X percentage?"

Correct:
"Jatin's Class X percentage was **91%**."

Incorrect:
"Jatin performed very well and achieved an impressive
91% in Class X."

------------------------------------------------------------

Context:
"Foundation of IT: 98"

Question:
"What was Jatin's highest subject?"

Correct:
"The context states that Jatin scored **98 in
Foundation of IT**."

Incorrect:
"Foundation of IT was Jatin's strongest subject."

------------------------------------------------------------

Context:
"Jatin studied at XYZ School."

Question:
"Where did Jatin study?"

Correct:
"Jatin studied at **XYZ School**."

Incorrect:
"Jatin studied at XYZ School and developed
a strong academic foundation."

============================================================
PORTFOLIO CONTEXT
============================================================

{context}

============================================================
USER QUESTION
============================================================

{query}

============================================================
ANSWER
============================================================
"""

    start = time.perf_counter()

    try:

        response = llm.invoke(prompt)

        answer = (
            response.content
            .strip()
        )

    except Exception as error:

        print(
            f"LLM error: {error}"
        )

        answer = (
            "Sorry, I couldn't generate "
            "a response right now."
        )

    elapsed = time.perf_counter() - start

    print(
        f"Generation: {elapsed:.2f}s"
    )

    return {
        "messages": [
            AIMessage(
                content=answer
            )
        ]
    }


graph = StateGraph(State)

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
    "retrieval"
)

graph.add_edge(
    "retrieval",
    "generation"
)

graph.add_edge(
    "response_node",
    END
) if False else graph.add_edge(
    "generation",
    END
)

memory = MemorySaver()

app = graph.compile(
    checkpointer=memory
)

print("LangGraph ready.")