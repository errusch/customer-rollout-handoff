# Branchline billing cutover

**Problem:** Branchline was moving three field-service branches to one billing system. The import balanced to $11,000, but two drafts would bill the wrong customers: local customer IDs were reused across branches.

**Decision:** Hold the invoice batch, match on branch plus customer ID, and require ticket-level reconciliation before sponsor review.

**Role:** I traced the mismatches to signed work orders, isolated the ID collisions, changed the lookup and tested the corrected batch. I also built and tested a Salesforce-to-Jira handoff for billing and UAT follow-up.

**Outcome:** The corrected retest matched all 18 drafts to the independent ticket ledger and was ready for sponsor review; no invoice was released. [See the billing retest](evidence/replay/review.md) · [See the handoff and its limits](docs/live-workflow-update.md)

| Checkpoint | Drafts matching tickets | Wrong-account value | Gate |
| --- | ---: | ---: | --- |
| First import | 16 of 18 | $1,250 | Hold |
| Corrected billing retest | 18 of 18 | $0 in the test batch | Ready for sponsor review |

**Tools & skills:** Salesforce Flow · Jira Automation · Python · data reconciliation · root-cause analysis · UAT · cross-team handoff

*Synthetic rehearsal; no production invoices or system updates.*

## Workflow at a glance

| Work | Demonstrated path | Human boundary |
| --- | --- | --- |
| Handoff | New DEMO Case → Jira parent and Billing/UAT subtasks → guarded review. A reopened subtask can return the parent to In Progress. | Verify evidence and report status back manually. |
| Billing | Local draft-to-signed-ticket comparison → HOLD or ready for sponsor review. | Billing verifies routing; the sponsor decides. No invoice is released. |


![Cropped Jira capture showing KAN-6, case 00001027 and the Green Bay retest request](evidence/jira-header.png)

## Who would have received the bill?

Green Bay recorded a $405 condensate pump repair on **WO-1051**. The job lists local customer 1088. The signed ticket identifies Fox River Studio, account BA-624. Madison also has a customer numbered 1088. The import picked the first 1088 in the [customer file](data/crosswalk.csv), which belongs to Monroe Market.

| Work order | Branch and customer ID | First draft | Signed ticket | Draft amount |
| --- | --- | --- | --- | ---: |
| WO-1051 | Green Bay · 1088 | Monroe Market | Fox River Studio | $405 |
| WO-1049 | Madison · 1088 | Monroe Market | Monroe Market | $510 |
| WO-1048 | Madison · 1042 | Northline Foods | Lakeside Dental | $845 |
| WO-1047 | Green Bay · 1042 | Northline Foods | Northline Foods | $625 |

Reordering the customer file would just move the error to another branch. I changed the lookup to require one match on **branch and customer ID**. The [retest](evidence/replay/review.md) checks every draft against the independent ticket list. The corrected batch qualifies for sponsor review. Billing still needs to verify routing and obtain approval.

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
