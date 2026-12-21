from pathlib import Path        # for file paths

from velotron.ingestion.storage import load_clauses     # loads our saved cards

MAX_CARD_CHARS = 1500       # so small AI model is not overloaded

class CardStore:
    def __init__(self, processed_dir: Path = Path("data/processed")):
        self.cards = {}                                 # card id -> the full card
        for f in sorted(processed_dir.glob("*.json")):  # each saved book 
            for c in load_clauses(f):                   # each card in that book      
                self.cards[c.id] = c                    # remember it by its id

    def text_of(self, card_id: str) -> str:
        c = self.cards[card_id]                         # find the card
        body = "\n".join(b.content for b in c.blocks)   # join all its text and tables
        return f"{c.breadcrumb}\n{body}"[:MAX_CARD_CHARS] # breadcrumb + text, cut to size


def build_context(store: CardStore, card_ids: list[str]) -> tuple[str, dict[int, str]]:
    parts = []                                           # the numbered cards, as text
    numbering = {}                                       # the map: number -> card_id
    for n, cid in enumerate(card_ids, start=1):          # numbers start at 1, not 0 
        numbering[n] = cid
        parts.append(f"[{n}]({cid})\n{store.text_of(cid)}")    # "[2] (id)" then the text
        abcdef 
    return "\n\n".join(parts), numbering                  # one big block + the map

