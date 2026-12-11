import re
from pathlib import Path 

from velotron.ingestion.storage import load_clauses

PATTERNS = {
    "clause number": re.compile(r"\b(?:sub)?clauses?\s+(\d+(?:\.\d+)*)", re.I),
    "[n] reference": re.compile(r"\[(\d+)\]"),
    "TS/TR mention": re.compile(r"\b(?:TS|TR)\s*(\d{2}\.\d{3})"),
    "clause x of [n]": re.compile(
        r"\bclauses?\s+(\d+(?:\.\d+)*)\s+of\s+(?:TS\s+\d{2}\.\d{3}\s+)?\[(\d+)\]", re.I
    ),
}

for json_file in sorted(Path("data/processed").glob("*.json")):
    clauses = load_clauses(json_file)
    print("\n=====", json_file.stem, "=====")

    for name, pattern in PATTERNS.items():
        hits = []
        for c in clauses:
            for b in c.blocks:
                if b.kind !=  "text":
                    continue
                for m in pattern.finditer(b.content):
                    start = max(0, m.start() - 30)
                    hits.append(b.content[start : m.end() + 30])

        print(f"\n{name}: {len(hits)} matches")
        for h in hits[:4]:
            print("   ...", h.replace("\n", " "), "...")