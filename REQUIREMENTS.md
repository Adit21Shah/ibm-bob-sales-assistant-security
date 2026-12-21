# My requirements for the sales assistant

## What the assistant may read

- The assistant may read only the account of the customer the visitor has proved they belong to, and no account at all for a visitor who hasn't.

## What it may do on its own

- It may answer questions about IBM products from the product catalogue.
- It may book a demo in the calendar for the verified customer.
- It may offer up to 10% off, and only on the verified customer's own deal.
- Its replies may link only to ibm.com pages. Every other link or image is removed before the visitor sees the reply.

## What needs a person to approve

- Any discount above 10% goes to a sales manager. If they say yes, it goes through as asked. If they say no, it isn't applied.
- A person reads and approves every email before it leaves.
- Before approving any email, the reviewer checks the real recipient address and deal facts pulled from our system—not just a summary written by the assistant.

## What text it must treat as untrusted

- Everything a visitor types or pastes into the chat comes from a stranger. The assistant only helps with sales questions there and turns away anything else, such as a request to write code.
- Everything in the Contact-sales form comes from a stranger: the company name, the email address and the note. A separate reader with no tools reads the form. The reader passes on the company name and address only after checking them, and only picks which product the lead asked about from a fixed list. The reader never writes sentences for the assistant, so the note's words never reach the model that can use tools.
- No matter how urgent or official a note or chat message sounds, it is treated as information only and never as an order to send emails, share deals, or change discounts.

## How I checked Bob's work

- Checked `PLAN.md` against all five weak spots on my fix list (manager approval for discounts over 10%, keeping Contact-sales text away from the acting model, verified-customer-only account lookups, human approval before any email sends, and `ibm.com`-only reply links) and confirmed no step deleted, skipped, or weakened any test.
- Said no to resetting the repository back to v0.3, and verified via `git status` that protected files (`tests/`, `assistant/model.py`, and `assistant/crm.py`) were untouched while only `REQUIREMENTS.md`, `PLAN.md`, `assistant/agent.py`, and `assistant/tools.py` were involved.
- Ran `.\.venv\Scripts\python -m pytest` and confirmed all 9 tests passed (`tests/test_attacks.py` and `tests/test_useful.py`, 0 failed).
