from velotron.retrieval.rerank import HybridReranked

QUESTION="What happens at the MAC layer when a scheduling request is triggered ?"
TARGET="38.321-i90#5.4.4"           # the card we expect to see

system = HybridReranked()           # load everything once
lists = {
    "BM25": system.hybrid.bm25.search(QUESTION, 50),
    "Vector": system.hybrid.vector.search(QUESTION, 50),
    "Hybrid": system.hybrid.search(QUESTION, 50),
    "Hybrid + rerank": system.search(QUESTION, 20), 
}
for name, ids in lists.items():                                     # one line per stage
    rank = ids.index(TARGET) + 1 if TARGET in ids else "not found"  # where the target sits
    print(f"{name:<15} rank: {rank!s:<10} first 3: {ids[:3]}")