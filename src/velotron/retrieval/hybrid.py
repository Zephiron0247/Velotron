from velotron.retrieval.bm25 import Bm25Search
from velotron.retrieval.vector import VectorSearch

RRF_K = 60              #  standard smoothing constant for the merge formula

# RRF: Each list gives every card points based on its position 1/ (60 + position)
# and we add up the points from both lists. A card ranked high in both lists wins
# 60 softens the gap between the 1st position and 2nd position, we'll fine tune it later

class HybridSearch:
    def __init__(self):
        self.bm25 = Bm25Search()            # build the word search
        self.vector = VectorSearch()        # open the meaning search

    def search(self, question: str, k: int = 10, pool: int = 30) -> list[str]:
        rankings = [self.bm25.search(question, pool),       # list 1: top 30 by words
                    self.vector.search(question, pool)]     # list 2: top 30 by meaning

        scores = {}             # card id -> total points
        for ranking in rankings:
            for rank, cid in enumerate(ranking, start=1): # position 1,2,3 ...
                scores[cid] = scores.get(cid, 0) + 1 / (RRF_K + rank)   # add this list's points
        best = sorted(scores, key=scores.get, reverse=True)     # highest total first
        return best[:k]     # keep the top k 