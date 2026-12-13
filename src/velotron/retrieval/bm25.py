import re
from pathlib import Path

from rank_bm25 import BM25Okapi

from velotron.ingestion.storage import load_clauses

def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())

class Bm25Search:
    def __init__(self, processed_dir: Path = Path("data/processed")):
        self.ids = []       # the id of each card in order
        documents = []      # one list of words per card
        for f in sorted(processed_dir.glob("*.json")): # go through each book
            for c in load_clauses(f):       # go through each card
                body = "\n".join(b.content for b in c.blocks)       # all its text and tables as one text
                self.ids.append(c.id)               # remember which card this is
                documents.append(tokenize(f"{c.title} {c.breadcrumb} {body}"))  # title + path + text, as words
        self.bm25 = BM25Okapi(documents)        # build the scoring index from all the cards

    def search(self, question: str, k:int = 10) -> list[str]:
        scores = self.bm25.get_scores(tokenize(question))   # score every card against the question
        best = sorted(range(len(scores)), key=lambda i : scores[i], reverse=True)[:k]     # positions of the k highest
        return [self.ids[i] for i in best]      # turn positions
        