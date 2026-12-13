from neo4j import GraphDatabase

from velotron.ingestion.graph import AUTH, URI

QUERY = ( 
    "MATCH (a:Clause)-[r:REFERS_TO]->(b:Clause) "       # a card, a pointer arrow, and the card it points to
    "WHERE a.id IN $ids AND b.placeholder IS NULL "     # only our found cards; skip empty-placeholder cards
    "RETURN a.id AS source, b.id AS target, r.context AS context"   # what we want back
)

class GraphExpander:
    def __init__(self):
        self.driver = GraphDatabase.driver(URI, auth=AUTH)      # Connect to neo4j

    def close(self) -> None:
        self.driver.close()

    def expand(self, ids: list[str], per_source: int = 3) -> list[dict]:
        with self.driver.session() as s:        # opens a session
            rows = s.run(QUERY, ids=ids).data() # run the question; we get a list of dictionaries back
        seen = set(ids)                         # cards we already have, so we don't add them again
        count = {}                              # how many links we have kept per source card
        links = []                              # the final extra cards
        for row in rows:                        # go through every arrow found
            src, tgt = row["source"], row["target"]
            if tgt in seen or count.get(src, 0) >= per_source:  # skip repeats and cards with too many links
                continue
            seen.add(tgt)                   # remember it
            count[src] = count.get(src, 0) + 1  # count it for its source
            links.append({"id": tgt, "from": src, "why": row["context"]})   # keep it, with the sentence that links them
        return links
        