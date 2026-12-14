import re               # for finding words and [numbers]

from velotron.agents.context import CardStore       # to read card text

ABSTAIN = "I cannot find this in the provided cards" # the "I don't know" sentence from our rules
CITE = re.compile(r"\[(\d+)\]")         # finds [1], [2], .. 
MATCH = 0.7                             # "70% of the words found" counts as a match (a first guess)

def words(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]{3,}", text.lower()))       # lowercase words of 3+ letters or digits

def split_sentences(answer: str) -> list[str]:
    parts = re.split(r"(?<=[.?])\s+(?!\[)|\n+", answer)         # cut at ". " or new lines, but not before a [number]
    return[p.strip() for p in parts if p and p.strip()]         # drop empty pieces

def check_answer(answer: str, numbering: dict[int, str], store: CardStore) -> list[dict]:
    card_words = {n: words(store.text_of(cid)) for n, cid in numbering.items()}     # words of each card
    results = []

    for sentence in split_sentences(answer):
        if ABSTAIN in sentence:
            results.append({"sentence": sentence, "status": "ABSTAIN"})
            continue
        cited = [int(x) for x in CITE.findall(sentence)]    # the numbers the AI wrote
        mine = words(CITE.sub("", sentence))    # sentence words, without the [numbers]
        if not mine:
            continue
        scores = {n:len(mine & w) / len(mine) for n, w in card_words.items()}       # share of words found in each card
        best = max(scores, key=scores.get)      # the card that matches the sentence best
        if not cited:
            status="NO_CITATION"    # no number at all
        elif any(n not in numbering for n in cited):
            status = "FAKE_NUMBER"  # a number we never gave
        elif scores[cited[0]] >= MATCH:
            status = "OK"           # the cited card
        elif scores[best] >= MATCH:
            status = "WRONG_NUMBER" # true, but another card says it
        else:
            status = "NOT_SUPPORTED"    # no card says this
        results.append({"sentence": sentence, "cited": cited, "best": best,
                        "score": round(scores[best], 2), "status": status})
    return results
        
