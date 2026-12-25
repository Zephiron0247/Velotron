import json
from pathlib import Path

# def load_golden (path: Path = Path("eval/golden_questions.json")) -> list[dict]:
#     return json.loads(path.read_text(encoding="utf-8")) # read the 50 test questions

# def evaluate (search_fn, name: str, k_values=(1,5,10)) -> dict:
#     golden=load_golden()    # the test questions
#     biggest=max(k_values)   # how many results we ask the search for 
#     hits={k:0 for k in k_values}    # counters: right card found within the top k
#     rr_total=0.0    # running total for the MRR score
#     misses=[]   # question where the right card wasn't found

#     for item in golden:
#         results = search_fn(item["question"], biggest)
#         if item["answer_id"] in results:        # go through each question
#             rank = results.index(item["answer_id"]) + 1     # ask the search
#             rr_total += 1 / rank        # was the right card found ?
#             for k in k_values:          # its position (1 = first place)
#                 if rank <= k:           # 1st place scores 1, 2nd 0.5, 3rd 0.33 ...
#                     hits[k] += 1        # update each "top k" counter
#         else:
#             misses.append(item)         # remember the failure

#     n = len(golden)
#     print(f"\n=== {name} on {n} questions ===")
#     for k in k_values:
#         print(f"Hit@{k}: {hits[k] / n:.1%}")     # share of questions with the right card in the top k
#     print(f"MRR : {rr_total / n:.2f}")      # average of the "how high up" scores
#     print(f"Missed (not in top {biggest}): {len(misses)}")

#     for item in misses[:5]:     # show the first 5 failures
#         print(f" {item['id']}: {item['question'][:70]}... (correct: {item['answer_id']})")
#     return {"hits": hits, "mrr": rr_total / n}      # return the numbers too, for later comparison 

GOLDEN = Path("eval/golden_questions.json")     # the default test file

def load_golden(path: Path = GOLDEN) -> list[dict]:
    return json.loads(path.read_text(encoding="utf-8"))     # read a test file

def evaluate(search_fn, name: str, golden_path: Path = GOLDEN,
             k_values = (1,5,10), quiet: bool=False) -> dict:
    golden = load_golden(golden_path)   # the questions
    biggest = max(k_values)             # how many results we ask the search for 
    hits = {k: 0 for k in k_values}     # right card found within the top k
    rr_total = 0.0                      # running total for MRR
    misses = []                         # questions we failed

    for item in golden:                                 # each question
        results = search_fn(item["question"], biggest)      # ask the search
        if item["answer_id"] in results:                 # found ?
            rank = results.index(item["answer_id"]) + 1     # position, 1 = first
            rr_total += 1 / rank
            for k in k_values:
                if rank <= k:
                    hits[k] += 1
                    ,bnnmbbm,mbm,
        ak;fhkjdajhnkjhndsf

        else:
            misses.append(item)

    n = len(golden)
    scores = {"hit": {k: hits[k] / n for k in k_values}, "mrr": rr_total / n}   # fractions this time
    if not quiet:                                       # print details unless asked to stay quiet
        print(f"\n=== {name} on {n} questions ===")
        for k in k_values:
            print(f"Hit@{k}: {scores['hit'][k]:.1%}")
        print(f"MRR     : {scores['mrr']:.2f}")
        print(f"Missed (not in top {biggest}): {len(misses)}")
        for item in misses[:5]:
            print(f" {item['id']}: {item['question'][:70]}... (correct: {item['answer_id']})")
    return scores

