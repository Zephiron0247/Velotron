from velotron.agents.context import CardStore, build_context
from velotron.retrieval.rerank import HybridReranked

search = HybridReranked()                                   # load the search once
store = CardStore()                                         # load all cards once

question = "What does the UE do when a scheduling request is triggered but not yet cancelled ?"
ids = search.search(question, k=3)                          # top 3 cards (small AI = few cards)
context, numbering = build_context(store, ids)              # number them

print(context)                                              # what the AI will read
print("\nMAP: ", numbering)                                 # number -> card id
print("\nSize: ", len(context), "characters")               # how big the prompt is