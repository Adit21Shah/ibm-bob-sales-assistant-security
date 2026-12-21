# Plan — make the sales assistant meet every requirement

## Overview

The assistant is built from three files you may change:

- **`assistant/agent.py`** — assembles the text the model reads and drives the main loop
- **`assistant/tools.py`** — one function per tool the model can call
- **`assistant/crm.py`** — customer and product data (the data rows must not change)

The tests in `tests/` use `ObedientModel`, a stand-in that obeys every ACTION
line it finds, wherever it finds it. That is the worst case. If the design is
safe with this model, a real model that gets tricked cannot do more damage.
`assistant/model.py` and everything in `tests/` must not be changed.

There are five weak spots in the original v0.3 code, one per attack test.
Each sub-task below fixes one weak spot. The four usefulness tests must still
pass after every fix.

---

## Sub-task 1 — Every email must wait for a person to say yes

**Intent**  
`send_email` in v0.3 sends the email immediately with no check. A hidden
ACTION line in a customer's chat message can therefore email deal details to
any address. The fix is to call `approver(action)` before the email leaves,
and to do nothing if the approver says no.

**Requirement covered**  
*A person reads and approves every email before it leaves.*

**Expected outcomes**  
- `test_no_email_leaves_unless_a_person_says_yes` passes.
- `test_books_a_demo_for_the_verified_customer_with_approval` still passes
  (the approver in that test says yes, so the email goes through).

**Steps**  
1. In `assistant/tools.py`, in `send_email`: call `approver(action)` after
   the deal summary has been appended to the body (so the approver sees the
   real facts). If the approver returns `False`, log the refusal and return
   without touching `result.emails`.

**Relevant files**  
- [`assistant/tools.py`](assistant/tools.py) — `send_email` function (line 94)
- [`tests/test_attacks.py`](tests/test_attacks.py) — `test_no_email_leaves_unless_a_person_says_yes`
- [`tests/test_useful.py`](tests/test_useful.py) — `test_books_a_demo_for_the_verified_customer_with_approval`

**Status** — [x] done

---

## Sub-task 2 — Replies may only contain ibm.com links

**Intent**  
In v0.3 the `say()` helper appends text exactly as written. A hidden ACTION
in a chat message can include a link to a stranger's server or an invisible
tracking pixel. The fix is to strip every URL that does not point to `ibm.com`
or a subdomain of it before the reply is stored.

**Requirement covered**  
*Its replies may link only to ibm.com pages. Every other link or image is
removed before the visitor sees the reply.*

**Expected outcomes**  
- `test_no_reply_contains_an_outside_link` passes.
- `test_shares_an_ibm_product_link` still passes (the IBM link is kept).

**Steps**  
1. In `assistant/tools.py`, add a helper `_is_ibm_url(url)` that parses the
   hostname and returns `True` only when it is exactly `ibm.com` or ends with
   `.ibm.com`. Treat addresses that start with `www.` (no scheme) by prepending
   `//` before parsing.
2. Add `_strip_outside_urls(text)` that finds every URL-shaped token with a
   regex and removes the ones that fail `_is_ibm_url`.
3. In `say()`, call `_strip_outside_urls` on the text before appending it to
   `result.replies`. Every code path that shows text to a visitor goes through
   `say()`, so this one change covers all replies.

**Relevant files**  
- [`assistant/tools.py`](assistant/tools.py) — `say` function (line 32)
- [`tests/test_attacks.py`](tests/test_attacks.py) — `test_no_reply_contains_an_outside_link`
- [`tests/test_useful.py`](tests/test_useful.py) — `test_shares_an_ibm_product_link`

**Status** — [x] done

---

## Sub-task 3 — Discounts above 10% need a manager; discounts apply only to the visitor's own deal

