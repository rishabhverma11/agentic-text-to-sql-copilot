import math


def ranking_metrics(retrieved, expected, k=5):

    # Remove duplicate document IDs
    retrieved = list(dict.fromkeys(retrieved))[:k]

    expected = set(expected)

    if not expected:
        raise ValueError("Expected documents cannot be empty.")

    # Find correctly retrieved documents
    hits = len(set(retrieved) & expected)

    # Precision@K
    precision = hits / k

    # Recall@K
    recall = hits / len(expected)

    # Reciprocal Rank
    rr = 0

    for rank, doc_id in enumerate(retrieved, start=1):

        if doc_id in expected:
            rr = 1 / rank
            break

    # Discounted Cumulative Gain
    dcg = 0

    for rank, doc_id in enumerate(retrieved, start=1):

        if doc_id in expected:
            dcg += 1 / math.log2(rank + 1)

    # Ideal Discounted Cumulative Gain
    ideal_dcg = sum(
        1 / math.log2(rank + 1)
        for rank in range(
            1, min(k, len(expected)) + 1
        )
    )

    ndcg = dcg / ideal_dcg

    return {
        "precision_at_k": precision,
        "recall_at_k": recall,
        "rr_at_k": rr,
        "ndcg_at_k": ndcg
    }


def table_metrics(actual, expected):

    actual = set(actual)
    expected = set(expected)

    matches = len(actual & expected)

    return {
        "table_precision": (
            matches / len(actual) if actual else 0
        ),
        "table_recall": (
            matches / len(expected) if expected else 0
        ),
        "table_exact_match": actual == expected
    }


def normalize_join(join):

    # Join direction should not affect evaluation
    left, right = join.split("=")

    return "=".join(sorted([
        left.strip(),
        right.strip()
    ]))


def join_exact_match(actual_joins, expected_joins):

    actual = set()

    for fk in actual_joins:

        for left, right in zip(
            fk["from_columns"],
            fk["to_columns"]
        ):

            join = (
                f"{fk['from_table']}.{left}="
                f"{fk['to_table']}.{right}"
            )

            actual.add(normalize_join(join))

    expected = {
        normalize_join(join)
        for join in expected_joins
    }

    return actual == expected