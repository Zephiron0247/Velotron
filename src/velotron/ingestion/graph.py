from pathlib import Path

from neo4j import GraphDatabase

from velotron.ingestion.references import build_ref_map, find_references, target_id
from velotron.ingestion.storage import load_clauses

URI="bolt://localhost:7687"
AUTH=("neo4j","velotron123")

def load_graph(processed_dir: Path = Path("data/processed")) -> None:
    specs = {f.stem: load_clauses(f) for f in sorted (processed_dir.glob("*.json"))}
    loaded = {spec_id.split("-")[0]: spec_id for spec_id in specs}

    cards = []
    child_links = []
    pointers = []

    for spec_id, clauses in specs.items():
        for c in clauses:
            text = "\n".join(b.content for b in c.blocks)
            cards.append({"id": c.id, "spec": c.spec, "number": c.number,
                          "title": c.title, "level": c.level,
                          "breadcrumb": c.breadcrumb, "text": text})

            if c.parent:
                child_links.append({"id": c.id, "parent": c.parent})

        ref_map = build_ref_map(clauses)
        for r in find_references(clauses, spec_id, ref_map):
            tid = target_id(r, loaded)
            if tid is None:
                tid = f"{r.target_spec}#{r.target_number}"
            pointers.append({"source": r.source, "target": tid,
                             "spec": r.target_spec,"number": r.target_number,
                             "context": r.context})

    driver = GraphDatabase.driver(URI, auth=AUTH)
    with driver.session() as s:
        s.run("CREATE CONSTRAINT clause_id IF NOT EXISTS "
              "FOR (c:Clause) REQUIRE c.id IS UNIQUE")

        s.run("UNWIND $rows AS row "
              "MERGE (c:Clause {id: row.id}) "
              "SET c.spec = row.spec, c.number = row.number, c.title = row.title, "
              "c.level = row.level, c.breadcrumb = row.breadcrumb, c.text = row.text",
              rows=cards)

        s.run("UNWIND $rows AS row "
              "MATCH (c:Clause {id: row.id}), (p:Clause {id: row.parent}) "
              "MERGE (c)-[:CHILD_OF]->(p)",   # draw the arrow child -> parent
              rows=child_links)
        
        s.run("UNWIND $rows AS row "
              "MATCH (a:Clause {id: row.source}) "
              "MERGE (b:Clause {id: row.target}) "
              "ON CREATE SET b.placeholder = true, b.spec = row.spec, b.number = row.number "
              "MERGE (a)-[r:REFERS_TO]->(b) "     # draw the arrow
              "SET r.context = row.context",
              rows=pointers)
    driver.close()
    print(f"Loaded {len(cards)} cards, {len(child_links)} CHILD_OF arrows, {len(pointers)} pointers")
