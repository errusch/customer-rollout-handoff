# Branchline billing cutover

**Context:** Branchline is a fictional field-service customer. This portfolio case models a billing cutover with fixture data and a separate Salesforce-to-Jira demonstration; the local billing checks do not create the Salesforce case or release invoices.

**Problem:** Branchline is moving three branches to one billing system. The first import balances to $11,000 across 18 completed jobs, but two draft invoices worth $1,250 name the wrong customers. The total looks right while the customer-level data does not.

**Decision:** I recommended holding the central invoice file for all three branches while the customer lookup was corrected and the batch reconciled against the reference data. Legacy billing would continue. Moving only Appleton remained an option if Billing could prove the central and legacy queues were isolated; a clean import alone did not establish that.

**Role:** I traced the two errors to customer IDs shared across branches, changed the lookup to require branch plus customer ID, and tested the corrected batch. I also built a separate Salesforce-to-Jira handoff for Billing and UAT follow-up.

**Outcome:** The corrected import matched all 18 ledger accounts. A separate retest fixture returned READY FOR REVIEW, not a human billing retest, sponsor approval, or invoice release. In the handoff demo, a Salesforce case produced a Jira parent with Billing and UAT subtasks; the billing context was entered into the case manually.

**Tools & skills:** Salesforce Flow · Jira Automation · Python · data reconciliation · root-cause analysis · UAT · cutover planning · cross-team handoff

| Requirement | Design and check | Result and responsibility |
| --- | --- | --- |
| Charge the right customer | Match branch plus customer ID; compare each order with the ticket ledger. | First import: 16 of 18 matched; corrected: 18 of 18. Proposed: Migration and Billing compare the batch. |
| Hold until retest | Compare the corrected output with current acceptance evidence for every order. | Corrected batch: HOLD; retest fixture: READY FOR REVIEW. A human billing retest and sponsor decision are still needed. |
| Carry follow-up across teams | Salesforce Flow sends a case to Jira; a rule creates a parent and Billing/UAT subtasks. | Observed in a demo; billing context was entered manually. The support and delivery handoff is proposed, not automated. |

## The risk hidden by a balanced total

The proposed cutover covers 18 completed orders from Appleton, Madison and Green Bay through the first invoice review. At 5:15 a.m. Central on the planned cutover day, the dispatch lead would save the source batch and ticket list while dispatch stays open. Later completions, edits and orders already billed would be tracked on a separate change list. Before another transfer attempt, that list would be reconciled and already-billed orders removed from the proposed transfer. Historical invoices and payment collection are outside this batch. The decision is whether completed work can move to central billing without charging the wrong customer or losing an order between queues.

Counting orders and dollars alone would not answer that question. The first import contained all 18 jobs and the expected $11,000, yet the ticket-reference ledger exposed two wrong recipients:

| Work order | Branch and local ID | First draft recipient | Expected account in ledger | Amount |
| --- | --- | --- | --- | ---: |
| WO-1051 | Green Bay · 1088 | Monroe Market | Fox River Studio | $405 |
| WO-1048 | Madison · 1042 | Northline Foods | Lakeside Dental | $845 |

For WO-1051, the ledger expects Fox River Studio, but the import found Madison's customer 1088 first and selected Monroe Market. The same kind of collision affected customer 1042. Reordering the customer file would only move the mistake to the other branch; the ID was not unique across branches.

## From mismatch to a testable fix

I compared the drafts with the [ticket-reference ledger](data/tickets.csv), which pairs work-order IDs with expected accounts, and traced the two failures to the [customer crosswalk](data/crosswalk.csv). I changed the [lookup](tools/rollout.py) to require a single match on **branch and customer ID**. In the local replay, a missing or ambiguous mapping leaves the imported account empty and the batch on HOLD rather than choosing a default; the diagnostic report can still finish. The [tests](tests/test_project.py) also exercise wrong routing, stale acceptance and a missing ticket. They demonstrate local behavior, not a production release control.

The corrected import's accounts matched the ticket-reference ledger for all 18 orders, including both failures and the 16 controls. Membership and routing are checked separately. The local decision check holds the batch without current passing retest evidence for every order. In the saved retest, a separate supplied fixture compares the corrected output with 18 v2 acceptance rows on order ID, branch, value and account, producing READY FOR REVIEW. This exercises an acceptance-evidence gate; it is not a human billing retest or sponsor decision. The check uses revision labels, not an immutable file identity or recorded approval. The [saved review](evidence/replay/review.md) retains the first-import failures and corrected results side by side.

