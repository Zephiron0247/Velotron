from pathlib import Path

from sentence_transformers import CrossEncoder

from velotron.ingestion.storage import load_clauses     # loads our saved cards
from velotron.retrieval.hybrid import HybridSearch

RERANK_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"       # small, fast re-ranker (we can try bigger ones later)
MAX_CHARS = 2000        # how much of each card the re-ranker reads
RRF_K = 60              # the same smoothing constant as in the hybrid merge

class Reranker:
    def __init__(self, processed_dir: Path = Path("data/processed")):
        self.model = CrossEncoder(RERANK_MODEL)     # download (first time) and load the model
        self.text = {}          # card_id -> the text the model will read
        for f in sorted(processed_dir.glob("*.json")):              # each book 
            for c in load_clauses(f):                               # each card
                body = "\n".join(b.content for b in c.blocks)       # all its text and tables
                self.text[c.id] = f"{c.breadcrumb}\n{body}"[:MAX_CHARS]      # breadcrumb + text, cut to size

    def rerank(self, question: str, candidate_ids: list[str], k: int = 5, blend: bool = False) -> list[str]:
        pairs = [(question, self.text[cid]) for cid in candidate_ids]       # one (question, card) pair per candidate
        scores = self.model.predict(pairs)      # relevance score for each pair
        ranked = sorted(zip(candidate_ids, scores), key=lambda x: x[1], reverse=True)   # best score first
        by_model = [cid for cid, _ in ranked]   # the re-ranker's own order
        if not blend:                           
            return by_model[:k]                 # trust the re-ranker alone

        points = {}                                                         # blend: both opinions give points
        for ranking in (candidate_ids, by_model):                           # opinion 1: hybrid order, opinion 2: re-ranker order
            for rank, cid in enumerate(ranking, start=1):                   # position 1,2,3 ...
                points[cid] = points.get(cid, 0) + 1 / (RRF_K + rank)       # earlier positions = more points
        return sorted(points, key=points.get, reverse=True)[:k]             # highest total first


class HybridReranked:
    def __init__(self):
        self.hybrid = HybridSearch()    # step 1: the merged search
        self.reranker = Reranker()      # step 2: the careful re-render
        self.reranker = Reranker()

    def search(self, question: str, k: int = 10, pool: int = 20, blend: bool = False) -> list[str]:
        candidates = self.hybrid.search(question, pool)     # get the top 20 candidates
        return self.reranker.rerank(question, candidates, k, blend) # re-order them carefully, keep top k 