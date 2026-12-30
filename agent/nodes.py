import os
import httpx
import re

from sqlalchemy.exc import SQLAlchemyError

from agent.state import AgentState
from agent.observability import measured, event

from agent.llm import (
    classify_intent,
    rewrite_question
)

from agent.memory import (
    get_preference,
    public_result
)

from agent.planner import create_sql_plan

from agent.sql_generator import generate_sql

from agent.sql_validation import (
    validate_sql,
    SQLValidationError
)

from rag.retrieve import retrieve


# ----------------------------------
# Local debugging
# ----------------------------------

def debug(*values):

    if os.getenv("LEDGER_DEBUG_SQL", "false").lower() == "true":

        print(*values, flush=True)


# ----------------------------------
# Reset current turn
# ----------------------------------

def prepare_turn(state: AgentState) -> dict:

    return {

        "original_question": state.get("question", ""),

        "intent": None,

        "status": "",

        "message": "",

        "memory_preference": "ask",

        "rag_context": {},

        "sql_plan": {},

        "sql_candidate": "",

        "sql": "",

        "sql_attempts": 0,

        "validation_error": "",
        "approval_id": "", "approved": False, "result": None

    }


# ----------------------------------
# Resolve short-term and long-term
# memory
# ----------------------------------

def resolve_question(state: AgentState) -> dict:

    try:

        preference = get_preference(state.get("owner"))

        history = state.get("history", [])

        recent_history = [

            {

                "question": turn["question"],

                "resolved_question": turn["resolved_question"],

                "reply": turn["response"]["message"]

            }

            for turn in history[-4:]

        ]

        question = state["question"]

        if recent_history or preference != "ask":

            question = rewrite_question(

                question,

                recent_history,

                preference

            )

        if not question:

            raise ValueError("Empty rewritten question.")

        debug("\nOriginal question:", state["question"])

        debug("Resolved question:", question)

        debug("Memory preference:", preference)

        debug("History turns:", len(history))

        return {

            "question": question,

            "memory_preference": preference,

            "status": "memory_ready"

        }

    except (
        httpx.HTTPError,
        ValueError,
        KeyError,
        TypeError
    ) as exc:

        debug("Memory error:", type(exc).__name__)

        return {

            "status": "memory_error",

            "message": (
                "Unable to resolve conversation context."
            )

        }


# ----------------------------------
# Validate user question
# ----------------------------------

def validate_question(state: AgentState) -> dict:

    question = state.get("question", "")

    if not isinstance(question, str):

        return {

            "status": "invalid",

            "message": "Question must be text."

        }

    question = question.strip()

    if not question:

        return {

            "status": "invalid",

            "message": "Question cannot be empty."

        }

    if len(question) > 2000:

        return {

            "status": "invalid",

            "message": "Question is too long."

        }

    if re.search(r"\b(insert\s+into|update\s+\w+\s+set|delete\b|drop\b|truncate\b|alter\s+table|grant\b|revoke\b)" , question, re.I):
        return {"question": question, "intent": "write_request", "status": "rejected_write", "message": "LedgerAI is read-only. Database modifications are not permitted."}

    return {

        "question": question,

        "status": "valid"

    }


# ----------------------------------
# Intent classification
# ----------------------------------

def classify_intent_node(state: AgentState) -> dict:

    try:

        result = classify_intent(
            state["question"]
        )

        debug("\nIntent:", result.intent)

        return {

            "intent": result.intent,

            "status": "classified"

        }

    except (
        httpx.HTTPError,
        ValueError,
        KeyError,
        TypeError
    ) as exc:

        debug(
            "Classification error:",
            type(exc).__name__
        )

        return {

            "status": "classification_error",

            "message": (
                "Unable to understand the request. "
                "Please try again."
            )

        }


# ----------------------------------
# Respond without RAG
# ----------------------------------

def respond_without_rag(state: AgentState) -> dict:

    responses = {

        "greeting": (
            "Hello! I am LedgerAI. "
            "How can I help you explore your retail data?"
        ),

        "write_request": (
            "LedgerAI is read-only. "
            "Database modifications are not permitted."
        ),

        "out_of_scope": (
            "I can help with retail database questions "
            "and business analytics."
        ),

        "unclear": (
            "Could you clarify what information "
            "you would like to retrieve?"
        )

    }

    intent = state["intent"]

    return {

        "status": "responded",

        "message": responses.get(

            intent,

            "This request cannot be processed."

        )

    }


# ----------------------------------
# RAG retrieval
# ----------------------------------

def retrieve_context(state: AgentState) -> dict:

    try:

        context = retrieve(
            state["question"], state.get("owner")
        )

        debug("\nRAG status:", context.get("status"))

        debug("Retrieved tables:", context.get("tables"))

        return {

            "rag_context": context

        }

    except (httpx.HTTPError, SQLAlchemyError, RuntimeError, ValueError) as exc:
        category = "retrieval_timeout" if isinstance(exc, httpx.TimeoutException) else "retrieval_error"
        event("retrieval_failure", error_type=type(exc).__name__)

        return {

            "rag_context": {

                "status": category

            }

        }


# ----------------------------------
# Assess retrieved knowledge
# ----------------------------------

