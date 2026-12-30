from collections import defaultdict, deque
from itertools import combinations

from rag.retrieval_store import fetch_schema_chunks


def find_path(graph, start, target, max_hops=3):

    queue = deque([[start]])
    visited = {start}

    while queue:

        path = queue.popleft()
        current = path[-1]

        if current == target:
            return path

        if len(path) - 1 >= max_hops:
            continue

        for neighbor in sorted(graph[current]):

            if neighbor not in visited:

                visited.add(neighbor)
                queue.append(path + [neighbor])

    return []


def link_schema(chunks, scope, root=None):

    required_tables = {
        table
        for chunk in chunks
        for table in chunk["metadata"].get("tables", [])
    }

    schema_chunks = fetch_schema_chunks(scope)

    if len(schema_chunks) > 512:
        raise ValueError("Authorized schema graph exceeds the local demo limit.")
    if len(required_tables) > 8:
        raise ValueError("Please narrow the question to fewer tables.")

    schema_by_table = {}

    for chunk in schema_chunks:

        for table in chunk["metadata"]["tables"]:
            schema_by_table[table] = chunk

    graph = defaultdict(set)
    relationships = []

    # Build the graph using real foreign keys
    for table, chunk in schema_by_table.items():

        foreign_keys = chunk["metadata"].get(
            "foreign_keys", []
        )

        for fk in foreign_keys:

            referred_schema = (
                fk.get("referred_schema")
                or table.split(".")[0]
            )

            target = (
                f"{referred_schema}.{fk['referred_table']}"
            )

            if target not in schema_by_table:
                continue

            source_columns = fk["constrained_columns"]
            target_columns = fk["referred_columns"]

            graph[table].add(target)
            graph[target].add(table)

            relationships.append({
                "from_table": table,
                "from_columns": source_columns,
                "to_table": target,
                "to_columns": target_columns
            })

    # Include required tables and intermediate tables
    selected_tables = required_tables.intersection(
        schema_by_table
    )

    missing_tables = required_tables - selected_tables
    unresolved_paths = []

    joins = []
    if selected_tables:
        start = root or sorted(selected_tables)[0]
        connected = {start}
        for target in sorted(selected_tables - {start}):
            if target in connected:
                continue
            path = find_path(graph, start, target)
            if not path:
                unresolved_paths.append([start, target])
                continue
            for left, right in zip(path, path[1:]):
                if right in connected:
                    continue
                edges = [fk for fk in relationships if {fk["from_table"], fk["to_table"]} == {left, right}]
                if len(edges) != 1:
                    unresolved_paths.append([left, right])
                    break
                joins.append(edges[0])
                connected.add(right)
            selected_tables.update(path)

    return {
        "tables": sorted(selected_tables),
        "joins": joins,
        "missing_tables": sorted(missing_tables),
        "unresolved_paths": unresolved_paths,
        "schema_chunks": [
            schema_by_table[table]
            for table in sorted(selected_tables)
        ]
    }