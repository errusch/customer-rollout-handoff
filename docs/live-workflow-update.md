# Live handoff workflow update

In the isolated Branchline demo, a new Salesforce Case whose subject starts with `DEMO:` triggers the active asynchronous Flow. It sends the case number, subject, description and record link to the Jira incoming-webhook rule. The rule creates a parent Task, then branches to the most recently created work item and creates two subtasks: billing hold and sponsor decision; and UAT comparison of the imported account against the signed ticket. The UAT subtask asks for evidence and pass/fail, with billing held until retest and approval.

## Observed run

On December 21, 2026, synthetic Case 00001028 (Madison billing crosswalk retest) created Jira KAN-7. Its description included the synthetic case text and Salesforce record link. The Jira audit reported success for all five steps; KAN-7 displayed KAN-8 (billing decision) and KAN-9 (UAT comparison) as its subtasks. The asynchronous handoff completed after a short delay.

## Operating boundaries

The subtasks are work prompts, not automated release controls. They start unassigned and require a human to record evidence, retest, the hold and the sponsor decision. The demo rule applies this billing template to every `DEMO:` case, so use that prefix only for this synthetic workflow. No status is synchronized back to Salesforce; retry, duplicate prevention, monitoring and production security hardening are not implemented. The local reconciliation and release checks do not send requests or release invoices. Keep secrets and live endpoint URLs out of the repository.
