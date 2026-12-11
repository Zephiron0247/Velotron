from collections import Counter
from pathlib import Path

from velotron.ingestion.references import build_ref_map, find_references, target_id
from velotron.ingestion.storage import load_clauses

specs = {f.stem: load_clauses(f) for f in sorted(Path("data/processed").glob("*.json"))}
loaded = {spec_id.split("-")[0]: spec_id for spec_id in specs}
all_ids = {c.id for clauses in specs.values() for c in clauses}

for spec_id, clauses in specs.items():
    ref_map = build_ref_map(clauses)
    refs = find_references(clauses, spec_id, ref_map)

    resolved = [r for r in refs if target_id(r, loaded) in all_ids]
    outside = Counter(r.target_spec for r in refs if r.target_spec not in loaded)
    broken = [r for r in refs if r.target_spec in loaded and target_id(r, loaded) not in all_ids]

    print(f"\n{spec_id}: {len(refs)} references found")
    print(f"  resolved to a clause we have : {len(resolved)}")
    print(f"  point to specs we don't have : {sum(outside.values())}  {outside.most_common(5)}")
    print(f"  broken (spec known, clause not found): {len(broken)}")

    for r in broken[:5]:
        print("   ", r.source, "->", r.target_spec, r.target_number, "|", r.context)