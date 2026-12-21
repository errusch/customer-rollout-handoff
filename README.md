# Branchline billing cutover

**What this demonstrates:** billing data reconciliation and root-cause analysis; a Salesforce-to-Jira demo handoff; and guarded routing of UAT and billing work to human review. [Observed run and boundaries](docs/live-workflow-update.md).

**Hold Monday's invoice file.** In this synthetic rollout, Branchline imported all 18 work orders and matched the $11,000 total. Two invoices worth $1,250 would have gone to the wrong customers.

In the isolated demo, a new Salesforce case requested a Green Bay retest. Salesforce Flow sent the request to Jira Automation, which created a task. The link in **KAN-6** opened **case 00001027**. [See the two records and what the test established](evidence/README.md).

A later synthetic case created a parent with UAT and billing subtasks. When both were manually marked Done for the test, Jira moved the parent to In Review. This queues a human decision; it does not approve or release an invoice. When the UAT subtask was reopened in the test, a guarded rule returned the parent to In Progress; restoring it to Done returned the parent to review. Separately, a [manual case readback](docs/live-workflow-update.md#manual-readback-one-synthetic-case) records one handoff check; later Jira status does not sync.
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
