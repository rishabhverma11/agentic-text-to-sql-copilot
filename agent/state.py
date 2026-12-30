from typing import TypedDict, Literal


Intent = Literal[
    "data_query",
    "knowledge_query",
    "greeting",
    "write_request",
    "out_of_scope",
    "unclear"
]


class AgentState(TypedDict, total=False):

    # Current request

    turn_id: str

    question: str

    original_question: str

    intent: Intent | None

    status: str

    message: str


    # Memory

    history: list[dict]

    memory_preference: str


    # RAG

    rag_context: dict


    # SQL planning

    sql_plan: dict


    # SQL generation and validation

    sql_candidate: str

    sql: str

    sql_attempts: int

    validation_error: str

    owner: dict
    thread_id: str
    request_id: str
    approval_id: str
    approved: bool
    result: dict | None
