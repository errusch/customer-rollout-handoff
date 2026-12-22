# Reproduce the handoff

The original isolated demo already has a working Flow and rule. Review the configuration in place. A second active rule or Flow could create another task. The configuration files are instructions for the two builders. An administrator must bind the connection and rule in each environment.

The recipe below describes the original KAN-6 creation baseline. The [later workflow update](live-workflow-update.md) records added subtask, review-routing and reopen behavior; the configuration here is not a complete export of that version. The later review rule requires completed Billing and UAT-named subtasks. Rebuilding it requires an administrator to verify the live rule, field and transition details, permissions and tests in the target environment. The UAT guard, concurrency and recovery were not independently tested.

The `DEMO:` subject prefix is a trigger condition, not a sanitizer. Use only disposable synthetic case content: subject and description are sent to Jira. Access, retention, ownership, monitoring and duplicate-handling arrangements must be established for any broader use; this demo does not establish them.

## Local review

Use Python 3.10 or newer with SQLite support. No packages, network access or account logins are needed. Run these commands from the repository root.

```sh
python3 tools/handoff.py
python3 tools/rollout.py --out out/first
python3 -m unittest discover -s tests
```

The first command compares [the sanitized case](../examples/case.json) with [the sanitized Jira item](../examples/jira.json). Look for `00001027` and `KAN-6`. The second command saves the review, draft and CSVs to a new directory. Compare them with [the saved run](../evidence/replay/). The final command checks the local behavior only.

## Environment prerequisites

A separate instance needs an isolated Salesforce org with Cases, the approved callout connection and permission to use it. Jira needs a demo project, a working incoming webhook and a rule actor able to create the chosen task type. The reference uses project key `KAN`. Account access, site-specific values, approvals and activation stay with the administrators. If a prerequisite is missing, the local review still works.

Keep all credential material and the entire webhook URL inside the managed connection. Never put them in a case, the request sample, a Flow text constant or a repository file. The configuration identifies the authentication header by name only.

## Jira Automation

1. In the isolated project, inspect the **Incoming webhook** trigger. It receives JSON without an existing Jira work item. For a separate authorized build, choose the option that takes no work items from the webhook.
2. Use **Create work item** in `KAN`, type `Task`. Check required fields and the rule actor. The rule needs the following summary and description from [the configuration](../config/handoff.json).
3. Confirm the active rule and review the audit log when verifying a new case. Check the created task directly. Do not send a separate webhook request as a connectivity test.

Summary

```text
Salesforce case {{webhookData.caseNumber}}: {{webhookData.subject}}
```

Description

```text
Synthetic demo. Salesforce case: {{webhookData.caseUrl}}
{{webhookData.description}}
Triage the issue and record evidence, remediation and retest before recommending release.
```

## Salesforce Flow

| Setting | Reference configuration |
| --- | --- |
| Flow | `DEMO Case to Jira Handoff`, record-triggered on Case creation. |
| Condition | Subject starts with `DEMO:`. Use the exact uppercase prefix on disposable synthetic cases. |
| Execution | After save, on the asynchronous path. The record number and ID are available after creation. |
| HTTP action | `POST` with `application/json` through the existing named credential. In this demo the connection label was `Branchline Jira Endpoint`. |
| Authentication | The managed connection supplies `X-Automation-Webhook-Token`. Confirm the existing execution identity has the required access. |
| Request construction | Use the four string fields below in the generated request body. Assign them before invoking the action. |

When rebuilding, select the approved named credential for the HTTP action. Define the request as a JSON object and create a variable using the generated request type. On the asynchronous path, use an Assignment element to set the four properties below. Pass that variable as the callout body. The reference Flow uses `Build_Jira_Payload` for this assignment.

Use the [builder sample](../config/builder-sample.json) only to describe the body shape. **A builder test can create a task.** The example uses a reserved number and a placeholder URL. The historical builder test created KAN-5. Never count a builder test as a case-triggered result.

| Request field | Salesforce source | Destination |
| --- | --- | --- |
| `caseNumber` | `$Record.CaseNumber` as text | Jira summary, including leading zeros |
| `subject` | `$Record.Subject` | Jira summary after the number |
| `description` | `$Record.Description` | Retest request in the description |
| `caseUrl` | Text formula `caseRecordUrl` | Link in the first description line |

For a reconstruction, set the text resource `LightningOrigin` to the approved Salesforce Lightning origin without a trailing slash. Use [this formula](../config/case-url.formula) for `caseRecordUrl`. It joins that origin to `/lightning/r/Case/`, the record ID and `/view`. Keep the org-specific origin outside source control. Verify the generated request's field names and the operation path against the approved connection. Generated action and resource names can vary.

The recipe does not supply a response schema. Inspect the authorized service registration if the builder requires one. Never infer a Jira key from an HTTP success. Check that the right Flow version and rule are enabled only in the intended demo environment.

## Check a new handoff

These steps create real demo records if an authorized operator performs them. They are optional. The existing evidence is sufficient for the walkthrough.

1. Check that the previous run has a known outcome. Use `out/first/intake.json` to enter **one new** case on the synthetic account `Branchline Field Services (Demo)`. Copy only Subject and Description. Leave contact details blank. Do not resubmit the historical case.
2. Record the assigned number as text and the canonical record link. Search the isolated Jira project for that number. Review the automation audit and exclude identified builder samples. If the result is unclear, follow [the runbook](runbook.md#investigate-before-retrying).
3. In an ignored `private/` directory, record just the four fields from Salesforce using the case example's structure. Independently copy each candidate Jira key, summary and plain-text description into an array shaped like the Jira example. Preserve line breaks as `\n`. Use `[]` for no match. Include every plausible creation. Never use raw exports or session URLs.
4. Run the comparisons below. Open the Jira link only after checking its host against the intended org. Confirm the destination case number and subject. Log the check and update the owner manually.

```sh
python3 tools/handoff.py --case private/case.json --jira private/jira.json
python3 tools/rollout.py --case private/case.json --jira private/jira.json --out out/confirmed
```

The first command checks the supplied fields. The second also requires the case text to match the generated intake for this batch and puts the new references in the review. It does not issue another intake. For a different subject, use only the first command. The private comparison expects an eight-digit case number, a canonical Lightning Case URL and a `KAN` key. It cannot determine whether the supplied list is complete.

Keep readbacks and generated notes local. If the field comparison fails, check the source records and text formatting before taking action. No script contacts Salesforce or Jira.

## Product references

[Salesforce HTTP callout setup](https://help.salesforce.com/s/articleView?id=sf.flow_http_callout_configure.htm&language=en_US&type=5) · [Salesforce authentication settings](https://help.salesforce.com/s/articleView?id=platform.flow_http_callout_guidelines_authenticating.htm&language=en_US&type=5) · [Atlassian incoming webhook configuration](https://support.atlassian.com/cloud-automation/docs/configure-the-incoming-webhook-trigger-in-atlassian-automation)
