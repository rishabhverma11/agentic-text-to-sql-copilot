from collections import Counter

import sqlglot
from sqlglot import exp
from agent.settings import MAX_ROWS


class SQLValidationError(ValueError):
    pass


ALLOWED_NODES = set("""
Select From Table TableAlias Identifier Column Alias Join Where
Group Limit Literal Boolean Neg Paren And EQ NEQ GT GTE LT LTE
Sum Avg Count Min Max Star
""".split())


OPERATORS = {
    exp.EQ: "=",
    exp.NEQ: "!=",
    exp.GT: ">",
    exp.GTE: ">=",
    exp.LT: "<",
    exp.LTE: "<="
}


AGGREGATIONS = {
    "SUM": exp.Sum,
    "AVG": exp.Avg,
    "COUNT": exp.Count,
    "MIN": exp.Min,
    "MAX": exp.Max
}


def require(condition, message):

    if not condition:
        raise SQLValidationError(message)


def split_and(node):

    if isinstance(node, exp.Paren):
        return split_and(node.this)

    if isinstance(node, exp.And):

        return (
            split_and(node.this)
            + split_and(node.expression)
        )

    return [node]

def validate_sql(sql, plan):

    require(
        isinstance(sql, str)
        and 0 < len(sql.strip()) <= 4000,
        "Missing or oversized SQL."
    )

    # 1. Parse SQL and validate its operation.

    try:
        statements = sqlglot.parse(
            sql,
            read="postgres"
        )

    except sqlglot.errors.SqlglotError:

        raise SQLValidationError(
            "SQL parsing failed."
        ) from None

    require(
        len(statements) == 1
        and isinstance(statements[0], exp.Select),
        "Exactly one SELECT statement is required."
    )

    query = statements[0]

    for node in query.walk():

        require(
            type(node).__name__ in ALLOWED_NODES
            and not node.comments,
            f"Unsupported SQL construct: {type(node).__name__}."
        )

    require(
        not any(
            value for key, value in query.args.items()
            if key not in {
                "expressions", "from_", "joins",
                "where", "group", "limit"
            }
        ),
        "Unsupported SELECT option."
    )

    # 2. Validate tables and create alias mapping.

    aliases = {}

    for table in query.find_all(exp.Table):

        name = f"{table.db}.{table.name}"

        alias = table.alias_or_name

        require(
            not table.catalog
            and name in plan["tables"],
            "Table is outside the validated plan."
        )

        require(
            bool(table.alias) and alias not in aliases
            and name not in aliases.values(),
            "Duplicate table or alias."
        )

        require(
            not table.args.get("alias")
            or not table.args["alias"].args.get("columns"),
            "Table column renaming is not permitted."
        )

        require(
            not any(
                value for key, value in table.args.items()
                if key not in {
                    "this", "db", "alias", "catalog"
                }
            ),
            "Unsupported table option."
        )

        aliases[alias] = name

    require(
        set(aliases.values()) == set(plan["tables"]),
        "SQL table set differs from the plan."
    )

    # Convert alias-based columns to physical columns.

    def resolve(column):

        require(
            isinstance(column, exp.Column)
            and column.table in aliases
            and not column.db
            and not column.catalog,
            "Use qualified column aliases."
        )

        return f"{aliases[column.table]}.{column.name}"

    # 3. Validate selected columns and aggregation.

    expressions = [
        item.this if isinstance(item, exp.Alias)
        else item
        for item in query.expressions
    ]

    metric = plan["metric"]

    if metric:

        require(
            len(expressions) == len(plan["group_by"]) + 1,
            "Incorrect aggregate projection."
        )

        require(
            [resolve(item) for item in expressions[:-1]]
            == plan["group_by"],
            "Projection dimensions differ from the plan."
        )

        aggregate = expressions[-1]

        require(
            type(aggregate)
            is AGGREGATIONS.get(metric["aggregation"]),
            "Wrong aggregation function."
        )

        require(
            not any(
                value for key, value in aggregate.args.items()
                if key not in {"this", "big_int"}
            ),
            "Unexpected aggregate argument."
        )

        if metric["column"] is None:

            require(
                isinstance(aggregate, exp.Count)
                and isinstance(aggregate.this, exp.Star)
                and not any(aggregate.this.args.values()),
                "Expected COUNT(*)."
            )

        else:

            require(
                resolve(aggregate.this) == metric["column"],
                "Wrong metric column."
            )

    else:

        require(
            [resolve(item) for item in expressions]
            == plan["select_columns"],
            "Selected columns differ from the plan."
        )

    group = query.args.get("group")

    require(
        group is None or not any(
            value for key, value in group.args.items()
            if key != "expressions"
        ),
        "Unsupported GROUP BY option."
    )

    actual_group = (
        [resolve(item) for item in group.expressions]
        if group else []
    )

    require(
        actual_group == plan["group_by"],
        "GROUP BY differs from the plan."
    )

    # 4. Validate the exact filter conditions.

    expected_filters = Counter(
        (
            item["column"],
            item["operator"],
            exp.convert(item["value"]).sql(dialect="postgres")
        )
        for item in plan["filters"]
    )

    actual_filters = Counter()

    where = query.args.get("where")

    if where:

        for condition in split_and(where.this):

            require(
                type(condition) in OPERATORS,
                "Unsupported filter operator."
            )

            value = condition.expression

            require(
                isinstance(value, (exp.Literal, exp.Boolean))
                or (
                    isinstance(value, exp.Neg)
                    and isinstance(value.this, exp.Literal)
                    and not value.this.is_string
                ),
                "Filter must use a literal value."
            )

            actual_filters[(
                resolve(condition.this),
                OPERATORS[type(condition)],
                value.sql(dialect="postgres")
            )] += 1

    require(
        actual_filters == expected_filters,
        "Missing, extra or incorrect filter."
    )

    # 5. Validate foreign-key relationships.

    expected_joins = Counter()

    for join in plan["joins"]:

        require(
            len(join["from_columns"])
            == len(join["to_columns"]) == 1,
            "Only single-column foreign keys are supported."
        )

        expected_joins[tuple(sorted((
            f"{join['from_table']}.{join['from_columns'][0]}",
            f"{join['to_table']}.{join['to_columns'][0]}"
        )))] += 1

    actual_joins = Counter()

    source = query.args.get("from_")

    require(
        source is not None
        and isinstance(source.this, exp.Table),
        "A physical source table is required."
    )

    seen = {source.this.alias_or_name}

    for join in query.args.get("joins", []):

        require(
            isinstance(join.this, exp.Table)
            and join.args.get("kind") in (None, "INNER")
            and not any(
                value for key, value in join.args.items()
                if key not in {"this", "on", "kind"}
            ),
            "Only simple INNER joins are supported."
        )

        condition = join.args.get("on")

        require(
            isinstance(condition, exp.EQ),
            "Join must use an approved equality."
        )

        pair = tuple(sorted((
            resolve(condition.this),
            resolve(condition.expression)
        )))

        new_alias = join.this.alias_or_name

        endpoints = {
            condition.this.table,
            condition.expression.table
        }

        require(
            new_alias in endpoints
            and len(endpoints) == 2
            and (endpoints - {new_alias}).issubset(seen),
            "Join must connect to an existing table."
        )

        seen.add(new_alias)

        actual_joins[pair] += 1

    require(
        actual_joins == expected_joins,
        "Incorrect join relationship."
    )

    # 6. Apply a server-controlled maximum row limit.

    limit = query.args.get("limit")

    if limit:

        require(
            isinstance(limit.expression, exp.Literal)
            and limit.expression.is_int
            and int(limit.expression.this) > 0,
            "LIMIT must be a positive integer."
        )

    return query.limit(MAX_ROWS + 1).sql(dialect="postgres")
