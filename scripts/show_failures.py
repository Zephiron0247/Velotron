import json
from pathlib import Path

from velotron.retrieval.rerank import HybridReranked

system = HybridReranked()
golden = json.loads(Path("eval/golden_plain.json").read_text(encoding="utf-8"))

for item in golden[:12]:
    results = system.search(item["question"], k = 5)
    if item["answer_id"] in results:
        continue
    print("\nQ:", item["question"])             # the question
    print(" should find:", item["answer_id"])   # the clause we expected
    print(" we found  :", results[:3])          # what we actually returned