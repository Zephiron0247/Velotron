from typing import TypedDict                        # lets us describe what the "slip" holds
from langgraph.graph import StateGraph, START, END  # the tools to draw our flow

class State(TypedDict): 
    question: str       # box 1: what the user asked
    cards: list[str]    # box 2: the cards we found
    answer: str         # box 3: the final answer

def find_cards(state: State) -> dict:               # person 1: find cards
    print("find_cards got:", state["question"])     # show what this person recieved
    return {"cards": ["card A", "card B"]}          # write 2 fake cards on the slip

def write_answer(state: State) -> dict:                                     # person 2 : writes the answer
    n = len(state["cards"])                                                 # count the cards person 1 left
    return {"answer": f"I used {n} cards to answer: {state['question']}"}   # write the answer

builder = StateGraph(State)                     # starts drawing a flow that uses our slip
builder.add_node("find_cards", find_cards)      # add person 1 to the flow
builder.add_node("write_answer", write_answer)  # add person 2 to the flow
builder.add_edge(START, "find_cards")           # arrow: start -> person 1
builder.add_edge("find_cards", "write_answer")  # arrow: person 1 -> person 2
builder.add_edge("write_answer", END)           # arrow: person 2 -> finish
graph = builder.compile()                       # lock the flow so we can run it
graph = builder.compile()                       

result = graph.invoke({"question": "What is T304?"})    # run it, giving only box 1
print(result)                                           # see the full slip at the end        