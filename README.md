# Billing cutover: data validation and delivery handoff

Branchline Field Services repairs commercial HVAC and refrigeration equipment across Appleton, Madison and Green Bay. Its legacy field-service software prepares invoices against each branch's customer records, where customer numbers only need to be unique within that branch.

In this fictional scenario, Branchline planned to move invoice preparation—not the entire service process—to a central service-billing application so one regional team could see completed work across the three branches, balance workloads and review invoices consistently. Dispatch stays in the legacy software: keeping job assignment in place lets branches continue scheduling service while the billing handoff is tested, rather than changing dispatch at the same time.

The proposed cutover covers 18 completed work orders through their first invoice review. Later completions would be tracked separately; historical invoices and payment collection are outside this batch. To prepare drafts, the completed orders must be matched to central customer accounts. In the initial test import, the draft batch contained all 18 orders and the expected $11,000 total, but two drafts totaling $1,250 were assigned to accounts that did not match the ticket ledger.

I compared the draft accounts with the ticket ledger and followed the customer crosswalk. The same customer ID was used in more than one branch, so matching on ID alone could pick another branch's account.

I proposed requiring one match on both branch and customer ID, leaving the account blank and holding the batch when the match is missing or ambiguous. I recommended keeping all three branches on legacy billing until Billing verifies the fix. Moving Appleton alone without proving non-overlap and complete coverage could bill an order twice or miss it; the sponsor would decide whether to proceed.

I implemented the branch-aware lookup locally and checked the corrected batch against the tickets. Account matches improved from 16 of 18 to 18 of 18. Without current passing retest evidence, the local decision check kept the batch on HOLD. A separate supplied retest dataset returned READY FOR REVIEW, but the check uses revision labels; Billing would still need to confirm the file and retest it before the sponsor decides.

To demonstrate how the billing hold could be carried across teams, I manually entered its context into a Salesforce case. Salesforce Flow sent the case details to Jira, where a rule created a parent task and Billing and UAT subtasks.

**Tools & skills:** Python · SQL/SQLite · Salesforce Flow · Jira Automation · data reconciliation · root-cause analysis · test design · cutover planning · cross-team handoff

| Case requirement | Check or demonstrated result | Proposed human action |
| --- | --- | --- |
| Charge the right customer | **Local replay:** A unique branch + customer ID match improved account matches from 16 of 18 to 18 of 18. A missing or ambiguous match leaves the account empty and the batch on HOLD. | Migration and Billing compare the corrected batch with the ticket ledger. |
| Hold until retest | **Local check:** The corrected batch remains on HOLD without current passing retest evidence. Separate supplied retest data returned READY FOR REVIEW. | Billing retests; a sponsor approves or defers. |
| Carry follow-up across teams | **Demo:** Manually entered case context → Salesforce Flow → Jira parent and Billing/UAT subtasks. | Implementation retains responsibility until Support acknowledges coverage; task creation alone is not ownership. |

## The risk hidden by a balanced total

The proposed cutover covers 18 completed orders from Appleton, Madison and Green Bay through the first invoice review. With Dispatch still open, its lead would save the source batch and tickets, track later changes, reconcile them and remove already-billed orders before another transfer. Historical invoices and payment collection are outside this batch. The decision is whether completed work can move to central billing without charging the wrong customer or losing an order between queues.

Counting orders and dollars alone would not answer that question. The first import contained all 18 jobs and the expected $11,000, yet the ticket-reference ledger exposed two wrong recipients:

| Work order | Branch and local ID | First draft recipient | Expected account in ledger | Amount |
| --- | --- | --- | --- | ---: |
| WO-1051 | Green Bay · 1088 | Monroe Market | Fox River Studio | $405 |
| WO-1048 | Madison · 1042 | Northline Foods | Lakeside Dental | $845 |

For WO-1051, the ledger expects Fox River Studio, but the import found Madison's customer 1088 first and selected Monroe Market. The same kind of collision affected customer 1042. Reordering the customer file would only move the mistake to the other branch; the ID was not unique across branches.

## From mismatch to a testable fix

I compared the drafts with the [ticket-reference ledger](data/tickets.csv), which pairs work-order IDs with expected accounts, and traced the two failures to the [customer crosswalk](data/crosswalk.csv). I changed the [lookup](tools/rollout.py) to require one match on **branch and customer ID**. In the local replay, a missing or ambiguous mapping leaves the account empty and puts the batch on HOLD instead of choosing a default. The diagnostic report can still finish. The [tests](tests/test_project.py) cover wrong routing, stale acceptance and a missing ticket.

The corrected import matched the ledger for all 18 orders, including the two failures and 16 controls. Membership and routing were checked separately. The decision check keeps the batch on HOLD unless every order has current passing retest evidence. In the saved retest, the check compared 18 v2 acceptance rows with the corrected output on order ID, branch, value and account, and returned READY FOR REVIEW. The check uses revision labels, so Billing would still need to confirm the file and retest it before the sponsor decides whether to proceed. The [saved review](evidence/replay/review.md) shows the first-import failures and corrected results side by side.

