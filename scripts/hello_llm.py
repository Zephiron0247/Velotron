import ollama

reply = ollama.chat(
    model="llama3.2:3b",
    messages=[{"role":"user","content": "In one sentence, what is a cell tower?"}],
)
print(reply["message"]["content"])