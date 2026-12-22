# Acceptance and defect record

**Business rule.** Each completed order must reach the account on its signed work ticket exactly once. A dispatcher can reuse a customer number across branches. Billing cannot use that number alone to choose a recipient.

## DEF-17. The same customer number exists in two branches

The fictional defect blocks central billing. The migration lead owns the correction. The billing clerk owns the retest. `DEF-17` and `UAT-07` are exercise references. Jira assigned `KAN-6` to the real demo task requesting the Green Bay retest.

| Check | Action | Expected result | Evidence |
| --- | --- | --- | --- |
| UAT-07 | Dispatch finds Madison WO-1048. Billing compares its $845 draft to the signed account. | Lakeside Dental, BA-711 | First import used BA-310. Corrected import uses BA-711. |
| Green Bay retest | Trace WO-1051, branch GB, local ID 1088 through the same comparison. | Fox River Studio, BA-624, $405 | First import used BA-405. Corrected import uses BA-624. |
| Controls | Repeat the comparison for the other 16 orders, including WO-1047 and WO-1049. | No account changes on any control. | Both runs match all 16 signed accounts. |
| Split rehearsal | Route Appleton alone. Check the other 12 orders against legacy. | Every order appears once in its assigned queue. | Proposed rows reconcile. No accepted split test or operational isolation evidence exists. |
| Full retest | Compare the corrected output to all 18 v2 acceptance rows. | IDs, branch, value and account match. Each row has a current pass. | The synthetic fixture qualifies the batch for review. One stale row puts it back on hold. |

[First import](../evidence/replay/v1.csv) · [Corrected import](../evidence/replay/v2.csv) · [Test fixture](../data/retest.csv) · [Decision history](../evidence/replay/decisions.csv)

**Disposition.** The local correction passes the supplied examples. The delivery lead still needs to acknowledge the request. Billing must confirm the candidate file, any changes since cutoff and the routing plan before the sponsor decides. No one has closed KAN-6 or signed off through this project.

## Integration acceptance

| Test and proposed role | Expected outcome | Evidence level |
| --- | --- | --- |
| Support saves a new synthetic `DEMO:` case. | Jira creates a task carrying the same case number and subject. The link opens the source record. | [Observed once](../evidence/README.md). |
| An administrator runs a builder sample. | Track it separately from case creation. | KAN-5 was a deliberate sample with a placeholder link. |
| Support edits an existing case or creates one without the prefix. | Neither should trigger a new task under the reference configuration. | Proposed live checks. No result claimed. |
| Support finds zero or multiple potential matches, or the link points to a different case. | Stop, reconcile and follow [the runbook](runbook.md#investigate-before-retrying). | Local comparison tests only. No live failure was induced. |
| Delivery marks work complete. | Support confirms the billing result and updates Salesforce manually. | Proposed procedure. No return integration. |

## Reading the decision records

Exactly one rule in the [decision table](../config/release.dmn) must match. Fix the account, then verify both queues, then confirm acceptance on the exact revision. The [local tests](../tests/test_project.py) include missing and ambiguous mappings, an incorrect route and stale test evidence.

The proposed change-control procedure calls for a fresh check and approval if the file or scope changes. The local fixture compares a revision label and row details; it does not establish immutable file identity, a human review or an approval event. The reference fixture is independent of the import, not an independent human tester.

The rollout command returns `0` when the last checkpoint is ready for human review, `1` when it remains on hold and `2` when inputs or output handling prevent a valid run. A missing file stops the run. A well-formed but incomplete retest keeps the batch on hold. A matching task cannot change those rules.
