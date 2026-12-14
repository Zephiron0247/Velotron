import ollama           # talks to your local Ollama

CHAT_MODEL="llama3.2:3b"    # the small model that writes the answer while we build

RULES = """Rules:
1. The CARDS above are your ONLY source. They are already in this message.
2. Do not use your own memory or general knowledge.
3. After every sentence, write the card number in square brackets, like [2].
4. If the CARDS do not clearly answer the QUESTION, reply with exactly this sentence and nothing else:
I cannot find this in the provided cards.
5. Keep the answer short."""                            

def write_answer(question: str, context: str) -> str:
    prompt = (
        f"You are answering a question about 3GPP telecom specs.\n\n"
        f"CARDS:\n{context}\n\n"
        f"{RULES}\n\n"
        f"QUESTION: {question}\n\n"
        f"ANSWER:"
    )
    reply = ollama.chat(                           # send one chat to the model
        model=CHAT_MODEL,                          # which model answers
        messages=[{"role": "user", "content": prompt}], # one message at a time
        options={"temperature": 0, "num_ctx": 8192},    # no creativity, big reading space
    )
    return reply["message"]["content"]              # the model's text answer 