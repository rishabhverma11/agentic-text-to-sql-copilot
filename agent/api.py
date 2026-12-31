"""Authenticated single-instance API; graph state is never supplied by the client."""
import hmac
import json
import logging
import os
from collections import defaultdict, deque
from contextlib import contextmanager
from pathlib import Path
from threading import Lock
from time import monotonic, perf_counter
from typing import Literal
from uuid import UUID, uuid4

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from langgraph.types import Command
from sqlalchemy import text

from agent.settings import ROOT
from agent.graph import graph
from agent.memory import (DEFAULT_OWNER, namespace, thread_config, get_preference, save_preference,
    delete_preference, public_result, claim_thread, require_thread, list_threads, approval_fingerprint)
from agent.observability import event, measured, request_context, metrics, metrics_lock

logging.basicConfig(level=logging.INFO, format="%(message)s")
app = FastAPI(title="Agentic Text-to-SQL Copilot")
origins = [x.strip() for x in os.getenv("LEDGER_CORS_ORIGINS", "").split(",") if x.strip()]
if origins:
    app.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["GET","POST","PUT","DELETE"], allow_headers=["Authorization","Content-Type"])
workflow_lock = Lock()
rate_lock = Lock()
requests_by_owner = defaultdict(deque)


class ChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question: str = Field(min_length=1, max_length=2000)
    thread_id: UUID
    turn_id: UUID = Field(default_factory=uuid4)


class ApprovalRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    thread_id: UUID
    turn_id: UUID
    approval_id: str = Field(pattern=r"^[a-f0-9]{64}$")
    approved: bool


class PreferenceRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    revenue_basis: Literal["ask", "completed_orders", "paid_payments"]


def configured_users():
    path = os.getenv("LEDGER_USERS_FILE")
    if path:
        users = json.loads(Path(path).read_text(encoding="utf-8"))
    else:
        token = os.getenv("LEDGER_APP_TOKEN", "")
        users = [{"token": token, **DEFAULT_OWNER}] if token else []
    if not isinstance(users, list) or any(not all(isinstance(u.get(k), str) and u[k] for k in ("token","tenant","group","user_id")) for u in users):
        raise RuntimeError("Invalid server identity configuration.")
    if len({u["token"] for u in users}) != len(users):
        raise RuntimeError("Duplicate server access tokens.")
    return users


def authenticate(authorization: str = Header(default="")):
    for user in configured_users():
        if hmac.compare_digest(authorization.encode(), f"Bearer {user['token']}".encode()):
            return {key:user[key] for key in ("tenant","group","user_id")}
    raise HTTPException(401, "Unauthorized request.")


def rate_limit(owner=Depends(authenticate)):
    now = monotonic()
    with rate_lock:
        times = requests_by_owner[namespace(owner)]
        while times and times[0] < now - 60:
            times.popleft()
        if len(times) >= int(os.getenv("LEDGER_RATE_LIMIT", "30")):
            raise HTTPException(429, "Too many requests. Please wait a minute.")
        times.append(now)
    return owner


@contextmanager
def workflow():
    # One CPU model instance and one SQLite saver: fail promptly on overlap.
    if not workflow_lock.acquire(blocking=False):
        raise HTTPException(409, "A workflow is running. Please retry shortly.")
    try:
        yield
    finally:
        workflow_lock.release()


def authorized_thread(thread_id, owner):
    try:
        require_thread(str(thread_id), owner)
    except PermissionError:
        # Preserve old single-owner checkpoints without assigning them to a
        # different authenticated owner. The namespace is server-derived.
        legacy = graph.get_state(thread_config(str(thread_id), owner)).values
        if owner == DEFAULT_OWNER and legacy.get("history") and not legacy.get("owner"):
            claim_thread(str(thread_id), owner, legacy.get("original_question", "Imported conversation"))
        else:
            raise HTTPException(404, "Conversation not found.") from None
    request_context.set({**request_context.get(), "thread_id": str(thread_id)})
    return thread_config(str(thread_id), owner)


def response_for(state, thread_id):
    return {**public_result(state), "thread_id": str(thread_id), "history": state.get("history", []), "request_id": request_context.get().get("request_id")}


def invoke(payload, config):
    try:
        result = measured("workflow", graph.invoke, payload, config=config)
        status = result.get("status", "unknown")
        event("workflow_error" if status.endswith("error") or status in {"sql_invalid", "retrieval_timeout"} else "workflow_success", status=status)
        return result
    except Exception as exc:
        event("workflow_failure", error_type=type(exc).__name__)
        raise HTTPException(503, "The workflow could not finish. Restore the conversation and retry or resume it.") from None


@app.middleware("http")
async def correlate(request: Request, call_next):
    request_id = str(uuid4())
    token = request_context.set({"request_id": request_id})
    start = perf_counter()
    try:
        length = request.headers.get("content-length", "0")
        if not length.isdigit() or int(length) > 16000:
            response = JSONResponse({"detail": "Request body is too large."}, status_code=413)
        else:
            response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        response.headers["Cache-Control"] = "no-store"
        event("api_request", method=request.method, status_code=response.status_code, duration_ms=round((perf_counter()-start)*1000,2))
        return response
    finally:
        request_context.reset(token)


