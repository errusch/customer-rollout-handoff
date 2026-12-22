# Live handoff workflow update

In the isolated Branchline demo, a new Salesforce Case whose subject starts with `DEMO:` triggers the active asynchronous Flow. It sends the case number, subject, description and record link to the Jira incoming-webhook rule. The rule creates a parent Task, then branches to the most recently created work item and creates two subtasks: billing hold and sponsor decision; and UAT comparison of the imported account against the signed ticket. The UAT subtask asks for evidence and pass/fail, with billing held until retest and approval.

## Run index

These are separate synthetic checks, not a single end-to-end release. Each link leads to the observation and its limits.

| Case / Jira | Configuration or check | Evidence |
| --- | --- | --- |
| 00001027 / KAN-6 | Original case-triggered creation baseline | [Original capture](../evidence/README.md) |
| 00001028 / KAN-7, KAN-8, KAN-9 | Subtask creation, count-based review routing and reopen test | [Observed run](#observed-run), [routing](#review-routing-kan-7-test), [reopen](#reopened-work-kan-7-test) |
| 00001029 / KAN-10, KAN-11, KAN-12 | Updated prompts and named-work guard positive path | [Prompts](#actionable-subtask-prompts-verified-creation), [guard](#named-work-guard-configured-and-positive-path-checked) |
| 00001030 / KAN-13, KAN-14, KAN-15 | Case number in subtask titles and manual readback | [Correlation](#case-correlation-in-subtask-titles-verified-creation), [readback](#manual-readback-case-00001030) |
| KAN-16, KAN-17, KAN-18 | Unrelated-work negative check of the later routing rule | [Negative check](#review-routing-unrelated-work-negative-check) |
| 00001031 / KAN-19, KAN-20, KAN-21 | Business context entered manually, then case-tagged task creation | [Business-context handoff](#business-context-handoff) |

## Observed run

On December 21, 2026, synthetic Case 00001028 (Madison billing crosswalk retest) created Jira KAN-7. Its description included the synthetic case text and Salesforce record link. The Jira audit reported success for all five steps; KAN-7 displayed KAN-8 (billing decision) and KAN-9 (UAT comparison) as its subtasks. The asynchronous handoff completed after a short delay.

*After the synthetic status test; Done is not evidence of a retest or approval.*

![Jira KAN-7 after the synthetic test, with billing and UAT subtasks marked Done](../evidence/jira-test-subtasks.png)

## Business-context handoff

The synthetic Case 00001031 carried the $11,000 reconciled total, the $1,250 wrong-customer risk and the hold recommendation from the local analysis. That context and a link to the private decision document were entered into the Case manually; the local analysis did not open the Case. After an asynchronous delay, Jira KAN-19 displayed the Case number, text and Salesforce link, with case-tagged Billing KAN-20 and UAT KAN-21 beneath it. Both subtasks were still open.

The Case was High priority, but KAN-19 initially appeared Medium and unassigned. The operator reported setting the parent to High manually; no before-and-after capture of that change is included. Priority and assignment are not synchronized; reconcile them during triage. This example does not establish delivery guarantees, an actual UAT retest, sponsor approval or invoice release.

## Operating boundaries

The subtasks are work prompts, not automated release controls. They start unassigned and require a human to record evidence, retest, the hold and the sponsor decision. The demo rule applies this billing template to every `DEMO:` case, so use that prefix only for this synthetic workflow. No status is synchronized back to Salesforce; retry, duplicate prevention, monitoring and production security hardening are not implemented. The local reconciliation and release checks do not send requests or release invoices. Keep secrets and live endpoint URLs out of the repository.

## Review routing: KAN-7 test

In the KAN-7 test, a second Jira automation moved the demo parent to **In Review**, not Done or released. That version ran when a subtask transitioned to Done, branched to its parent, and required at least two subtasks, all subtasks Done, a parent summary containing `DEMO:`, and a parent in Idea, To Do, or In Progress.

For this test, KAN-9 and KAN-8 were manually marked Done as synthetic test actions, not as evidence of a real retest or decision. After the first transition, the audit showed KAN-7 did not match the related-items condition and did not transition it. After the second, the audit showed eight successful steps and explicitly recorded KAN-7 moving from Idea to In Review. A refreshed parent showed both subtasks Done and In Review.

![Jira audit: KAN-7 transitioned to In Review after the synthetic subtasks were marked Done](../evidence/jira-review-routing.png)


This is a Jira-local queueing rule. It does not validate evidence, record sponsor approval, release an invoice, or update the Salesforce case. A person must perform and document those decisions. The demo-only prefix and conditions limit the test; production use would need a stronger scope, permissions, monitoring, retry and duplicate handling, and end-to-end acceptance tests.

## Callout fault path: configured, not yet verified

The active Salesforce Flow version 2 adds a fault connector from the Jira callout to a Create Records element. It is configured to create a high-priority, Not Started Task related to the triggering Case and assigned to its owner, prompting investigation of the handoff failure. This configuration has not been exercised with a forced callout fault, so Task creation and assignment remain unverified.

This is a narrow exception cue, not delivery assurance: it does not retry, prevent duplicates, or detect a Jira automation failure after the webhook has been acknowledged. Before relying on it, test the fault path and owner assignment (including queue-owned cases), and add end-to-end reconciliation and monitoring.


## Reopened work: KAN-7 test

A third Jira rule returns the demo parent from In Review to In Progress when a subtask moves from Done to a non-Done status, provided the parent summary contains `DEMO:`, it has at least two subtasks, and at least one is now non-Done. It is scoped to a parent in In Review; it does not reopen a Done parent or reverse a release.

In the synthetic test, KAN-9 was moved from Done to To Do. The rule audit explicitly recorded KAN-7 moving from In Review to In Progress. KAN-9 was then restored to Done; after asynchronous processing, KAN-7 again showed In Review with both subtasks Done. These status changes test queue behavior only: they are not proof of retest, sponsor approval or invoice release. Rapid or concurrent transitions and production failure modes have not been tested.


![Jira audit: KAN-7 returned to In Progress when synthetic KAN-9 was reopened](../evidence/jira-reopen-routing.png)

## Actionable subtask prompts: verified creation

The incoming Jira rule now gives the Billing subtask a prompt to keep affected billing on hold and record the scope, hold owner, sponsor decision, date and evidence before marking it Done. It states that review is not approval or invoice release. The UAT subtask asks for a branch-qualified comparison against the signed ticket, evidence and pass/fail, with billing held until retest and approval.

After the rule update, synthetic Salesforce Case 00001029 produced parent KAN-10 with Billing KAN-11 and UAT KAN-12 beneath it. Both generated descriptions and their parent association were visible in Jira. This was a creation-path check only: the prompts do not enforce evidence, perform a retest, approve a decision or release an invoice. The items remained unfinished.


## Named-work guard: configured and positive-path checked

The review-routing rule now also requires at least one Done subtask whose summary matches `Billing` and at least one whose summary matches `UAT`, using Jira text search. This supplements, rather than replaces, the all-Done, minimum-count, DEMO parent and parent-status checks above. Text matching is not a role or evidence validator.

In a synthetic check, KAN-12 (UAT) and then KAN-11 (Billing) were manually moved to Done under KAN-10. The first audit run stopped after four steps; the second recorded KAN-10 transitioning to In Review. This run checked only the positive path. A later KAN-16 negative check is described below; concurrent transitions and failure recovery remain untested. Done and In Review are queue states, not proof of retest, sponsor approval or invoice release.

## Case correlation in subtask titles: verified creation

The incoming Jira rule now includes the Salesforce case number in both generated subtask summaries, so Billing and UAT work can be identified in a list without opening the parent.

In one synthetic check, Salesforce Case 00001030 created Jira parent KAN-13. Its subtasks panel listed KAN-14 (Billing) and KAN-15 (UAT), and both summaries included case 00001030. This confirms the mapping and parent association for that run only. It does not establish reliable delivery, retry, duplicate prevention or evidence validation; the prompts do not perform a retest, approve a decision or release an invoice.

![KAN-13 subtasks KAN-14 and KAN-15, with case 00001030 in both titles](../evidence/jira-case-tagged-subtasks.png)

## Salesforce closure-context prototype: inactive

Two custom Case fields, Demo Jira Key and Demo Closure Summary, were added to the demo layouts. A rule was drafted to require nonblank values when a DEMO: case is closed, but it is inactive. Syntax was checked; behavior was not tested. In the Lightning edit view, Closed did not appear and the new fields rendered without edit controls; the cause remains unresolved. A temporary Support Settings change was reverted. Do not rely on this prototype as a closure control.

The fields are manual and not synchronized. A presence check would not verify a Jira key, evidence, actual retest, hold or sponsor decision. Before enabling the rule, resolve the edit and closure experience and test negative and positive paths in an isolated environment. Case closure is not invoice release.


## Manual readback: Case 00001030

After checking Jira KAN-13 and its KAN-14 Billing and KAN-15 UAT subtasks, an internal note was saved on Salesforce Case 00001030. This is an operator-written snapshot of one creation and parent-association check, not automatic status sync. It does not establish a retest, sponsor approval or invoice release.

![Internal manual readback on synthetic Salesforce case 00001030](../evidence/salesforce-manual-readback.png)

## Review routing: unrelated-work negative check

On December 21, 2026, synthetic parent KAN-16 had two unrelated subtasks, KAN-17 and KAN-18, manually moved to Done. After both were done, Jira showed 100% subtasks Done but the parent remained Idea. The second rule run reached the named-work checks; its audit reported that KAN-16 did not match the first Billing subtask condition, and no transition action appeared in that run. This is one negative check, not a test of the UAT guard in isolation, concurrent transitions or failure recovery.

The rule uses text matches in subtask summaries; those labels are not proof that billing work or a retest occurred. In Review is a queue state, not sponsor approval or invoice release.
