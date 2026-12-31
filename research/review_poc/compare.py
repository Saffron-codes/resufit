"""Compare submitted evidence against labels, independent of draft wording."""

from pipeline import CORPUS, load_corpus, select_records


def compare(path, exact_only):
    corpus = load_corpus(path)
    hits = total = extra = drafts = 0
    for job in corpus["jobs"]:
        picked = {record["id"] for record in select_records(corpus["records"], job, exact_only)}
        labels = set(job["relevant_ids"])
        hits += len(picked & labels)
        total += len(labels)
        extra += len(picked - labels)
        drafts += bool(picked)
        print(job["id"], "outside labels", sorted(picked - labels), "missed", sorted(labels - picked))
    print(f"{hits}/{total} relevant pairs, {extra} outside labels, {drafts} nonempty selections")


if __name__ == "__main__":
    for path in (CORPUS.with_name("corpus.json"), CORPUS):
        for filtered in (False, True):
            print(path.name, "exact-only" if filtered else "baseline")
            compare(path, filtered)
