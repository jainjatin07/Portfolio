import os
import sys

# Ensure current directory is in python search path
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from typing import Optional
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from agent import app as hybrid_graph_app

# Lazy loader for no_chunking_agent
no_chunking_graph_app = None

def get_no_chunking_app():
    global no_chunking_graph_app
    if no_chunking_graph_app is None:
        from no_chunking_agent import app as nc_app
        no_chunking_graph_app = nc_app
    return no_chunking_graph_app


api = FastAPI(title="Jatin Jain Portfolio RAG Assistant API")
app = api  # Alias for uvicorn server:app

# Enable CORS for frontend connection
api.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str
    thread_id: str = "chat-1"
    strategy: Optional[str] = "hybrid"  # Options: "hybrid", "no_chunking"


@api.post("/api/chat")
async def chat(req: ChatRequest):
    user_input = req.message
    if not user_input or not user_input.strip():
        return {
            "reply": "Please provide a message.",
            "response": "Please provide a message.",
            "query_type": "OUT_OF_SCOPE"
        }
    
    config = {
        "configurable": {
            "thread_id": req.thread_id
        }
    }
    
    # Choose strategy: hybrid (default) vs no_chunking
    if req.strategy == "no_chunking":
        selected_app = get_no_chunking_app()
    else:
        selected_app = hybrid_graph_app
    
    result = selected_app.invoke(
        {"messages": [("user", user_input)]},
        config=config
    )
    
    reply = result["messages"][-1].content
    query_type = result.get("query_type", "RAG")
    
    return {
        "reply": reply,
        "response": reply,
        "query_type": query_type,
        "strategy": req.strategy
    }


@api.post("/api/chat/no-chunking")
async def chat_no_chunking(req: ChatRequest):
    req.strategy = "no_chunking"
    return await chat(req)


@api.get("/")
async def root():
    return {"status": "ok", "message": "Jatin Jain Portfolio Assistant API is running"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(api, host="0.0.0.0", port=8000)
