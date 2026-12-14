from velotron.agents.answer import write_answer
from velotron.agents.context import CardStore, build_context
from velotron.retrieval.rerank import HybridReranked

search = HybridReranked()
store = CardStore()

questions = [
    "What does the UE do when a scheduling request is triggered but not yet cancelled?",
    "what is the capital of France",                     # trick question
]

for q in questions:                         # try each question
    ids = search.search(q, k = 5)           # top 5 cards
    context, numbering = build_context(store, ids)      # number them
    print("\nQ:", q)                                    # show the question
    print("A:", write_answer(q, context))               # show the AI's answer
    print("MAP:", numbering)                            # number -> card id