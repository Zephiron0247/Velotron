from pathlib import Path

from velotron.retrieval.evaluate import evaluate        # our scorer
from velotron.retrieval.rerank import HybridReranked    # the full search chain
from functools import partial

system = HybridReranked()               # load everything once

SYSTEMS = {                             # every search we want to compare
    "BM25": system.hybrid.bm25.search,
    "Vector": system.hybrid.vector.search,
    "Hybrid": system.hybrid.search,
    "Hybrid+rerank": system.search,
    "Hybrid+rerank+blend": partial(system.search, blend=True),
}

SETS = {                                 # every test file
    "original": "eval/golden_questions.json",
    "plain_words": "eval/golden_plain.json",
    "keyword": "eval/golden_keyword.json",
}

print("Each cell: Hit@1 / Hit@5 / MRR\n")
print(f"{'':<15}" + "".join(f"{name:<24}" for name in SETS))    # header row
for sys_name, fn in SYSTEMS.items():            # one row per search
    cells = []
    for path in SETS.values():                  # one cell per test file
        s = evaluate(fn,sys_name, golden_path=Path(path), quiet=True)
        cells.append(f"{s['hit'][1]:.0%} / {s['hit'][5]:.0%} / {s['mrr']:.2f}")
    print(f"{sys_name:<15}" + "".join(f"{c:<24}" for c in cells))
