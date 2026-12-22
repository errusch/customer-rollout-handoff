# Case 00001027 and KAN-6

On December 21, 2026, a new case under **Branchline Field Services (Demo)** triggered **DEMO Case to Jira Handoff**. Jira Automation created **KAN-6** in the isolated demo project. Eric opened the link in the Jira description and confirmed it returned to the matching Salesforce case.

## Salesforce case

![Salesforce shows DEMO: Retest Green Bay customer crosswalk, case number 00001027, status New and priority Medium](case-header.png)

## Jira work item

![Jira shows KAN-6 with the same Salesforce case number and subject](jira-header.png)

![Jira description requests a comparison against the signed ticket, a billing hold and retest evidence](jira-instructions.png)

These are cropped excerpts from two private screenshots. The Jira capture was taken at 2:22:06 PM Central and the Salesforce capture at 2:22:13 PM Central. Capture order and the seven-second gap say nothing about delivery time. The original screenshots contain cursor artifacts. The excerpts omit the organization URL, record ID and user details. The link check is the operator's observation. A still image cannot demonstrate navigation.

The case showed **New**. Jira showed **Idea** and **Unassigned**. Those are independent observations. There is no evidence that someone accepted the task, closed it, updated Salesforce or approved a billing change.

## How to count the test

| Record | Origin | Interpretation |
| --- | --- | --- |
| KAN-5 | The HTTP callout builder sent a sample body with a placeholder link. The item was renamed `TEST PAYLOAD`. | Intentional setup activity. Exclude from delivery and failure counts. |
| KAN-6 | Salesforce created a new case and sent its fields to Jira. | One observed creation with a working backlink. |

This original KAN-6 capture covers one creation, not retries, edits, exclusion tests or additional case submissions. Later cases and workflow checks are documented in the [workflow update](../docs/live-workflow-update.md). A single observation cannot establish duplicate prevention, latency, availability or recovery behavior.

## What can be reproduced

The [case fields](../examples/case.json) and [Jira fields](../examples/jira.json) are **sanitized reconstructions**. They preserve the case number, subject and retest wording. Both use the same invented record URL on `example.invalid`. The description is reconstructed from the displayed Jira text and the template. The check compares text locally. It cannot verify the original URL.

The [first import](replay/v1.csv), [corrected import](replay/v2.csv), [decision rows](replay/decisions.csv) and [review notes](replay/review.md) come from the local synthetic exercise. The [proposed intake](replay/intake.json) names the two affected orders for a future test. It was never sent. The original KAN-6 request concerned the Green Bay retest. It did not contain this new intake or the later local results.

Seven local checks passed on December 21, 2026. They cover the example fields, ambiguous or missing handoffs, matching a new draft to both records, the full batch, unresolved customer mappings, stale or incomplete evidence and all eight combinations of the release rules. The [test source](../tests/test_project.py) runs without access to either service.

[Walk through the evidence](../docs/demo.md) · [Review the design limits](../docs/architecture.md)
