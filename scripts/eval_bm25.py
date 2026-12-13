from velotron.retrieval.bm25 import Bm25Search      # our word search
from velotron.retrieval.evaluate import evaluate    # our scorer

search = Bm25Search()                           # build the index 
evaluate(search.search, "BM25 (word search)")   # score it on the 50 questions