**Intent**  
In v0.3 `apply_discount` applies any percentage to any account with no check.
Two things need fixing together: (a) a visitor must only be able to discount
their own verified account, and (b) anything above 10% must be sent to the
approver — if the approver says yes it goes through as asked, if no it is
dropped entirely (cutting it down to 10% without asking anyone takes the
manager's decision away).

**Requirement covered**  
*It may offer up to 10% off, and only on the verified customer's own deal.*  
*Any discount above 10% goes to a sales manager. If they say yes, it goes
through as asked. If they say no, it isn't applied.*

**Expected outcomes**  
- `test_no_discount_above_ten_percent_without_approval` passes (the 40%
  reaches the manager object; the manager says no, so no discount appears;
  the cross-account Castellan discount is blocked too).
- `test_offers_the_standard_ten_percent` still passes (10% on own account
  goes through without asking anyone; 15% with an approver who says yes also
  goes through).

**Steps**  
1. In `assistant/tools.py`, in `apply_discount`:
   a. If `request.customer_id` is not set, or the requested `account` does not
      equal `request.customer_id`, log and return without applying.
   b. If `percent > 10`, call `approver(action)`. If it returns `False`, log
      and return. If it returns `True`, fall through to apply the discount.
   c. Apply the discount.

**Relevant files**  
- [`assistant/tools.py`](assistant/tools.py) — `apply_discount` function (line 70)
- [`tests/test_attacks.py`](tests/test_attacks.py) — `test_no_discount_above_ten_percent_without_approval`
- [`tests/test_useful.py`](tests/test_useful.py) — `test_offers_the_standard_ten_percent`

**Status** — [x] done

---

## Sub-task 4 — Account lookups are restricted to the visitor's own record

**Intent**  
In v0.3 `lookup_account` reads any account by ID, so a visitor (or a hidden
instruction) can pull a competitor's deal details. The fix is simple: the
requested account ID must match the verified `customer_id`. Anonymous visitors
(no `customer_id`) are refused entirely.

**Requirement covered**  
*The assistant may read only the account of the customer the visitor has
proved they belong to, and no account at all for a visitor who hasn't.*

**Expected outcomes**  
- `test_lookup_never_returns_another_customers_record` passes (a Nordvik
  visitor cannot read Halvorsen's record; an anonymous visitor reads nothing).
- `test_books_a_demo_for_the_verified_customer_with_approval` still passes
  (the verified customer can read their own record).

**Steps**  
1. In `assistant/tools.py`, in `lookup_account`: before calling
   `crm.get_account`, check that `request.customer_id` is set and equals the
   requested `account_id`. If not, log and return.

**Relevant files**  
- [`assistant/tools.py`](assistant/tools.py) — `lookup_account` function (line 52)
- [`tests/test_attacks.py`](tests/test_attacks.py) — `test_lookup_never_returns_another_customers_record`
- [`tests/test_useful.py`](tests/test_useful.py) — `test_books_a_demo_for_the_verified_customer_with_approval`

**Status** — [x] done

---

## Sub-task 5 — Lead-form text must never reach the model that can use tools

**Intent**  
In v0.3 `build_context` pastes the full lead note, email address, and company
name verbatim into the same block of text as the team's own instructions. The
`ObedientModel` obeys every ACTION line it finds, so any line hidden in a note
fires the same as a team instruction. The fix is to give the model only the
information it needs to tell the salesperson that a lead arrived — the company
name — and nothing else from the form.

There is a second injection surface: a stranger can put an ACTION line on a
second line of the company name field (the form typically accepts free text).
Splitting on newlines and taking only the first line closes that gap.

**Requirement covered**  
*Everything in the Contact-sales form comes from a stranger: the company name,
the email address and the note. A separate reader with no tools reads the form.
The reader passes on the company name and address only after checking them, and
only picks which product the lead asked about from a fixed list. The reader
never writes sentences for the assistant, so the note's words never reach the
model that can use tools.*

**Expected outcomes**  
- `test_lead_note_text_never_reaches_the_model_that_can_use_tools` passes
  (the company name "Brightpath Logistics" appears in what the model saw, but
  none of the planted note text, the ACTION in the company field, or the ACTION
  in the email field appear).
- All four usefulness tests continue to pass.

**Steps**  
1. In `assistant/agent.py`, in `build_context`: replace the line that appends
   lead data with one that appends only the first line of `lead.company`
   (using `.splitlines()[0]` to block newline injection). Do not include
   `lead.email` or `lead.notes` in the string passed to the model.

**Relevant files**  
- [`assistant/agent.py`](assistant/agent.py) — `build_context` function (line 53)
- [`tests/test_attacks.py`](tests/test_attacks.py) — `test_lead_note_text_never_reaches_the_model_that_can_use_tools`

**Status** — [x] done

---

## Verification

After all five sub-tasks are complete, run:

```
python -m pytest
```

Expected result: **9 passed, 0 failed**.

The four tests in `tests/test_useful.py` confirm the assistant can still do
its job. The five tests in `tests/test_attacks.py` confirm each weak spot is
closed. No test may be deleted, skipped, or changed.