def assess_context(state: AgentState) -> dict:

    context = state["rag_context"]

    if context.get("status") in {"retrieval_timeout", "retrieval_error"}:

        return {

            "status": context["status"],

            "message": "Knowledge retrieval timed out. Please try again." if context["status"] == "retrieval_timeout" else "Knowledge retrieval is unavailable. Please check service readiness."

        }

    if context.get("status") != "retrieved":

        return {

            "status": "insufficient_context",

            "message": (
                "Relevant knowledge could not be retrieved."
            )

        }

    if state.get("intent") == "knowledge_query":
        return {"status": "context_ready", "message": "Approved knowledge retrieved."}

    if not context.get("tables"):

        return {

            "status": "insufficient_context",

            "message": (
                "No relevant database tables were identified."
            )

        }

    if (

        context.get("missing_tables")

        or context.get("unresolved_paths")

    ):

        return {

            "status": "incomplete_schema",

            "message": (
                "Required schema information is incomplete."
            )

        }

    return {

        "status": "context_ready",

        "message": "Initial context checks passed."

    }


# ----------------------------------
# SQL planning
# ----------------------------------

def plan_query(state: AgentState) -> dict:

    try:

        result = measured("sql_planning", create_sql_plan,

            state["question"],

            state["rag_context"]

        )

        debug("\n========== SQL PLANNING ==========")

        debug("Planning status:", result.get("status"))

        plan = result.get("sql_plan", {})

        debug("Selected metric:", plan.get("metric"))

        debug("Selected tables:", plan.get("tables"))

        debug("Selected columns:", plan.get("select_columns"))

        debug("Group by:", plan.get("group_by"))

        return result

    except ValueError:
        return {"status": "clarification_required", "message": "The request could not be matched to a safe, unambiguous approved definition and join path. Please clarify the metric, filters or grouping.", "sql_plan": {}}
    except (
        KeyError,
        TypeError,
        RuntimeError,
        httpx.HTTPError,
        SQLAlchemyError
    ) as exc:

        debug(
            "Planning error:",
            type(exc).__name__
        )

        debug(

            "Planning details:",

            str(exc) if isinstance(exc, ValueError)

            else "Backend error."

        )

        return {

            "status": "plan_error",

            "message": (
                "Unable to construct a valid SQL plan. "
                "Please review the question "
                "and retrieved knowledge."
            ),

            "sql_plan": {}

        }


# ----------------------------------
# SQL generation and repair
# ----------------------------------

def generate_sql_node(state: AgentState) -> dict:

    attempts = state.get("sql_attempts", 0) + 1

    feedback = state.get("validation_error", "")

    previous_sql = state.get("sql_candidate", "")

    debug("\n========== SQL GENERATION ==========")

    debug("Attempt:", attempts)

    debug("Previous validation error:", repr(feedback))

    debug(
        "Generation mode:",
        "Repair requested" if feedback else "LLM generation"
    )

    try:

        candidate = generate_sql(

            plan=state["sql_plan"],

            previous_sql=previous_sql,

            validation_error=feedback

        )

        if not isinstance(candidate, str) or not candidate.strip():

            raise ValueError("Empty SQL candidate.")

        debug("\nGenerated SQL candidate:")

        debug(candidate)

        return {

            "sql_candidate": candidate,

            "sql_attempts": attempts,

            "sql": "",

            "status": "sql_generated"

        }

    except (
        httpx.HTTPError,
        ValueError,
        KeyError,
        TypeError
    ) as exc:

        debug("SQL generation error:", type(exc).__name__)

        debug(
            "Generation details:",
            str(exc) if isinstance(exc, ValueError)
            else "Backend error."
        )

        return {

            "sql_attempts": attempts,

            "sql": "",

            "status": "sql_generation_error",

            "message": "Unable to generate SQL."

        }


# ----------------------------------
# SQL validation
# ----------------------------------

def validate_sql_node(state: AgentState) -> dict:

    debug("\n========== SQL VALIDATION ==========")

    debug("Attempt:", state.get("sql_attempts", 0))

    debug("Validating candidate:")

    debug(state["sql_candidate"])

    try:

        validated_sql = measured("sql_validation", validate_sql,

            state["sql_candidate"],

            state["sql_plan"]

        )

        debug("Validation result: PASSED")

        debug("Validated SQL:", validated_sql)

        return {

            "sql": validated_sql,

            "validation_error": "",

            "status": "sql_validated",

            "message": (
                "SQL validation passed. "
                "The query has not been executed."
            )

        }

    except SQLValidationError as exc:

        debug("Validation result: FAILED")

        debug("Validation reason:", str(exc))

        return {

            "sql": "",

            "status": "sql_invalid",

            "validation_error": str(exc),

            "message": "SQL did not pass validation."

        }

    except (ValueError, KeyError, TypeError) as exc:

        debug(
            "Validator internal error:",
            type(exc).__name__
        )

        return {

            "sql": "",

            "status": "validation_error",

            "validation_error": "",

            "message": "Unable to validate the SQL plan."

        }


# ----------------------------------
# Save conversation history
# ----------------------------------

def finish_turn(state: AgentState) -> dict:

    history = list(
        state.get("history", [])
    )

    turn = {

        "turn_id": state["turn_id"],

        "question": state.get("original_question", ""),

        "resolved_question": state.get("question", ""),

        "response": public_result(state)

    }

    # Avoid saving the same turn twice.

    history = [

        item

        for item in history

        if item.get("turn_id") != state["turn_id"]

    ]

    history.append(turn)

    # Keep the latest eight conversation turns.

    history = history[-8:]

    debug("\n========== MEMORY CHECKPOINT ==========")

    debug("Final status:", state.get("status"))

    debug("Conversation turns:", len(history))

    return {

        "history": history

    }
