from velotron.retrieval.hybrid import HybridSearch
from velotron.retrieval.evaluate import evaluate

hybrid = HybridSearch()         # loads both searches once
evaluate(hybrid.bm25.search, "BM25 (word search)")      # score each one on the same 50 questions
evaluate(hybrid.vector.search, "Vector (meaning search)")
evaluate(hybrid.search, "Hybrid (BM25 + Vector)")