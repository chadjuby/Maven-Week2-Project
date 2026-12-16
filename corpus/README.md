# Copperline dataset

A **fictional** mid-size company that runs employer-sponsored education and wellness reimbursement programs. Every person, team, project, decision and incident is invented; tool names are real public products.

- `org.yaml`: the ground truth. 67 nodes and 129 relationships; each relationship names the document that states it.
- `docs/`: 21 documents written from the same facts: team pages, project briefs, decision records (ADRs), incident reviews and a meeting note.
- `verify.py`: checks every relationship is stated in its document and prints the expected answers for the graph questions.

Run `uv run python corpus/verify.py corpus` after any change.
