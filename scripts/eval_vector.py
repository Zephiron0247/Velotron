from velotron.retrieval.vector import VectorSearch
from velotron.retrieval.evaluate import evaluate 

evaluate(VectorSearch().search, "Vector (meaning search)")      # score it on the same 50 questions