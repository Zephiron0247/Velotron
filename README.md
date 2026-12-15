# Velotron

Velotron is future

An offline assistant for telecom engineers. It reads 3GPP spec documents (the "rulebooks" of mobile networks), finds the right section for a question, and writes a short answer with a source next to every sentence. Everything runs on your own machine, with no cloud.

> Status: work in progress. Built step by step as a learning project.

## What works today

| Phase | What                                                               | Status      |
| ----- | ------------------------------------------------------------------ | ----------- |
| 0     | Project setup                                                      | Done        |
| 1     | Spec parser (Word file -> sections, tables, breadcrumbs)           | Done        |
| 2     | Graph in Neo4j (which section points to which)                     | Done        |
| 3     | Search: word search + meaning search + re-ranker + graph hop       | Done        |
| 4     | Answer with sources, and a citation checker                        | In progress |
| 5-11  | Log analysis, router, fact-check, UI, memory, fine-tune, packaging | Planned     |

## How the pieces fit

```
question -> search (top 5 sections) -> number them [1]..[5]
         -> small local AI writes an answer with [numbers]
         -> checker: is each [number] really backed by that section?
```

- **Search** has 4 layers: BM25 (exact words), vector search (meaning), a merge of the two (RRF), and a re-ranker that reads question and section together.
- **Checker** (so far) flags a sentence as `OK`, `WRONG_NUMBER`, `FAKE_NUMBER`, `NO_CITATION` or `NOT_SUPPORTED`. The AI also has to say "I cannot find this in the provided cards" when the sections do not answer the question.

## Search results (honest numbers)

Tested on 3 sets of questions (Hit@1 = right section in 1st place, Hit@5 = in the top 5):

| Setup              | Original 50 questions | Plain-words 25 | Keyword 25 |
| ------------------ | --------------------- | -------------- | ---------- |
| BM25               | 84% / 90%             | 4% / 16%       | 84% / 100% |
| Vector             | 84% / 100%            | 28% / 36%      | 84% / 100% |
| Hybrid             | 86% / 94%             | 12% / 32%      | 88% / 100% |
| Hybrid + re-ranker | 88% / 100%            | 28% / 52%      | 92% / 100% |

Notes:

- Everyday-wording questions are much harder. Some of those test questions are badly worded, so the real score is probably a bit higher.
- A "blend" idea (re-ranker and hybrid voting together) was tested and was worse, so it is not used.

## Setup (Windows, PowerShell)

1. Python 3.11, then:
   ```
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   pip install -e .
   ```
2. Install [Ollama](https://ollama.com), then:
   ```
   ollama pull nomic-embed-text
   ollama pull llama3.2:3b
   ```
3. Run Neo4j in Docker (needed only for the graph).
4. Download the Rel-18 specs TS 38.300, 38.321 and 38.331 from 3GPP and put the `.docx` files in `data/raw/specs/`. The specs are not in this repo.
5. Build the data:
   ```
   python scripts/ingest_specs.py
   python scripts/load_graph.py
   python scripts/build_index.py
   ```

## Project layout

```
src/velotron/ingestion/   read specs, find references, build the graph
src/velotron/retrieval/   BM25, vector, hybrid, re-ranker, graph hop, evaluation
src/velotron/agents/      numbering, answer writer, citation checker
eval/                     test questions
scripts/                  small runnable scripts
```

## License

MIT
