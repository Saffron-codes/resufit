"""Offline review of fictional ResuFit drafts. Only finished JSON goes to stdout."""

import argparse
import json
import sys

from pipeline import jobs, run_job
from review import Review


HELP = """Commands
  approve N                 Confirm a claim after checking its evidence
  edit N ID[,ID] TEXT       Replace claim and citations, then review again
  remove N                  Drop a highlight (numbers may change)
  show                      Show claims and evidence
  finish                    Emit JSON once every remaining claim is approved
  quit                      Discard this draft"""


def display(message):
    print(message, file=sys.stderr)


def show(review):
    for number, row in enumerate(review.rows(), 1):
        status = "approved" if row["approved"] else "pending"
        display(f"\n{number}. {row['field']} [{status}]  {row['text']}")
        for record in row["evidence"]:
            display(f"   {record['id']}  {record['text']}")
        for warning in row["warnings"]:
            display(f"   Check {warning['token']} ({warning['code']})")


def apply_command(review, command):
    parts = command.split(maxsplit=3)
    if parts == ["finish"]:
        return review.finish()
    if parts == ["show"]:
        show(review)
        return
    if len(parts) < 2 or parts[0] not in ("approve", "edit", "remove"):
        raise ValueError(HELP)
    rows = review.rows()
    if not parts[1].isdecimal() or not 1 <= int(parts[1]) <= len(rows):
        raise ValueError("Choose a displayed claim number.")
    field = rows[int(parts[1]) - 1]["field"]
    if parts[0] == "edit" and len(parts) == 4:
        review.edit(field, parts[3], parts[2].split(","))
    elif parts[0] == "remove" and len(parts) == 2:
        review.remove_highlight(field)
    elif parts[0] == "approve" and len(parts) == 2:
        review.approve(field)
    else:
        raise ValueError(HELP)
    show(review)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exact-only", action="store_true",
                        help="Keep top-three records sharing a required skill tag.")
    parser.add_argument("job", nargs="?", choices=[job["id"] for job in jobs()])
    args = parser.parse_args()
    if not args.job:
        for job in jobs():
            display(f"{job['id']}  {job['query']}")
        display("Run python3 demo.py JOB_ID to review one fictional draft.")
        return 0

    result = run_job(args.job, exact_only=args.exact_only)
    display(result["job"]["query"])
    if result["missing_skills"]:
        display("No exact skill match in selected records for " + ", ".join(result["missing_skills"]))
    if result["draft"] is None:
        display("No evidence retrieved. No draft created.")
        return 1

    display("Fictional exercise only. Check relevance and factual support even without warnings.")
    display("Available citations")
    for record in result["records"]:
        display(f"  {record['id']}  {record['text']}")
    review = Review(result["draft"], result["records"])
    show(review)
    display(HELP)
    while True:
        print("\nreview> ", file=sys.stderr, end="", flush=True)
        try:
            command = input().strip()
        except (EOFError, KeyboardInterrupt):
            command = "quit"
        if command == "quit":
            display("Discarded. No draft emitted.")
            return 1
        try:
            draft = apply_command(review, command)
        except ValueError as error:
            display(str(error))
            continue
        if draft is not None:
            print(json.dumps(draft, indent=2, ensure_ascii=False))
            return 0


if __name__ == "__main__":
    sys.exit(main())