## The cutover choice

My recommended all-branch hold would block the central invoice file while legacy billing continues and the fix is checked. A split could move Appleton's six jobs, worth $4,050, and leave the other 12, worth $6,950, on legacy billing. The saved decision record finds the proposed queue allocation consistent and holds Appleton awaiting retest; that does not prove operational isolation. Billing would still need to show that the queues have no orders in common, cover all 18 exactly once and can route independently. I favored the hold without that proof. This is a proposed operating procedure: no billing connector actually blocks or releases a file. Recovery distinguishes posted, unposted and uncertain invoices, restoring legacy routing only for confirmed unposted orders.

I set out proposed checkpoints for Dispatch, Migration, Billing and the customer sponsor: preserve the source batch and ticket list, compare the full import, present exceptions and options, then record the exact file and scope approved. A changed file or branch selection requires a fresh check and approval. That is a manual decision, not an automated binding of approval to a file. Without approval, the plan keeps the branches on legacy billing. See [Monday's decision](docs/cutover.md) for responsibilities and timing.

## Carrying the exception across teams

A billing hold also needs a follow-up path. I built an asynchronous Salesforce Flow that sends the number, subject, description and record link of a newly created case whose subject starts with `DEMO:` to a Jira webhook. A Jira rule creates a parent task and Billing and UAT subtasks: one prompts the hold and sponsor decision, the other the account comparison and evidence.

In one observed run, Case 00001031 carried the $11,000 total, $1,250 risk and hold recommendation from the local analysis. That context and a decision-document link were entered into the case manually; the local script did not open it. After a delay, Jira KAN-19 contained the case context, with KAN-20 and KAN-21 beneath it. Both subtasks were open.

The later [review rule](docs/live-workflow-update.md) moves the parent to **In Review** when it has at least two subtasks, all are Done, and completed subtask summaries match Billing and UAT. KAN-10 exercised the named-work positive path; two unrelated completed subtasks did not move KAN-16 to review. In KAN-7, reopening a subtask returned the In Review parent to **In Progress**; the rule does not apply to a Done parent. These checks route work; the labels do not prove the work or acceptance occurred. The UAT guard was not tested independently, and concurrency and failure recovery remain untested.

The [workflow log](docs/live-workflow-update.md) records a handoff gap for KAN-19: the operator reported that a High-priority Salesforce case initially created a Medium, unassigned Jira task and that they corrected the priority manually. The snapshot has no before-and-after capture of that incident. Priority and assignment do not carry across automatically, and Jira status is not synchronized back to Salesforce.

The proposed [runbook](docs/runbook.md) has Support verify the case number, subject, requested action and record link against Jira, ask the delivery owner to acknowledge the work, and update the Salesforce case manually. The delivery lead assigns and tracks the Jira work. If delivery is uncertain, Support and the administrators investigate before retrying; an accepted request alone does not prove an item was created. The [setup](docs/setup.md) directs administrators to keep credentials and the webhook URL in a managed connection, not in cases or the repository. Automated retry, duplicate prevention, monitoring and production security hardening are not implemented. The [workflow record](docs/live-workflow-update.md) shows the observed runs and boundaries.

The `DEMO:` prefix selects cases; it does not sanitize free text. The Salesforce fault task is configured but unexercised and would not catch every downstream Jira failure. The local handoff comparison uses sanitized reconstructions and an invented URL: it checks supplied text, not delivery or backlink navigation. The setup and configuration describe baseline parent creation; the later rules are documented but not packaged as a complete portable configuration.

The handoff evolved across distinct runs: Case 00001027 / KAN-6 was the original Green Bay request shown below; 00001028 / KAN-7 tested subtasks and review/reopen; 00001029 / KAN-10 tested expanded prompts and named work; 00001030 / KAN-13 added case-tagged subtasks and a manual readback; and 00001031 / KAN-19 carried the billing context described above. The KAN-13 readback records a creation and parent-association check, not a completed UAT retest or sponsor approval. The separate closure-control prototype is inactive and untested.

![Jira parent showing the Green Bay retest request](evidence/jira-header.png)

## Review the rollout

| Start here | What to check |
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

The Salesforce-to-Jira creation and Jira review/reopen routing ran in the demo systems with synthetic data. The Python tools run locally; they cannot send a request, sync a status or release an invoice. Branchline Field Services and its transactions are fictional. Eric Rusch created this work sample with AI assistance.
