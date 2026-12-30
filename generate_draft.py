from pathlib import Path
import yaml

from rag.metadata import extract_metadata
from rag.knowledge_generator import generate_knowledge
from rag.knowledge_validation import validate_knowledge


MAX_ATTEMPTS = 3


def generate_draft():

    # Step 1: Extract database metadata
    print("Extracting database metadata...")

    metadata = extract_metadata()

    feedback = None

    # Step 2: Generate and validate knowledge
    for attempt in range(MAX_ATTEMPTS):

        try:
            print(
                f"Generation attempt: "
                f"{attempt + 1}/{MAX_ATTEMPTS}"
            )

            knowledge = generate_knowledge(
                metadata, feedback
            )

            print("Validating generated knowledge...")

            validate_knowledge(knowledge, metadata)

            print("Validation successful!")

            break

        except ValueError as error:

            feedback = str(error)

            print(f"Validation failed: {feedback}")

            if attempt == MAX_ATTEMPTS - 1:

                print("Maximum attempts reached.")

                raise

            print("Asking LLM to correct the draft...")

    # Step 3: Convert Pydantic object to dictionary
    knowledge_dict = {
        "status": "draft",
        **knowledge.model_dump(mode="json")
    }

    # Step 4: Convert dictionary to YAML
    yaml_content = yaml.safe_dump(
        knowledge_dict,
        sort_keys=False,
        allow_unicode=True
    )

    # Step 5: Prepare Markdown content
    content = (
        "# AI Generated Business Knowledge\n\n"
        "Model: Qwen 2.5 7B\n\n"
        "Review all definitions, calculation rules "
        "and assumptions before approving.\n\n"
        "```yaml\n"
        + yaml_content
        + "```\n"
    )

    # Step 6: Save Markdown draft
    output = Path("config/knowledge_draft.md")

    output.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with output.open("x", encoding="utf-8") as file:

        file.write(content)

    print(f"Draft generated successfully: {output}")


if __name__ == "__main__":
    generate_draft()