@app.get("/health")
@app.get("/api/health")
def health():
    return {"status": "alive"}


@app.get("/ready")
@app.get("/api/ready")
def ready(owner=Depends(authenticate)):
    try:
        from rag.retrieval_store import get_active_scope
        from agent.http_client import request_json
        from agent.llm import AGENT_MODEL, OLLAMA_URL
        from agent.execution import reader_engine, verify_reader
        scope = get_active_scope(owner["tenant"], owner["group"])
        models = request_json("GET", f"{OLLAMA_URL}/api/tags", timeout=10)
        if AGENT_MODEL not in {m["name"] for m in models["models"]}:
            raise ValueError("Configured planning model is unavailable.")
        engine = reader_engine()
        try:
            with engine.connect() as conn:
                verify_reader(conn, [])
                conn.execute(text("SELECT 1"))
        finally:
            engine.dispose()
        return {"status": "ready", "knowledge_version": scope["version"]}
    except Exception as exc:
        event("readiness_failure", error_type=type(exc).__name__)
        raise HTTPException(503, "Database, published knowledge or embedding model is unavailable.") from None


@app.get("/api/metrics")
def read_metrics(owner=Depends(authenticate)):
    with metrics_lock:
        return dict(metrics)


@app.post("/api/chat")
def chat(request: ChatRequest, owner=Depends(rate_limit)):
    with workflow():
        try:
            claim_thread(str(request.thread_id), owner, request.question)
        except PermissionError:
            raise HTTPException(404, "Conversation not found.") from None
        config = authorized_thread(request.thread_id, owner)
        snapshot = graph.get_state(config)
        state = snapshot.values
        turn_id = str(request.turn_id)
        if state.get("turn_id") == turn_id:
            if state.get("original_question") != request.question:
                raise HTTPException(409, "Request ID was already used for a different question.")
            return response_for(state, request.thread_id)
        if any(t.get("turn_id") == turn_id for t in state.get("history", [])):
            raise HTTPException(409, "This request has already finished.")
        if snapshot.next:
            raise HTTPException(409, "Approve, reject or resume the unfinished workflow first.")
        result = invoke({"question": request.question, "turn_id": turn_id, "thread_id": str(request.thread_id), "owner": owner, "request_id": request_context.get().get("request_id")}, config)
        return response_for(result, request.thread_id)


@app.post("/api/approval")
def approval(request: ApprovalRequest, owner=Depends(rate_limit)):
    with workflow():
        config = authorized_thread(request.thread_id, owner)
        snapshot = graph.get_state(config)
        state = snapshot.values
        if state.get("owner") != owner or state.get("turn_id") != str(request.turn_id) or state.get("approval_id") != request.approval_id:
            raise HTTPException(409, "Approval is stale or does not match this request.")
        if state.get("status") in {"completed", "rejected", "execution_error"}:
            if state.get("approved") != request.approved:
                raise HTTPException(409, "This decision was already finalized.")
            return response_for(state, request.thread_id)
        if state.get("status") != "awaiting_approval" or "human_approval" not in snapshot.next:
            raise HTTPException(409, "No query is waiting for this approval.")
        if approval_fingerprint(state) != request.approval_id:
            raise HTTPException(409, "The saved query changed. Submit a new question.")
        result = invoke(Command(resume={"approved": request.approved, "approval_id": request.approval_id}), config)
        return response_for(result, request.thread_id)


@app.post("/api/resume/{thread_id}")
def resume(thread_id: UUID, owner=Depends(rate_limit)):
    with workflow():
        config = authorized_thread(thread_id, owner)
        snapshot = graph.get_state(config)
        if "human_approval" in snapshot.next:
            raise HTTPException(409, "Use the approve or reject buttons for the pending query.")
        if not snapshot.next:
            return response_for(snapshot.values, thread_id)
        return response_for(invoke(None, config), thread_id)


@app.get("/api/history/{thread_id}")
def history(thread_id: UUID, owner=Depends(authenticate)):
    with workflow():
        config = authorized_thread(thread_id, owner)
        state = graph.get_state(config).values
        return response_for(state, thread_id)


@app.get("/api/conversations")
def conversations(owner=Depends(authenticate)):
    return {"conversations": list_threads(owner)}


@app.get("/api/memory")
def read_memory(owner=Depends(authenticate)):
    return {"revenue_basis": get_preference(owner)}


@app.put("/api/memory")
def update_memory(request: PreferenceRequest, owner=Depends(rate_limit)):
    return {"revenue_basis": save_preference(request.revenue_basis, owner)}


@app.delete("/api/memory")
def remove_memory(owner=Depends(rate_limit)):
    delete_preference(owner)
    return {"revenue_basis": "ask"}
