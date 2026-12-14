from velotron.agents.answer import write_answer         # the writer
from velotron.agents.check import check_answer          # the checker
from velotron.agents.context import CardStore, build_context    # numbering
from velotron.retrieval.rerank import HybridReranked    # our search

search = HybridReranked()                # load search once
store = CardStore()                     # load cards once

q = "What does the UE do when a scheduling request is triggered but not yet cancelled?"
ids = search.search(q, k=5)              # top 5 cards
context, numbering = build_context(store, ids)      # number them
answer = write_answer(q, context)         # AI writes the answer
print("ANSWER:", answer)                  # show it 

for r in check_answer(answer, numbering, store):        # check each sentence
    print(r)                                            # show the verdict 