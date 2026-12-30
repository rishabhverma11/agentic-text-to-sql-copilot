def validate_knowledge(knowledge, metadata):

    schema = {
        table["table"]: {
            column["name"]: column["type"].upper()
            for column in table["columns"]
        }
        for table in metadata
    }

    for entries in (knowledge.business_glossary, knowledge.semantic_layer):
        ids = [entry.id for entry in entries]
        if len(ids) != len(set(ids)):
            raise ValueError("Duplicate business knowledge IDs")

    # Validate business glossary table references
    for item in knowledge.business_glossary:

        for table in item.tables:

            if table not in schema:
                raise ValueError(
                    f"Unknown table: {table}"
                )

    # Validate semantic rules
    for rule in knowledge.semantic_layer:

        if rule.table not in schema:
            raise ValueError(
                f"Unknown table: {rule.table}"
            )

        columns = schema[rule.table]

        if rule.column is not None:
            if rule.column not in columns:
                raise ValueError(
                    f"Rule '{rule.id}': "
                    f"Column '{rule.column}' does not exist "
                    f"in table '{rule.table}'. "
                    f"Available columns: {list(columns.keys())}"
                )

        if rule.date_column is not None:
            if rule.date_column not in columns:
                raise ValueError(
                    f"Rule '{rule.id}': "
                    f"Date column '{rule.date_column}' does not exist "
                    f"in table '{rule.table}'. "
                    f"Available columns: {list(columns.keys())}"
                )
                

            if not columns[rule.date_column].startswith(
                ("DATE", "TIMESTAMP")
            ):
                raise ValueError(
                    "Expected a date or timestamp column"
                )

        for condition in rule.filters:

            if condition.column not in columns:
                raise ValueError(
                    f"Unknown filter: {condition.column}"
                )

        if rule.kind == "metric":

            if rule.aggregation is None:
                raise ValueError(
                    "Metric requires an aggregation"
                )

            if rule.aggregation in ("SUM", "AVG"):

                if rule.column is None:
                    raise ValueError(
                        "Numeric metric requires a column"
                    )

                numeric_types = (
                    "INTEGER", "BIGINT", "SMALLINT",
                    "NUMERIC", "DECIMAL", "REAL",
                    "FLOAT", "DOUBLE"
                )

                if not columns[rule.column].startswith(
                    numeric_types
                ):
                    raise ValueError(
                        "SUM and AVG require numeric columns"
                    )

        if rule.kind == "filter":

            if (
                rule.aggregation is not None
                or rule.column is not None
                or not rule.filters
            ):
                raise ValueError(
                    "Invalid filter rule"
                )

    print("Knowledge schema validation successful")