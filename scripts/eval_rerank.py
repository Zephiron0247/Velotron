from velotron.retrieval.rerank import HybridReranked
from velotron.retrieval.evaluate import evaluate

system = HybridReranked()       # loads everything once 
evaluate(system.hybrid.search, "Hybrid (before re-ranking)")        # score before the re-ranker
evaluate(system.search, "Hybrid + re-ranker")       # score after