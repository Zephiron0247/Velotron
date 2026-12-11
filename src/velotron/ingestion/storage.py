import json
from dataclasses import asdict
from pathlib import Path

from velotron.ingestion.parser import Block, Clause

def save_clauses(clauses: list[Clause], out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    data = [{**asdict(c), "id": c .id} for c in clauses]
    out_path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
    )

def load_clauses(path: Path) -> list[Clause]:
    data = json.loads(path.read_text(encoding="utf-8"))
    clauses = []
    for d in data:
        d.pop("id")
        d["blocks"] = [Block(**b) for b in d["blocks"]]
        clauses.append(Clause(**d))
    return clauses