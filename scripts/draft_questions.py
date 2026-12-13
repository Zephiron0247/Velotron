import json
import random
from pathlib import Path 

import ollama

from velotron.ingestion.storage import load_clauses

MODEL = "llama3.2:3b"
PER_SPEC=20
random.seed(42)

# the instruction we give the AI for every clause
PROMPT = """You are a telecom engineer. Below is a section of a 3GPP specification.
Write ONE question that this section answers.
Rules:
- Do not mention clause numbers or the words "section" or "specification".
- Do not copy long phrases from the text; use your own words.
- Output only the question, nothing else.

TEXT:
{text}
"""

drafts = [] #finished questions go here

for f in sorted(Path("data/processed").glob("*.json")):
    clauses = load_clauses(f)
    candidates = []
    for c in clauses:   # look at every card
        text = "\n".join(b.content for b in c.blocks if b.kind == "text")   # its paragraphs as one text
        if c.number and 300 <= len(text) <= 1500 and "Void" not in c.title:
            candidates.append((c, text))

    for c, text in random.sample(candidates, min(PER_SPEC, len(candidates))):
        reply = ollama.chat(model=MODEL,    # ask the AI...
                            messages=[{"role": "user", "content": PROMPT.format(text=text)}])
        question = reply["message"]["content"].strip()  # ... and take its answer, trimmed
        drafts.append({"question": question, "answer_id": c.id, "breadcrumb": c.breadcrumb})    # save it with the right clause
        print(c.id, "->", question)           # show progress

out = Path("eval/draft_questions.json")     # where to save
out.parent.mkdir(exist_ok=True)             # create the folder if missing
out.write_text(json.dumps(drafts, indent=2, ensure_ascii=False), encoding="utf-8")      # write the file 
print(f"Saved {len(drafts)} draft questions to {out}")      # done