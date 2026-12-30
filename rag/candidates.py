import json

from rag.profiling import profile_table
from rag.metadata import extract_metadata


def build_candidates(table_info):

    # Step 1: Retrieve the data profile
    profiles = profile_table(table_info)

    # Step 2: Create default metric
    metrics = {
        "m1": {
            "column": None,
            "aggregation": "COUNT"
        }
    }

    filters = {}

    # Step 3: Generate candidates for each column
    for column, profile in profiles.items():

        role = profile["role"]

        # Numeric columns
        if role == "numeric":

            for aggregation in ("SUM", "AVG"):

                candidate_id = f"m{len(metrics) + 1}"

                metrics[candidate_id] = {
                    "column": column,
                    "aggregation": aggregation
                }

        # Categorical columns
        if role == "categorical":

            for value in profile.get(
                "observed_values", []
            ):

                candidate_id = f"f{len(filters) + 1}"

                filters[candidate_id] = {
                    "column": column,
                    "value": value
                }

    return metrics, filters, profiles


if __name__ == "__main__":

    metadata = extract_metadata()

    for table_info in metadata:

        print(f"\nTable: {table_info['table']}")

        metrics, filters, profiles = build_candidates(
            table_info
        )

        print("Metric candidates:")

        print(json.dumps(metrics, indent=4))

        print("Filter candidates:")

        print(json.dumps(filters, indent=4))