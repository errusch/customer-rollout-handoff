# Branchline billing cutover

**Problem:** Branchline was moving three field-service branches to one billing system. The first import balanced to $11,000 across 18 completed jobs, but two draft invoices, worth $1,250, were addressed to the wrong customers. The total looked right while the customer-level data was not.

**Decision:** I recommended holding the switch for all three branches while the team corrected the customer lookup and reconciled the entire batch against signed tickets. Moving only Appleton was an option, but a clean file alone could not prove that the central and legacy billing queues were safely separated.

**Role:** I traced the discrepancies from draft invoices back to work orders and the customer crosswalk, identified the reused local IDs, changed the lookup, and tested the corrected batch. I also built a Salesforce-to-Jira handoff to carry the billing hold and UAT follow-up into named pieces of work.

**Outcome:** The corrected import matched all 18 tickets, but remained on hold pending an independent billing retest. After that retest, the batch was ready for sponsor review. The [billing review](evidence/replay/review.md) and [handoff record](docs/live-workflow-update.md) show the checks and their results.

**Tools & skills:** Salesforce Flow · Jira Automation · Python · data reconciliation · root-cause analysis · UAT · cutover planning · cross-team handoff

| Checkpoint | Drafts matching tickets | Decision |
| --- | ---: | --- |
| First import | 16 of 18 | Hold: two wrong recipients, $1,250 at risk |
| Corrected import | 18 of 18 | Hold pending billing retest |
| Billing retest | 18 of 18 | Ready for sponsor review |

## The risk hidden by a balanced total

Branchline's cutover covered 18 completed orders from Appleton, Madison and Green Bay through the first invoice review. Dispatch could continue working; new completions would be tracked separately. Historical invoices and payment collection were outside this batch. The decision was whether the completed work could move to central billing without charging the wrong customer or losing an order between billing queues.

Comparing only the number and value of orders would not answer that question. The first import contained all 18 jobs and the expected $11,000, yet a comparison with the signed tickets exposed two wrong recipients:

| Work order | Branch and local ID | First draft recipient | Signed ticket recipient | Amount |
| --- | --- | --- | --- | ---: |
| WO-1051 | Green Bay · 1088 | Monroe Market | Fox River Studio | $405 |
| WO-1048 | Madison · 1042 | Northline Foods | Lakeside Dental | $845 |

For WO-1051, Green Bay's signed ticket identified Fox River Studio, but the import found Madison's customer 1088 first and selected Monroe Market. The same kind of collision affected customer 1042. Reordering the customer file would only move the mistake to the other branch; the ID was not unique across branches.

## From mismatch to a testable fix

I compared the drafts with the independent ticket list, traced the two failures to the [customer crosswalk](data/crosswalk.csv), and changed the lookup to require a single match on **branch and customer ID**. Missing or ambiguous matches must stop the process rather than silently choosing a customer. This turned the diagnosis into a specific rule that could be checked for every order, not just the two visible failures.

The corrected import produced 18 matches, including both failed orders and the 16 previously correct controls. It remained on HOLD pending a separate billing retest against the signed ticket list. The saved retest recorded 18 of 18 matches and a READY FOR REVIEW result: the batch qualified for sponsor review, not automatic approval. The [saved review](evidence/replay/review.md) retains the first-import failures and corrected results side by side.

## The cutover choice

Delaying all three branches kept the 18 jobs in one legacy billing queue while the fix was checked. A split cutover would move Appleton's six jobs, worth $4,050, and leave the other 12 jobs, worth $6,950, on legacy billing. Before using that option, Billing would need to prove that the two queues had no orders in common, covered all 18 exactly once, and could route independently. A clean Appleton import did not establish those conditions.

I set out the decision and checkpoints for Dispatch, Migration, Billing and the customer sponsor: preserve the source batch and ticket list, compare the full import, present exceptions and options, then record the exact file and scope approved. Without approval the branches stay on legacy billing. See [Monday's decision](docs/cutover.md) for the options, responsibilities and timing.

## Carrying the exception across teams

A billing hold also needs a follow-up path. I built a Salesforce Flow that sends the number, subject, description and record link of a new case with the configured DEMO: prefix to a Jira webhook. Jira creates a parent task with separate Billing and UAT subtasks: one prompts the hold and sponsor decision; the other asks for the imported account to be compared with the signed ticket and for evidence of the result.

In the observed handoff, the Jira parent received the case context and both subtasks. I tested a review rule that requires at least two subtasks and moves the parent to **In Review** when all subtasks are complete; reopening a subtask can return the parent to **In Progress**. The status is a prompt for review, not a substitute for the billing evidence or sponsor decision.

The test also exposed a practical handoff gap: a High-priority Salesforce case initially created a Medium, unassigned Jira task. The operator corrected the priority manually. Priority and assignment do not carry across automatically, and Jira status is not synchronized back to Salesforce. Support must verify the Jira disposition and update the case. The [workflow record](docs/live-workflow-update.md) includes the observed runs and operating boundaries.

![Jira parent showing the Green Bay retest request](evidence/jira-header.png)

## Review the rollout

| Start here | What to check |
| --- | --- |
| [Saved billing review](evidence/replay/review.md) | See the generated hold/review decisions and two wrong-account rows. |
| [Three-minute walkthrough](docs/demo.md) | Trace WO-1051 from Dispatch through the retest request. |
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
