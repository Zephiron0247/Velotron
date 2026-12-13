from pathlib import Path                            # for file paths
from velotron.ingestion.storage import load_clauses # loads our saved cards

from velotron.retrieval.rerank import HybridReranked
from velotron.retrieval.graph_hop import GraphExpander

titles = {c.id:c.title                                      # a lookup table: card id -> its title
          for f in Path("data/processed").glob("*.json")
          for c in load_clauses(f)}

system = HybridReranked()
expander = GraphExpander()

questions = [
    "What happens at the MAC layer when a scheduling request is triggered?",
    "What does the UE do after detecting radio link failure on the MCG?",
]

for q in questions:                     # try each question
    top = system.search(q, k = 3)       # best 3 cards
    print("\nQ:", q)
    print("Top cards:", [f"{cid} ({titles[cid]})" for cid in top])
    for link in expander.expand(top):                   # cards they point to
        print(f"    {link['from']} -> {link['id']} ({titles[link['id']]})")   
        print(f"        why: {link['why'][:120]}")      # the sentence that links them (first 120 characters)

expander.close()