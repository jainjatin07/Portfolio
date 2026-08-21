import time

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from agent import app as rag_app


api = FastAPI(
    title="Jatin Jain Portfolio AI Assistant",
    version="2.0.0"
)

app = api


api.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):

    message: str

    thread_id: str = "portfolio-chat"


@api.post("/api/chat")
async def chat(
    req: ChatRequest
):

    message = req.message.strip()

    if not message:

        return {
            "reply": "Please provide a message.",
            "response": "Please provide a message.",
        }

    start = time.perf_counter()

    config = {
        "configurable": {
            "thread_id": req.thread_id
        }
    }

    try:
        result = await rag_app.ainvoke(
            {
                "messages": [
                    ("user", message)
                ]
            },
            config=config
        )

        reply = (
            result["messages"][-1]
            .content
        )
    except Exception as error:
        print(f"Chat execution error: {error}")
        reply = (
            "I'm currently unable to access the portfolio backend. "
            "Please check the server configuration and API keys."
        )

    elapsed = time.perf_counter() - start

    print(
        f"\nTotal request: "
        f"{elapsed:.2f}s"
    )

    return {
        "reply": reply,
        "response": reply,
    }


@api.get("/")
async def root():

    return {
        "status": "ok",
        "message":
        "Jatin Jain Portfolio "
        "AI Assistant is running"
    }


if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        "server:app",
        host="0.0.0.0",
        port=8000,
        reload=False
    )