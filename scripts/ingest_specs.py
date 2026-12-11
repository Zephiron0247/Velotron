import re
from pathlib import Path

from velotron.ingestion.parser import parse_spec
from velotron.ingestion.storage import load_clauses, save_clauses

RAW = Path("data/raw/specs")
OUT = Path("data/processed")

def spec_id_from(path: Path) -> str:
    m = re.match(r"(\d{2})(\d{3})-(\w+)", path.stem)
    return f"{m[1]}.{m[2]}-{m[3]}" if m else path.stem

for path in sorted(RAW.rglob("*.docx")):
    spec_id = spec_id_from(path)
    clauses = parse_spec(path, spec_id)

    out_file = OUT / f"{spec_id}.json"
    save_clauses(clauses, out_file)
    assert load_clauses(out_file) == clauses, "save/load round trip failed!"

    tables = sum(1 for c in clauses for b in c.blocks if b.kind == "table")
    empty = sum(1 for c in clauses if not c.blocks)
    unique = len({c.id for c in clauses})
    print(f"{spec_id}: {len(clauses)} clauses, {tables} tables, "
          f"{empty} without text, {unique} unique ids")
    no_number = [c.title for c in clauses if not c.number]
    dash = [t for t in no_number if t.startswith("-")]
    others = [t for t in no_number if not t.startswith("-")]
    print(f"  unnumbered: {len(dash)} dash-style (normal), {len(others)} others, e.g. {others[:5]}")