import os
import json

from rag.metadata import extract_metadata
from rag.knowledge_loader import load_approved_knowledge


TENANT_ID = os.getenv(
    "LEDGER_TENANT",
    "retail_demo"
)

ACCESS_GROUP = os.getenv(
    "LEDGER_ACCESS_GROUP",
    "analyst"
)


def create_document(
    document_id,
    content,
    document_type,
    source,
    tables
):

    return {
        "id": document_id,
        "content": content,
        "metadata": {
            "tenant_id": TENANT_ID,
            "access_group": ACCESS_GROUP,
            "document_type": document_type,
            "source": source,
            "tables": tables
        }
    }


def create_schema_documents(metadata):

    documents = []

    for table_info in metadata:

        table = table_info["table"]

        columns = "\n".join(
            f"{column['name']}: {column['type']}"
            for column in table_info["columns"]
        )

        foreign_keys = json.dumps(
            table_info["foreign_keys"],
            default=str
        )

        content = (
            f"Table: {table}\n"
            f"Columns:\n{columns}\n"
            f"Primary keys: {table_info['primary_key']}\n"
            f"Foreign keys: {foreign_keys}"
        )

        document = create_document(
            document_id=f"schema:{table}",
            content=content,
            document_type="schema",
            source=table,
            tables=[table]
        )

        document["metadata"]["columns"] = table_info["columns"]
        document["metadata"]["primary_key"] = table_info["primary_key"]

        document["metadata"]["foreign_keys"] = (
            table_info["foreign_keys"]
        )

        documents.append(document)

    return documents


def create_glossary_documents(knowledge):

    documents = []

    for entry in knowledge.business_glossary:

        content = (
            f"Business term: {entry.term}\n"
            f"Definition: {entry.definition}\n"
            f"Synonyms: {', '.join(entry.synonyms)}"
        )

        documents.append(
            create_document(
                document_id=f"glossary:{entry.id}",
                content=content,
                document_type="business_glossary",
                source="config/knowledge_draft.md",
                tables=entry.tables
            )
        )

    return documents


def create_semantic_documents(knowledge):

    documents = []

    for rule in knowledge.semantic_layer:

        rule_data = rule.model_dump(mode="json")

        content = (
            f"Business rule: {rule.name}\n"
            f"Calculation configuration:\n"
            f"{json.dumps(rule_data, indent=2)}"
        )

        document = create_document(
            document_id=f"semantic:{rule.id}",
            content=content,
            document_type="semantic_layer",
            source="config/knowledge_draft.md",
            tables=[rule.table]
        )

        document["metadata"]["semantic_rule"] = rule_data

        documents.append(document)

    return documents


def build_documents():

    metadata = extract_metadata()

    knowledge = load_approved_knowledge(metadata)

    documents = (
        create_schema_documents(metadata)
        + create_glossary_documents(knowledge)
        + create_semantic_documents(knowledge)
    )

    ids = [doc["id"] for doc in documents]

    if len(ids) != len(set(ids)):

        raise ValueError("Duplicate document IDs")

    return documents


if __name__ == "__main__":

    documents = build_documents()

    print(f"Total documents: {len(documents)}")

    for document in documents:

        print(json.dumps(
            document,
            indent=2,
            default=str
        ))