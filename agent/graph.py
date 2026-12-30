import json

from uuid import uuid4

from langgraph.graph import (
    StateGraph,
    START,
    END
)

from agent.state import AgentState
from agent.approval import prepare_approval, human_approval, execute_sql, generate_answer, answer_knowledge

from agent.memory import (
    checkpointer,
    thread_config
)

from agent.nodes import (
    prepare_turn,
    validate_question,
    resolve_question,
    classify_intent_node,
    respond_without_rag,
    retrieve_context,
    assess_context,
    plan_query,
    generate_sql_node,
    validate_sql_node,
    finish_turn
)


# ----------------------------------
# Conditional routing
# ----------------------------------

def route_question(state):
    return "memory" if state["status"] == "valid" else "stop"


def route_memory(state):
    return "classify" if state["status"] == "memory_ready" else "stop"


def route_intent(state):

    if state["status"] != "classified":
        return "stop"

    if state["intent"] in [
        "data_query",
        "knowledge_query"
    ]:
        return "retrieve"

    return "respond"


def route_context(state):

    if (
        state["status"] == "context_ready"
        and state["intent"] == "data_query"
    ):
        return "plan"

    if state["status"] == "context_ready" and state["intent"] == "knowledge_query":
        return "knowledge"
    return "stop"


def route_plan(state):
    return "generate" if state["status"] == "plan_ready" else "stop"


def route_generated_sql(state):
    return "validate" if state["status"] == "sql_generated" else "stop"


def route_validation(state):

    if state["status"] == "sql_validated":
        return "approve"

    if (
        state["status"] == "sql_invalid"
        and state.get("sql_attempts", 0) < 2
    ):
        return "repair"

    return "stop"


# ----------------------------------
# Create graph
# ----------------------------------

builder = StateGraph(AgentState)


builder.add_node("prepare_turn", prepare_turn)

builder.add_node("validate_question", validate_question)

builder.add_node("resolve_question", resolve_question)

builder.add_node("classify_intent", classify_intent_node)

builder.add_node("respond_without_rag", respond_without_rag)

builder.add_node("retrieve_context", retrieve_context)

builder.add_node("assess_context", assess_context)

builder.add_node("plan_query", plan_query)

builder.add_node("generate_sql", generate_sql_node)

builder.add_node("validate_sql", validate_sql_node)

builder.add_node("finish_turn", finish_turn)
builder.add_node("prepare_approval", prepare_approval)
builder.add_node("human_approval", human_approval)
builder.add_node("execute_sql", execute_sql)
builder.add_node("generate_answer", generate_answer)
builder.add_node("answer_knowledge", answer_knowledge)


# ----------------------------------
# Connect graph
# ----------------------------------

builder.add_edge(START, "prepare_turn")

builder.add_edge("prepare_turn", "validate_question")


builder.add_conditional_edges(
    "validate_question",
    route_question,
    {
        "memory": "resolve_question",
        "stop": "finish_turn"
    }
)


builder.add_conditional_edges(
    "resolve_question",
    route_memory,
    {
        "classify": "classify_intent",
        "stop": "finish_turn"
    }
)


builder.add_conditional_edges(
    "classify_intent",
    route_intent,
    {
        "retrieve": "retrieve_context",
        "respond": "respond_without_rag",
        "stop": "finish_turn"
    }
)


builder.add_edge(
    "respond_without_rag",
    "finish_turn"
)


builder.add_edge(
    "retrieve_context",
    "assess_context"
)


builder.add_conditional_edges(
    "assess_context",
    route_context,
    {
        "plan": "plan_query",
        "knowledge": "answer_knowledge",
        "stop": "finish_turn"
    }
)


builder.add_conditional_edges(
    "plan_query",
    route_plan,
    {
        "generate": "generate_sql",
        "stop": "finish_turn"
    }
)


builder.add_conditional_edges(
    "generate_sql",
    route_generated_sql,
    {
        "validate": "validate_sql",
        "stop": "finish_turn"
    }
)


builder.add_conditional_edges(
    "validate_sql",
    route_validation,
    {
        "repair": "generate_sql",
        "approve": "prepare_approval",
        "stop": "finish_turn"
    }
)


builder.add_edge("prepare_approval", "human_approval")
builder.add_conditional_edges("human_approval", lambda s: "execute" if s.get("approved") else "stop", {"execute": "execute_sql", "stop": "finish_turn"})
builder.add_conditional_edges("execute_sql", lambda s: "answer" if s["status"] == "executed" else "stop", {"answer": "generate_answer", "stop": "finish_turn"})
builder.add_edge("generate_answer", "finish_turn")
builder.add_edge("answer_knowledge", "finish_turn")
builder.add_edge("finish_turn", END)


# ----------------------------------
# Compile with persistent memory
# ----------------------------------

graph = builder.compile(
    checkpointer=checkpointer
)


# ----------------------------------
# Interactive CLI testing
# ----------------------------------

if __name__ == "__main__":

    thread_id = str(uuid4())

    config = thread_config(thread_id)

    print("Conversation:", thread_id)

    while True:

        question = input("\nQuestion: ")

        if question.lower().strip() in ["exit", "quit"]:
            break

        result = graph.invoke(
            {
                "question": question,
                "turn_id": str(uuid4())
            },
            config=config
        )

        print("Resolved question:", result.get("question"))
        print("Status:", result.get("status"))
        print("Message:", result.get("message"))

        if result.get("sql"):

            print("\nValidated SQL:")
            print(result["sql"])

        print(
            "\nConversation turns:",
            len(result.get("history", []))
        )