## The cutover choice

I recommended holding the central invoice file for all branches while legacy billing continues and the fix is checked. A split could move Appleton's six jobs ($4,050) and leave the other 12 ($6,950) on legacy billing. The saved decision record checks that allocation and holds Appleton for retest. Before splitting, Billing would need to confirm that the queues don't overlap, cover all 18 orders exactly once and can route independently. Without that proof, I favored the all-branch hold. For recovery, posted, unposted and uncertain invoices are handled differently; only confirmed unposted orders return to legacy routing.

I laid out checkpoints for Dispatch, Migration, Billing and the customer sponsor: preserve the source batch and ticket list, compare the full import, present exceptions and options, and record the exact file and scope approved. A changed file or branch selection requires a fresh check and approval. Without approval, the plan keeps the branches on legacy billing. A draft branch-lead update explains the two wrong-account drafts, asks leads to flag order changes to Dispatch and promises a 7:00 a.m. Central update. See [Monday's decision](docs/cutover.md) for responsibilities and timing.

## Carrying the exception across teams

A billing hold also needs a follow-up path. I built an asynchronous Salesforce Flow that sends the number, subject, description and record link of a newly created case whose subject starts with `DEMO:` to a Jira webhook. A Jira rule creates a parent task and Billing and UAT subtasks: one prompts the hold and sponsor decision, the other the account comparison and evidence.

In one run, I entered the $11,000 total, $1,250 risk, hold recommendation and decision-document link into Case 00001031. After a delay, Jira KAN-19 contained that context, with open Billing and UAT subtasks KAN-20 and KAN-21.

The later [review rule](docs/live-workflow-update.md) moves the parent to **In Review** when it has at least two subtasks, all are Done, and completed subtask summaries match Billing and UAT. In KAN-10, the named-work path moved to review; in KAN-16, two unrelated completed subtasks did not. In KAN-7, reopening a subtask returned the In Review parent to **In Progress**. The rule does not apply to a Done parent. The UAT guard still needs an independent test, as do concurrency and failure recovery.

The [workflow log](docs/live-workflow-update.md) records a gap in KAN-19. The operator reported that a High-priority Salesforce case created a Medium, unassigned Jira task and that the priority was corrected manually. Priority and assignment don't carry across automatically, and Jira status isn't synchronized back to Salesforce.

The [runbook](docs/runbook.md) calls for Support to verify the case number, subject, requested action and record link against Jira, ask the delivery owner to acknowledge the work, and update the Salesforce case manually. The delivery lead assigns and tracks the Jira work. When delivery is uncertain, Support and the administrators investigate before retrying. The [setup](docs/setup.md) directs administrators to keep credentials and the webhook URL in a managed connection. Automated retry, duplicate prevention, monitoring and production security hardening still need work. The [workflow record](docs/live-workflow-update.md) documents the runs.

The `DEMO:` prefix selects cases; free text still needs sanitization. The Salesforce fault task is configured and needs testing; it covers only part of the downstream failure path. The local handoff comparison checks supplied text using sanitized reconstructions. The setup and configuration cover baseline parent creation; the later rules are documented separately.

The screenshot shows Billing and UAT subtasks for case 00001030. A manual readback in the same run confirmed their association with Jira parent KAN-13. This is a separate run from the billing-context example above. The closure-control prototype remains inactive and untested.

The Billing and UAT subtasks were unassigned.

![Unassigned Billing and UAT subtasks for case 00001030](evidence/jira-case-tagged-subtasks.png)

## Supporting evidence

| Record | What to check |
| --- | --- |
| [Saved billing review](evidence/replay/review.md) | See the generated hold/review decisions and two wrong-account rows. |
| [Three-minute walkthrough](docs/demo.md) | Trace WO-1051 from the ticket fixture to a retest request. |
| [Monday's decision](docs/cutover.md) | Compare delaying all three branches with moving Appleton's six jobs separately. |
| [Architecture](docs/architecture.md) and [setup](docs/setup.md) | Follow the actual creation path. Inspect the Flow inputs and Jira field templates. |
| [Acceptance tests](docs/acceptance.md) | See what keeps a corrected file on hold and what to do when a Jira match is missing. |
| [Support runbook](docs/runbook.md) | Handle uncertain delivery, recover billing and transfer ownership. |
| [Why this project](docs/role-fit.md) | See the implementation duties behind the case study. |

## Run the checks

Use Python 3.10 or newer with its standard library. Run these commands from the repository root.

```sh
python3 tools/handoff.py
python3 tools/rollout.py --out out/rehearsal
```

The first command checks sanitized copies of the fields. The second runs the SQL comparison and the release rules, then writes a review, row details and a proposed case for a future demonstration. Choose a fresh output folder on each run, or omit `--out` to print the review. [A saved run](evidence/replay/) is available without Python.

The Salesforce-to-Jira creation and Jira review/reopen routing ran in the demo systems. The Python tools run locally; they cannot send a request, sync a status or release an invoice.
