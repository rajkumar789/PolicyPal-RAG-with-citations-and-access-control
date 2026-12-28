import argparse

from app.retrieve import retrieve


GOLD = [
    ("How many days of annual leave do I get?", "Annual leave"),
    ("I'm ill, when do I need a doctor's note?", "Sick leave"),
    ("My account is locked out", "Password reset"),
    ("Someone stole my work computer", "Laptop loss"),
    ("What is the parental bereavement policy?", None),
]


def normalize_title(title):
    return " ".join(title.split()).casefold()


def evaluate(cases=GOLD, k=4, groups=frozenset({"all"})):
    if k < 1:
        raise ValueError("k must be at least 1")

    answerable = [(question, expected) for question, expected in cases if expected]
    unanswerable = [(question, expected) for question, expected in cases if not expected]
    hits = 0
    reciprocal_rank_sum = 0.0

    for question, expected in answerable:
        titles = [normalize_title(chunk["title"]) for chunk in retrieve(question, groups, k=k)]
        expected_title = normalize_title(expected)
        rank = next((i for i, title in enumerate(titles, start=1) if title == expected_title), None)
        if rank is not None:
            hits += 1
            reciprocal_rank_sum += 1 / rank

    empty_unanswerable = sum(not retrieve(question, groups, k=k) for question, _ in unanswerable)
    answerable_count = len(answerable)
    unanswerable_count = len(unanswerable)

    return {
        "k": k,
        "answerable_count": answerable_count,
        "hits": hits,
        "recall_at_k": hits / answerable_count if answerable_count else None,
        "mrr": reciprocal_rank_sum / answerable_count if answerable_count else None,
        "unanswerable_count": unanswerable_count,
        "empty_unanswerable": empty_unanswerable,
        "empty_unanswerable_rate": (
            empty_unanswerable / unanswerable_count if unanswerable_count else None
        ),
    }


def main():
    parser = argparse.ArgumentParser(description="Evaluate PolicyPal retrieval quality.")
    parser.add_argument("--k", type=int, default=4, help="number of retrieved chunks to evaluate")
    args = parser.parse_args()

    results = evaluate(k=args.k)
    recall = results["recall_at_k"]
    mrr = results["mrr"]
    empty_rate = results["empty_unanswerable_rate"]

    print(
        f"Recall@{results['k']}: {recall:.2f} "
        f"({results['hits']}/{results['answerable_count']} answerable questions)"
        if recall is not None
        else f"Recall@{results['k']}: n/a (no answerable questions)"
    )
    print(f"MRR: {mrr:.2f}" if mrr is not None else "MRR: n/a (no answerable questions)")
    if empty_rate is None:
        print("Empty retrieval for unanswerable questions: n/a (no unanswerable questions)")
    else:
        print(
            "Empty retrieval for unanswerable questions: "
            f"{results['empty_unanswerable']}/{results['unanswerable_count']} "
            f"({empty_rate:.0%})"
        )


if __name__ == "__main__":
    main()
