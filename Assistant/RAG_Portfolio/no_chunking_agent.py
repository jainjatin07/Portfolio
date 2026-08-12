from typing import TypedDict, Annotated
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.messages import AIMessage
from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph, START, END

from speech import speech_to_text
from config import NO_CHUNKING_VECTORSTORE_PATH, NO_CHUNKING_TOP_K
from embeddings.embedding_model import EmbeddingModel
from indexing.faiss_store import FAISSStore
from retrieval.no_chunking_retriever import NoChunkingRetriever
from generation.context_builder import ContextBuilder
from llm.mistral_llm import MistralLLM


# =====================================================
# Load No-Chunking RAG Pipeline
# =====================================================

print("\nLoading Direct No-Chunking Retrieval Pipeline...")

embedding = EmbeddingModel()
faiss_store = FAISSStore(
    embedding_model=embedding,
    index_path=NO_CHUNKING_VECTORSTORE_PATH
).load()

no_chunking_retriever = NoChunkingRetriever(
    vectorstore=faiss_store,
    k=NO_CHUNKING_TOP_K
)

print("No-Chunking Direct Retriever Ready.")

# =====================================================
# LLM Initialization
# =====================================================

llm = MistralLLM().get_llm()


# =====================================================
# LangGraph State Definition
# =====================================================

class State(TypedDict):
    query_type: str
    messages: Annotated[list, add_messages]
    retrieved_context: str
    rewritten_query: str


def get_conversation(state: State, limit=6):
    history = state["messages"][-limit:]
    return "\n".join(
        f"{msg.type}: {msg.content}"
        for msg in history
    )


# =====================================================
# Classifier Node
# =====================================================

def classifier_node(state: State):
    conversation = get_conversation(state)
    latest_query = state["messages"][-1].content

    prompt = f"""
You are an intelligent routing classifier for Jatin Jain's personal AI portfolio assistant (No-Chunking RAG System).

The assistant has access to an indexed knowledge base of full documents containing information about Jatin Jain, including his:
- academic history, semester results, GPA / CGPA, education
- subjects, coursework, technical skills, projects, internships
- certifications, achievements, experience, technologies, portfolio details

Your task is to route the LAST user message to exactly one of:
RAG
OUT_OF_SCOPE

Route to RAG whenever the user asks about anything related to Jatin Jain's portfolio, career, skills, projects, or background.
Route to OUT_OF_SCOPE for general off-topic questions.

Conversation:
{conversation}

Latest user message:
{latest_query}

Return EXACTLY one word:
RAG
or
OUT_OF_SCOPE
"""

    response = llm.invoke(prompt)
    label = response.content.strip().upper()

    if label not in ["RAG", "OUT_OF_SCOPE"]:
        label = "OUT_OF_SCOPE"

    print(f"\nRoute: {label}")
    return {"query_type": label}


# =====================================================
# No-Chunking RAG Node
# =====================================================

def no_chunking_rag_node(state: State):
    query = state["messages"][-1].content
    conversation = get_conversation(state)

    rewrite_prompt = f"""
You are an intelligent query rewriting engine for Jatin Jain's direct No-Chunking portfolio RAG assistant.

Your task is to rewrite the LAST user message into a comprehensive, standalone search query optimized for whole-document vector retrieval.

Resolve pronouns (he, his, him, it, this) and expand short phrases into clear search queries.

Do NOT answer the question.
Return ONLY the rewritten search query.

Conversation:
{conversation}

Latest message:
{query}

Standalone Search Query:
"""

    try:
        rewritten = llm.invoke(rewrite_prompt).content.strip().replace('"', '')
    except Exception:
        rewritten = query

    print(f"\nOriginal Query : {query}")
    print(f"Search Query   : {rewritten}")
    print("\nSearching Full Documents (No-Chunking)...")

    # Direct retrieval over whole documents
    documents = no_chunking_retriever.retrieve(rewritten)

    context = ContextBuilder.build(documents)

    return {
        "retrieved_context": context,
        "rewritten_query": rewritten
    }


# =====================================================
# Out-of-Scope Node
# =====================================================

def out_of_scope_node(state: State):
    return {
        "retrieved_context": "OUT_OF_SCOPE"
    }


# =====================================================
# Response Generation Node
# =====================================================

def response_node(state: State):
    query = state["messages"][-1].content
    context = state["retrieved_context"]
    conversation = get_conversation(state)

    if context == "OUT_OF_SCOPE":
        return {
            "messages": [
                AIMessage(
                    content=(
                        "Hello! I’m Jatin Jain’s AI Portfolio Assistant (Direct No-Chunking RAG Mode). "
                        "I’m designed to provide information about Jatin’s professional background, projects, "
                        "skills, experience, and academic background from full portfolio documents."
                    )
                )
            ]
        }

    prompt = f"""You are Jatin Jain's Personal AI Portfolio Assistant using Direct No-Chunking Document Retrieval.

Answer the user's question accurately using ONLY the supplied FULL DOCUMENT CONTEXT.

CRITICAL RESPONSE FORMATTING GUIDELINES:
1. EXECUTIVE SUMMARY: Provide a concise direct answer first.
2. HEADINGS & STRUCTURE: Use clear Markdown headings and clean sections.
3. COMPLETE ACCURACY: Extract details directly from the full document context provided.
4. CLICKABLE MARKDOWN LINKS: Format certificate/document URLs as markdown hyperlinks `[View Document](URL)`.

Conversation:
{conversation}

----------------------------
FULL DOCUMENT CONTEXT (NO-CHUNKING)
----------------------------

{context}

----------------------------

Latest Question:
{query}

Answer:
"""

    response = llm.invoke(prompt)

    return {
        "messages": [
            AIMessage(content=response.content)
        ]
    }


# =====================================================
# Graph Construction & Router
# =====================================================

def router_function(state: State):
    if state["query_type"] == "RAG":
        return "no_chunking_rag_node"
    return "out_of_scope_node"


graph = StateGraph(State)

graph.add_node("classifier_node", classifier_node)
graph.add_node("no_chunking_rag_node", no_chunking_rag_node)
graph.add_node("out_of_scope_node", out_of_scope_node)
graph.add_node("response_node", response_node)

graph.add_edge(START, "classifier_node")

graph.add_conditional_edges(
    "classifier_node",
    router_function,
    {
        "no_chunking_rag_node": "no_chunking_rag_node",
        "out_of_scope_node": "out_of_scope_node",
    }
)

graph.add_edge("no_chunking_rag_node", "response_node")
graph.add_edge("out_of_scope_node", "response_node")
graph.add_edge("response_node", END)

memory = MemorySaver()
app = graph.compile(checkpointer=memory)

print("\n==============================================")
print("Direct No-Chunking RAG Assistant Ready")
print("==============================================")


# =====================================================
# Interactive CLI Loop
# =====================================================

if __name__ == "__main__":
    thread_config = {"configurable": {"thread_id": "no-chunk-chat-1"}}

    while True:
        print("\n--- No-Chunking RAG Assistant ---")
        print("1. Text")
        print("2. Voice")
        print("3. Exit")

        choice = input("\n> ")

        if choice == "1":
            user_input = input("\nYou : ")
        elif choice == "2":
            user_input = speech_to_text()
            print("\nYou :", user_input)
        elif choice == "3":
            break
        else:
            print("Invalid Choice")
            continue

        print("\nThinking...")
        result = app.invoke(
            {"messages": [("user", user_input)]},
            config=thread_config
        )

        print("\nAssistant:\n")
        print(result["messages"][-1].content)
