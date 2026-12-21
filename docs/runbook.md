# Support runbook

Use this procedure for synthetic cases in the isolated demo. The billing steps describe how the fictional rollout team would operate. The project cannot issue or reverse invoices.

## Confirm a handoff

The `DEMO Case to Jira Handoff` flow asks Jira to create an item. Later changes do not sync. Support keeps the customer informed through the Salesforce case while the delivery lead assigns and tracks work in Jira.

In the demo org, the private Cases list **DEMO cases - verify Jira handoff** shows My cases whose Subject starts with `DEMO:`. It displayed five synthetic cases, 00001026–00001030. This is a starting queue, not delivery monitoring: it omits other owners, may include cases from before activation or later edits, and does not establish that Jira received anything. Verify each pair below.


1. Record the case number as text, the subject and the creation time with its time zone. Check that the case was new and the subject started with `DEMO:`. Editing an existing case is outside the intended trigger.
2. Find the case number in Jira. Compare the full subject and the requested action. Check the link destination against the approved demo site before opening it. Confirm that the record you reach has the original case number and subject.
3. Record the Jira key, link check, owner and next update time in the private case notes. Keep endpoint values, credentials and raw logs out of the ticket and repository.
4. Ask the delivery owner to acknowledge the work. Report progress back on the case manually. For a mapping defect, include the affected work orders, expected accounts, file revision and retest result. Billing makes a separate [release recommendation](cutover.md).

[Case 00001027 and KAN-6](../evidence/README.md) establish one successful creation and a matching link. KAN-5 was the HTTP callout builder's intentional sample with a placeholder link. It was renamed `TEST PAYLOAD`. Exclude it from delivery counts.

## Investigate before retrying

A saved case can exist while the asynchronous callout is still pending. Keep the original case open. Do not submit another case to force a retry.

| Observation | Owner and next step |
| --- | --- |
| No matching Jira item or an unclear response | Support checks the case creation time, Flow version and available failure details with the Salesforce administrator. The Jira administrator checks the rule audit log for the same interval and looks for a created key. An accepted request alone leaves delivery unconfirmed. |
| Request denied or rule action failed | The administrator checks the existing connection, rule scope and actor access against the [setup](setup.md). Record the failed step and a sanitized error category. Escalate missing access to the owner. Do not change grants or credentials. |
| Multiple plausible items | Pause retries. Compare creation records, subjects and backlinks. Ask the delivery lead to identify the primary item and cross-reference the others before anyone starts parallel work. |
| Wrong link or wrong account | Stop the handoff. Give the administrator the record references privately. Keep the billing hold in place and repeat the link check after correction. |
| Jira shows completion but a draft still fails | Send the failed comparison to the delivery owner on the original item. Require a fresh retest before another decision. |

If the result remains unknown, assign a person to track the work on the Salesforce case and agree on a next check. Only after both owners confirm no item exists should the lead authorize one manual Jira task. Record its key on the case, mark the route as manual and watch for delayed delivery. The demo has no verified replay or duplicate prevention.

## Stop and recover

Billing checks the first draft from each released branch before transmission. Compare the work order, amount and bill-to account with the signed ticket. Check both queues for the same order. A single mismatch, missing order, duplicate or held branch in the export stops both queues.

1. Billing isolates the file and records its revision and last confirmed posting. Dispatch keeps a list of new work while the queues are paused.
2. Reconcile each order with posting acknowledgments. Keep posted and uncertain orders out of any replay. Finance handles corrections to issued invoices. An uncertain posting stays on hold until Finance confirms its disposition.
3. Restore legacy routing for confirmed unposted orders only. Billing verifies one queue per order before resuming. The migration lead rebuilds the remaining batch for the next [cutover review](cutover.md).

## Transfer to Support

At the first billing close, Implementation walks Support through a failed order and a control. Hand over the approved scope, file revision, case and Jira references, retest evidence, queue totals and any exceptions with owners and due times. Record who accepted coverage and when. Until then, Implementation retains ownership.

For this exercise, Billing reconciles every order at each daily close. Support reviews open cases with Implementation daily until two consecutive closes have no unexplained differences and no unresolved billing blockers. A new discrepancy restarts the count. At day 30, the customer sponsor reviews recurring corrections and the remaining branch plan with Support.

## Operate the demo review queue

The Jira rule `DEMO: create Jira handoff and subtasks` creates the parent and UAT and billing prompts. Assign owners and record evidence manually. When all subtasks are Done, the rule requires at least two and a Done summary matching Billing as well as a Done summary matching UAT before queuing an eligible DEMO parent in In Review. It does not validate evidence or approve or release an invoice. Check the subtasks, evidence and audit, and keep the billing hold until the human decision.

If a subtask is reopened while the parent is In Review, the demo rule returns the parent to In Progress. After work is resolved and both subtasks are Done, it can return the parent to review. Check current statuses and the audit after asynchronous processing. The rule does not reopen a Done parent, reverse a release, retry a callout or update Salesforce; report progress to the case owner manually. These transitions were tested with synthetic status changes, not a real retest or approval. See [the observed workflow and boundaries](live-workflow-update.md).

## Find demo work

In Salesforce Tasks, the private `DEMO Jira handoff fault tasks` list is filtered to My tasks and the exact subject `DEMO: Investigate Jira handoff failure`. The configured fault path assigns the task to the case owner. Refresh the list and inspect the related case and flow details; it is not a complete cross-owner monitor. An empty list does not prove delivery succeeded: the fault path itself has not been exercised, and the callout may still be pending or fail outside this path.

In Jira, the private saved filter `DEMO: review candidates - verify evidence` finds KAN tasks with DEMO in the summary and status In Review. KAN-7 appeared in this view after the synthetic transition. Treat results as candidates, not approvals; check the parent, subtasks, evidence, hold and sponsor decision manually. Status and filter results may lag. Neither view retries, deduplicates, synchronizes state or releases an invoice.

The private Jira filter `DEMO: open case-tagged Billing and UAT` is a convenience queue for non-Done KAN subtasks whose summaries match `case` and either `Billing` or `UAT`. It returned KAN-14 and KAN-15 under KAN-13 in the synthetic 00001030 check. Older subtasks without `case` in their summaries are omitted, and unrelated text matches could appear. Verify the parent, hold and evidence; an empty result is not proof of delivery or completed work. The filter is private and has no subscriptions.
