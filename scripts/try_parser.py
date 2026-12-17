# from pathlib import Path
# from velotron.ingestion.parser import parse_spec


# path = next(Path("data/raw/specs").rglob("38300*.docx"))
# clauses = parse_spec(path)

# print(len(clauses), "clauses")
# for c in clauses[10:16]:
#     print(c.level, c.number, c.title, "|", len(c.text), "paragraphs")

# from pathlib import Path
# from velotron.ingestion.parser import parse_spec

# path = next(Path("data/raw/specs").rglob("38300*.docx"))
# clauses = parse_spec(path)

# tables = [(c.number, b.content) for c in clauses for b in c.blocks if b.kind == "table"]
# print(len(clauses), "clauses,", len(tables), "tables")

# number, content = tables[0]
# print("First table is in clause", number)
# print(content[:400])

from pathlib import Path
from velotron.ingestion.parser import parse_spec

path = next(Path("data/raw/specs").rglob("38300*.docx"))
clauses = parse_spec(path, "38.300")

c = next(c for c in clauses if c.number == "4.3.1.1")
print(c.id, "| parent:", c.parent)
print(c.breadcrumb)
print(c.breadcrumb)

ids = {c.id for c in clauses}
print(len(ids), "unique ids out of", len(clauses), "clauses")