import time

from evaluation.questions import NEGATIVE, POSITIVE, SOURCE
from src.retriever import search_documents

THRESHOLD = 0.40   # keep equal to MAX_DISTANCE in src/retriever.py
TOP_K = 5
PAUSE_SECONDS = 1


def raw_search(question):
    # max_distance=2.0 disables the threshold so we can see true rankings
    return search_documents(question, n_results=TOP_K, max_distance=2.0)


def rank_of_expected(results, pages):
    for rank, r in enumerate(results, start=1):
        meta = r["metadata"]
        if meta["source"] == SOURCE and meta["page"] in pages:
            return rank, r["distance"]
    return None, None


def main():
    positives = [q for q in POSITIVE if q["pages"]]
    hit1 = hit3 = app_hits = 0
    reciprocal_ranks = []
    worst_good_distance = 0.0

    print("=== Questions the book can answer ===")
    for item in positives:
        results = raw_search(item["question"])
        rank, distance = rank_of_expected(results, item["pages"])

        if rank:
            reciprocal_ranks.append(1 / rank)
            hit1 += rank == 1
            hit3 += rank <= 3
            worst_good_distance = max(worst_good_distance, distance)
            app_hits += rank <= 3 and distance <= THRESHOLD
            status = "OK  " if rank <= 3 else "LOW "
            note = f"rank {rank}, distance {distance:.3f}"
        else:
            reciprocal_ranks.append(0)
            status = "MISS"
            top = results[0] if results else None
            note = (f"not in top {TOP_K}; top result was page "
                    f"{top['metadata']['page']}" if top else "nothing retrieved")

        print(f"[{status}] {item['question']}\n         expected pages {sorted(item['pages'])} -> {note}")
        time.sleep(PAUSE_SECONDS)

    print("\n=== Questions the book cannot answer ===")
    rejected = 0
    best_negative_distance = 2.0
    for question in NEGATIVE:
        results = raw_search(question)
        best = results[0]["distance"] if results else 2.0
        best_negative_distance = min(best_negative_distance, best)
        ok = best > THRESHOLD
        rejected += ok
        print(f"[{'OK  ' if ok else 'FAIL'}] {question}  (closest chunk distance {best:.3f})")
        time.sleep(PAUSE_SECONDS)

    n = len(positives)
    if n:
        print("\n=== Summary ===")
        print(f"Hit@1: {hit1}/{n}   Hit@3: {hit3}/{n}   MRR: {sum(reciprocal_ranks) / n:.2f}")
        print(f"Answers the app would actually see (top 3 and within {THRESHOLD}): {app_hits}/{n}")
    print(f"Unanswerable questions correctly rejected: {rejected}/{len(NEGATIVE)}")
    if n:
        print(f"Worst distance among correct hits: {worst_good_distance:.3f}")
    print(f"Best distance among unanswerable questions: {best_negative_distance:.3f}")

    if n:
        if best_negative_distance > worst_good_distance:
            margin = best_negative_distance - worst_good_distance
            print(f"This sample can be separated, but the margin is only {margin:.3f}.")
        else:
            print("No clean separation: some unanswerable questions score closer than answerable ones.")
        if worst_good_distance < THRESHOLD < best_negative_distance:
            print(f"The current threshold ({THRESHOLD}) sits inside that gap.")
        else:
            print(f"The current threshold ({THRESHOLD}) is NOT inside that gap.")


if __name__ == "__main__":
    main()