import re

from sqlalchemy import (
    MetaData,
    Table,
    select,
    func,
    case,
    text
)

from rag.metadata import engine


SAMPLE_SIZE = 200
MAX_CATEGORY_VALUES = 12

NUMERIC_TYPES = (
    "INTEGER", "SMALLINT", "BIGINT",
    "NUMERIC", "DECIMAL", "FLOAT",
    "REAL", "DOUBLE"
)

SENSITIVE_WORDS = {
    "name", "email", "phone", "mobile",
    "address", "password", "secret", "token",
    "aadhaar", "pan", "ssn", "passport",
    "dob", "birth", "salary", "card",
    "account", "health", "diagnosis"
}

CATEGORY_HINTS = {
    "status", "tier", "category", "segment",
    "city", "region", "currency", "channel"
}


def classify_columns(table_info):

    keys = set(table_info["primary_key"])

    for fk in table_info["foreign_keys"]:
        keys.update(fk["constrained_columns"])

    profiles = {}

    for column in table_info["columns"]:

        name = column["name"]
        dtype = column["type"].upper()

        words = set(
            re.split(r"[^a-z0-9]+", name.lower())
        )

        if name in keys or name.lower().endswith("_id"):
            role = "identifier"

        elif words & SENSITIVE_WORDS:
            role = "sensitive"

        elif dtype.startswith(NUMERIC_TYPES):
            role = "numeric"

        elif dtype.startswith(("DATE", "TIMESTAMP")):
            role = "date"

        elif dtype.startswith(("VARCHAR", "CHAR", "TEXT")):

            role = (
                "category_candidate"
                if words & CATEGORY_HINTS
                else "text_candidate"
            )

        elif dtype.startswith("BOOLEAN"):
            role = "boolean"

        else:
            role = "unprofiled"

        profiles[name] = {
            "data_type": dtype,
            "role": role
        }

    return profiles


def profile_table(table_info):

    profiles = classify_columns(table_info)

    eligible = [
        name
        for name, profile in profiles.items()
        if profile["role"] not in (
            "identifier",
            "sensitive",
            "unprofiled"
        )
    ]

    if not eligible:
        return profiles

    schema, name = table_info["table"].split(".")

    table = Table(
        name,
        MetaData(),
        schema=schema,
        autoload_with=engine
    )

    # Create a bounded sample inside PostgreSQL.
    sample = select(
        *[table.c[name] for name in eligible]
    ).limit(SAMPLE_SIZE).subquery()

    expressions = [
        func.count().label("sample_rows")
    ]

    for i, name in enumerate(eligible):

        column = sample.c[name]
        role = profiles[name]["role"]

        expressions += [
            func.count(column).label(f"nonnull_{i}"),

            func.count(
                column.distinct()
            ).label(f"distinct_{i}")
        ]

        if role in ("numeric", "date"):

            expressions += [
                func.min(column).label(f"min_{i}"),
                func.max(column).label(f"max_{i}")
            ]

        if role == "numeric":

            expressions.append(
                func.avg(column).label(f"avg_{i}")
            )

        if role == "category_candidate":

            short_value = case(
                (func.length(column) <= 50, column),
                else_=None
            )

            expressions.append(
                func.array_agg(
                    short_value.distinct()
                ).label(f"values_{i}")
            )

    query = select(*expressions).select_from(sample)

    with engine.connect() as connection:

        connection.execute(
            text("SET LOCAL statement_timeout = '5s'")
        )

        row = connection.execute(
            query
        ).mappings().one()

    # Convert query results into column profiles.
    for i, name in enumerate(eligible):

        profile = profiles[name]
        role = profile["role"]

        nonnull = row[f"nonnull_{i}"]
        distinct = row[f"distinct_{i}"]

        profile.update({
            "sample_rows": row["sample_rows"],
            "null_count": row["sample_rows"] - nonnull,
            "distinct_count": distinct
        })

        if role in ("numeric", "date"):

            profile["min"] = row[f"min_{i}"]
            profile["max"] = row[f"max_{i}"]

        if role == "numeric":

            profile["average"] = row[f"avg_{i}"]

        if role in (
            "category_candidate",
            "text_candidate"
        ):

            low_cardinality = (
                0 < distinct <= MAX_CATEGORY_VALUES
                and (
                    distinct / max(nonnull, 1) <= 0.30
                    or (
                        role == "category_candidate"
                        and nonnull < 20
                    )
                )
            )

            profile["role"] = (
                "categorical"
                if low_cardinality
                else "text"
            )

            if (
                role == "category_candidate"
                and low_cardinality
            ):

                profile["observed_values"] = sorted(
                    value
                    for value in (
                        row[f"values_{i}"] or []
                    )
                    if isinstance(value, str)
                    and value.strip()
                )

    return profiles


if __name__ == "__main__":

    import json

    from rag.metadata import extract_metadata

    for table_info in extract_metadata():

        print(f"\nTable: {table_info['table']}")

        profiles = profile_table(table_info)

        print(
            json.dumps(
                profiles,
                indent=4,
                default=str
            )
        )