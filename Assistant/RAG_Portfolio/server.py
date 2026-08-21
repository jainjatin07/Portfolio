import json
import time

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from agent import (
    app as rag_app,
    llm,
    retrieval_node,
)


api = FastAPI(
    title="Jatin Jain Portfolio AI Assistant",
    version="1.0.0"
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
async def chat(req: ChatRequest):

    message = req.message.strip()

    if not message:

        return {
            "reply": "Please provide a message.",
            "response": "Please provide a message.",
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

        strategy = result.get(
            "strategy",
            "hybrid"
        )
    except Exception as error:
        print(f"Chat execution error: {error}")
        reply = (
            "I'm currently unable to access the portfolio backend. "
            "Please check the server configuration and API keys."
        )
        strategy = "fallback"

    elapsed = time.perf_counter() - start

    print(
        f"\nTotal request: {elapsed:.2f}s"
    )

    return {
        "reply": reply,
        "response": reply,
        "strategy": strategy,
    }


@api.post("/api/chat/stream")
async def chat_stream(
    req: ChatRequest
):

    message = req.message.strip()

    if not message:

        async def empty():

            yield (
                "data: "
                + json.dumps({
                    "type": "error",
                    "content":
                    "Please provide a message."
                })
                + "\n\n"
            )

            yield "data: [DONE]\n\n"

        return StreamingResponse(
            empty(),
            media_type="text/event-stream"
        )

    async def generate():

        start = time.perf_counter()

        state = {
            "messages": [
                ("user", message)
            ],
            "strategy": "",
            "retrieved_context": "",
        }

        retrieved = retrieval_node(
            state
        )

        context = retrieved[
            "retrieved_context"
        ]

        strategy = retrieved[
            "strategy"
        ]

        yield (
            "data: "
            + json.dumps({
                "type": "metadata",
                "strategy": strategy
            })
            + "\n\n"
        )

        if not context:

            yield (
                "data: "
                + json.dumps({
                    "type": "token",
                    "content":
                    "I couldn't find that "
                    "information in Jatin's "
                    "portfolio."
                })
                + "\n\n"
            )

            yield "data: [DONE]\n\n"

            return

        prompt = f"""
You are Jatin Jain's Personal Portfolio Assistant.

Your ONLY source of truth is the portfolio context.

Use ONLY explicitly supported facts.

Do not:
- invent information
- guess
- infer
- calculate missing values
- add opinions
- add unsupported praise
- create URLs
- add information not asked for

Preserve exact names, dates, marks, percentages,
CGPA, SGPA, projects, technologies and institutions.

Do not describe anything as strong, excellent,
best, highest, impressive, notable, or confirmed
unless the context explicitly says so.

If the answer is unavailable, say:

"I couldn't find that information in Jatin's portfolio."

If documents conflict, explicitly state that.

Keep the answer concise.

PORTFOLIO CONTEXT:
------------------
{context}
------------------

USER QUESTION:
{message}

ANSWER:
"""

        try:

            async for chunk in llm.astream(
                prompt
            ):

                content = getattr(
                    chunk,
                    "content",
                    ""
                )

                if not content:
                    continue

                yield (
                    "data: "
                    + json.dumps({
                        "type": "token",
                        "content": content
                    })
                    + "\n\n"
                )

        except Exception as error:

            yield (
                "data: "
                + json.dumps({
                    "type": "error",
                    "content": str(error)
                })
                + "\n\n"
            )

            return

        elapsed = time.perf_counter() - start

        yield (
            "data: "
            + json.dumps({
                "type": "done",
                "latency": round(
                    elapsed,
                    3
                )
            })
            + "\n\n"
        )

        yield "data: [DONE]\n\n"

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@api.get("/")
async def root():

    return {
        "status": "ok",
        "message":
        "Jatin Jain Portfolio "
        "AI Assistant is running",
    }


if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        "server:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
    )