import re
import yaml

from pathlib import Path

from rag.knowledge_schema import KnowledgeDraft
from rag.knowledge_validation import validate_knowledge


def load_approved_knowledge(metadata):

    path = Path(__file__).resolve().parents[1] / "config" / "knowledge_draft.md"

    markdown = path.read_text(encoding="utf-8")

    yaml_blocks = re.findall(
        r"^```yaml[ \t]*\n(.*?)^```[ \t]*$",
        markdown,
        flags=re.MULTILINE | re.DOTALL
    )

    if len(yaml_blocks) != 1:

        raise ValueError(
            "Expected exactly one YAML block"
        )

    data = yaml.safe_load(yaml_blocks[0])

    if not isinstance(data, dict):

        raise ValueError("Invalid knowledge configuration")

    if data.pop("status", None) != "approved":

        raise ValueError(
            "Business knowledge is not approved"
        )

    knowledge = KnowledgeDraft.model_validate(data)

    validate_knowledge(knowledge, metadata)

    return knowledge