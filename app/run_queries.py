"""Run every query in the two .cypher files and save the answers to queries/results.txt."""
import re
import sys

from neo4j.exceptions import Neo4jError

from db import ROOT, connect

FOLDER = ROOT / "queries"
FILES = ["queries.cypher", "advanced.cypher"]


def parse(text):
    """Return (title, query) pairs. A query starts after '// Qn.' and ends with ';'."""
    queries, title, lines = [], None, []
    for line in text.splitlines():
        if re.match(r"// Q\d+\.", line):
            title = line[3:]
        elif title and line.strip() and not line.startswith("//"):
            lines.append(line)
            if line.rstrip().endswith(";"):
                queries.append((title, "\n".join(lines).rstrip(";")))
                title, lines = None, []
    return queries


def table(keys, records):
    rows = [[str(record[key]) for key in keys] for record in records]
    widths = [max(len(cell) for cell in column) for column in zip(keys, *rows)]

    def line(cells):
        return " | ".join(cell.ljust(width) for cell, width in zip(cells, widths))

    return "\n".join([line(keys), "-+-".join("-" * w for w in widths), *map(line, rows)])


def main():
    output, failed = [], 0
    with connect() as driver:
        queries = [pair for name in FILES
                   for pair in parse((FOLDER / name).read_text(encoding="utf-8"))]
        for title, query in queries:
            try:
                records, _, keys = driver.execute_query(query)
                result, status = table(keys, records), f"OK ({len(records)} rows)"
            except Neo4jError as error:
                result, status, failed = error.message, "FAILED", failed + 1
            print(f"{status:14} {title}")
            output.append(f"### {title}\n{query}\n\n{result}\n")
    results = FOLDER / "results.txt"
    results.write_text("\n".join(output), encoding="utf-8")
    print(f"\nAnswers saved to {results}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
