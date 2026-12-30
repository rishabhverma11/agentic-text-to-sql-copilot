import os
import hmac

from pathlib import Path
from uuid import UUID, uuid4
from threading import RLock
from typing import Literal

from dotenv import load_dotenv

from fastapi import FastAPI, Header, HTTPException, Depends
from pydantic import BaseModel, Field


ROOT = Path(__file__).resolve().parents[1]

load_dotenv(ROOT / ".env")


from agent.graph import graph

from agent.memory import (
    thread_config,
    get_preference,
    save_preference,
    public_result
)


app = FastAPI(title="LedgerAI")

ACCESS_TOKEN = os.environ["LEDGER_APP_TOKEN"]

lock = RLock()


# Request models

class ChatRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=2000
    )

    thread_id: UUID


class PreferenceRequest(BaseModel):

    revenue_basis: Literal[
        "ask",
        "completed_orders",
        "paid_payments"
    ]


# Authentication

def authenticate(
    authorization: str = Header(default="")
):

    expected = f"Bearer {ACCESS_TOKEN}"

    if not hmac.compare_digest(
        authorization.encode(),
        expected.encode()
    ):

        raise HTTPException(
            status_code=401,
            detail="Unauthorized request."
        )


# Health check

@app.get("/health")
def health():

    return {
        "status": "ready"
    }


# Chat endpoint

@app.post("/api/chat")
def chat(
    request: ChatRequest,
    _: None = Depends(authenticate)
):

    config = thread_config(
        str(request.thread_id)
    )

    with lock:

        snapshot = graph.get_state(config)

        if snapshot.next:

            raise HTTPException(
                status_code=409,
                detail="Conversation has an unfinished workflow."
            )

        try:

            result = graph.invoke(

                {
                    "question": request.question,
                    "turn_id": str(uuid4())
                },

                config=config

            )

        except Exception:

            raise HTTPException(
                status_code=503,
                detail="Unable to process the question."
            )

        history = result.get("history")

        if not isinstance(history, list) or not history:

            raise HTTPException(
                status_code=500,
                detail="Graph did not save conversation history."
            )

        return {

            **public_result(result),

            "thread_id": str(request.thread_id),

            "history": history

        }


# Restore conversation

@app.get("/api/history/{thread_id}")
def get_history(
    thread_id: UUID,
    _: None = Depends(authenticate)
):

    config = thread_config(str(thread_id))

    with lock:

        snapshot = graph.get_state(config)

        return {

            "thread_id": str(thread_id),

            "history": snapshot.values.get(
                "history",
                []
            )

        }


# Read long-term memory

@app.get("/api/memory")
def read_memory(
    _: None = Depends(authenticate)
):

    return {
        "revenue_basis": get_preference()
    }


# Update long-term memory

@app.put("/api/memory")
def update_memory(
    request: PreferenceRequest,
    _: None = Depends(authenticate)
):

    with lock:

        value = save_preference(
            request.revenue_basis
        )

    return {
        "revenue_basis": value
    }