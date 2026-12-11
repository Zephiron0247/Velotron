import re
from pathlib import Path

from velotron.ingestion.references import AFTER_RE, BEFORE_RE, CLAUSE_GROUP, build_ref_map
from velotron.ingestion.storage import load_clauses

OLD_STYLE = re.compile(r"\b(?:sub)?clauses?\s+(\d+(?:\.\d+)*)", re.I)

for json_file in sorted(Path("data/processed").glob("*.json")):
    clauses = load_clauses(json_file)
    ref_map = build_ref_map(clauses)

    seen = 0
    matched = 0
    same_spec = 0
    other_spec = 0
    skipped = []
    missed = []

    for c in clauses:
        for b in c.blocks:
            if b.kind != "text":
                continue
            text = b.content

            starts = set()
            for m in CLAUSE_GROUP.finditer(text):
                matched += 1
                starts.add(m.start())
                bracket = AFTER_RE.match(text, m.end()) or BEFORE_RE.search(text[: m.start()])
                if not bracket:
                    same_spec += 1
                elif ref_map.get(int(bracket[1])) is None:
                    skipped.append(text[max(0, m.start() - 40): m.end() + 40].replace("\n", " "))
                else:
                    other_spec += 1

            for m in OLD_STYLE.finditer(text):
                seen += 1
                if m.start() not in starts:
                    missed.append(text[max(0, m.start() - 40): m.end() + 40].replace("\n"," "))


    print(f"\n{json_file.stem}") 
    print(f"  simple pattern saw    : {seen}")
    print(f"  our finder matched    : {matched}")
    print(f"      same spec         : {same_spec}")
    print(f"      other 3GPP spec   : {other_spec}")
    print(f"  skipped (unknown [n]) : {len(skipped)}")
    print(f"  missed by our finder  : {len(missed)}")

    for ex in skipped[:3]:
        print("   skipped:", ex)
    for ex in missed[:3]:
        print("   missed:", ex)