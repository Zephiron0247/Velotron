from pathlib import Path

import chromadb
import ollama

from velotron.ingestion.storage import load_clauses

EMBED_MODEL="nomic-embed-text"
CHROMA_PATH="data/chroma"   # where Chroma saves its database on disk
COLLECTION="clauses"        # the name of our "table" inside Chroma
MAX_CHARS=1200              # biggest size of one piece
BATCH=32                    # how many pieces we embed at once

def embed(texts: list[str]) -> list[list[float]]:
    return ollama.embed(model=EMBED_MODEL, input=texts)["embeddings"]   # one number list per text

def chunk_text(blocks: list[str], max_chars: int = MAX_CHARS) -> list[str]:
    pieces = []     # first, cut every block into slices of at most max_chars
    for block in blocks:
        for i in range(0, len(block), max_chars):
            pieces.append(block[i : i + max_chars])

    chunks, current = [], ""        # then glue small slices together, up to max_chars
    for piece in pieces:
        if current and len(current) + len(piece) > max_chars:       # would it overflow
            chunks.append(current)                  # close the current chunk
            current = ""                            # start a new one
        current += piece + "\n"                     # add the slice
    if current:     
        chunks.append(current)                      # don't forget the last chunk
    return chunks

def build_index(processed_dir: Path = Path("data/processed")) -> None:
    client = chromadb.PersistentClient(path=CHROMA_PATH)        # open (or create) the database on disk
    try:
        client.delete_collection(COLLECTION)        # start fresh if an old one exists
    except Exception:
        pass                                        # nothing to delete the first time
    col = client.create_collection(COLLECTION)      # make the empty collection

    ids, docs, metas = [], [], []                   # three parallel lists, one entry per piece
    for f in sorted(processed_dir.glob("*.json")):  # each book
        for c in load_clauses(f):                   # each card
            chunks = chunk_text([b.content for b in c.blocks]) or [""]      # its pieces (at least one)
            for n, chunk in enumerate (chunks):         # number the pieces 0, 1, 2 ...
                ids.append(f"{c.id}::{n}")              # unique id like 38.321-i90#5.4.4.0:.0  
                docs.append(f"{c.breadcrumb}\n{chunk}") # breadcrumb + the text
                metas.append({"clause_id": c.id})       # remember which card it belongs to
    print(len(docs), "pieces to embed")     

    for start in range(0, len(docs), BATCH):        # go through the pieces 32 at a time
        end = start + BATCH
        vectors = embed(["search_document: " + d for d in docs[start:end]]) # make the number lists
        col.add(ids=ids[start:end], embeddings=vectors,
                documents=docs[start:end], metadatas=metas[start:end])       # store them
        if (start // BATCH) % 20 == 0:              # print the progress now and then 
            print(f" {min(end, len(docs))}/{len(docs)}") # // for clean 10//10 = 1 while 10/10 = 1.0

class VectorSearch:
    def __init__(self):
        client=chromadb.PersistentClient(path=CHROMA_PATH)  # open the saved database
        self.col=client.get_collection(COLLECTION)      # grab our collection

    def search(self, question: str, k: int = 10) -> list[str]:
        vector = embed(["search_query: " + question])[0]    # number list for the question
        res = self.col.query(query_embeddings=[vector], n_results=k * 4)    # nearest pieces (extra, since pieces repeat cards)
        found = []                  # card ids, best first
        for meta in res["metadatas"][0]:        # go through the pieces in order
            cid = meta["clause_id"] 
            if cid not in found:    # skip cards we already have
                found.append(cid)  
        return found[:k]            # keep the best k cards