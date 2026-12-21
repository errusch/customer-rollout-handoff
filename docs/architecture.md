# Where the handoff starts and ends

Salesforce owns the customer case. Jira owns the delivery task. Billing owns the draft invoice file. Those records answer different questions. A Jira task can exist before anyone has corrected a customer assignment.

```mermaid
sequenceDiagram
    participant Lead as Implementation
    participant SF as Salesforce Case
    participant Flow as Salesforce Flow
    participant Jira as Jira Automation
    participant Work as Jira task
    Lead->>SF: Save a new synthetic DEMO case
    SF->>Flow: Start the asynchronous path
    Flow->>Jira: POST four case fields
    Jira->>Work: Create task in KAN
    Lead->>Work: Check case number and subject
    Lead->>SF: Follow the link back to the case
```

The last two actions are manual. The integration does not write the Jira key or status to Salesforce. A successful HTTP response alone does not confirm task creation. Support checks the created item and its destination.

## How a billing defect reaches the work queue

| Boundary | Input and action | Output and owner |
| --- | --- | --- |
| Local rehearsal | Compare the [dispatch extract](../data/dispatch.csv) and [customer mapping](../data/crosswalk.csv) with the [signed ticket references](../data/tickets.csv). | The migration lead gets a row for every order and a proposed case containing exceptions. |
| Operator | Inspect [the draft](../evidence/replay/intake.json) for synthetic content. For a new demonstration, enter the subject and description in Salesforce. | Salesforce assigns the case number and record ID. The script has no access to the org. |
| Configured automation | The after-save Flow calls the incoming webhook. Jira uses [the four fields](../config/handoff.json) to create a task with the Salesforce link. | The delivery lead can open the case from the task. [KAN-6](../evidence/README.md) is the observed example, with its original wording. |
| Manual reconciliation | Compare the independently collected fields from both systems. Open the backlink. Check the ticket ledger and current test revision. | Implementation drafts a response, records the disposition and requests Billing's approval. |
| Business decision | Confirm routing and cutover scope, account for changes since the snapshot and obtain the sponsor's decision. | A human authorizes or defers the release. Support accepts ownership separately. |

## How the local checks work

[The SQL](../config/reconcile.sql) runs in an in-memory SQLite database. The first pass reproduces the bad lookup using the lowest numbered source row for each local ID. The second pass requires a unique `(branch, local_id)` pair. Missing and ambiguous matches produce no account. The signed ticket supplies the expected account independently of either lookup.

The exercise fixes the batch at WO-1046 through WO-1063 and $11,000. Dispatch supplies integer cents. The [queue rehearsal](../data/queues.csv) checks order membership, value and destination in each plan. Selecting Appleton happens **after** the full import. Dropping the other branches before the lookup would conceal collisions.

The [release table](../config/release.dmn) consumes three yes-or-no results. The selected drafts have to match, each order must have the intended queue, and [Billing's synthetic retest](../data/retest.csv) must match the candidate revision and order details. The local reader handles this table's Boolean rules and requires exactly one result. It does not run a Camunda service.

The original case number travels as text. The link uses the Salesforce record ID. The verifier checks one candidate in the supplied list and compares the rendered summary and plain-text description, including the URL. It cannot discover items that the operator left out or prove the link opens. Jira status and priority never enter the billing decision.

## Limits before any wider rollout

| Gap | What the owner would need to prove |
| --- | --- |
| Free text in case descriptions | The DEMO prefix selects records. It cannot remove private content. Keep this org synthetic. A wider rollout needs approved fields, access controls and retention rules. |
| Unknown delivery after a timeout | Agree on a durable dispatch record keyed by source org, case ID and action. Test duplicate delivery and recovery after a lost response before enabling any automatic retry. |
| Missing ownership or delayed failures | Assign an operational owner. Reconcile qualifying cases to distinct tasks and alert on gaps. Demonstrate the response to a disabled rule and failed action. |
| No return channel | Support updates the case manually. A future return path needs agreed status meanings, permissions and a way to prevent update loops. |
| Billing cutover | Prove routing against actual queues and acknowledgments. The rehearsal has no billing connection and no evidence of customer sign-off. |

[Setup](setup.md) · [Acceptance](acceptance.md) · [Recovery](runbook.md)
