# Monday billing decision

**Hold the switch for all three branches.** Keep billing in the legacy system and block the central invoice file. Both systems show 18 orders worth $11,000. Two draft invoices would charge the wrong customers.

Branchline Field Services is a fictional customer. Its planned cutover is Monday, June 8, 2026, at 6:00 AM Central. The [Salesforce and Jira demonstration](../evidence/README.md) took place separately on December 21.

The legacy routing and central-file block are operating instructions in the scenario; no connector here blocks or releases a file. The amounts are fictional exposure, not savings achieved.

| Work order | Signed ticket | Draft invoice | At risk |
| --- | --- | --- | ---: |
| WO-1048, Madison | Lakeside Dental | Northline Foods | $845 |
| WO-1051, Green Bay | Fox River Studio | Monroe Market | $405 |

Madison and Green Bay each use customer IDs 1042 and 1088. The first import took the first matching ID in the file. Reversing the two matches for either ID would change who gets billed. The correction must match each ID within its branch and stop on missing or ambiguous matches.

## What can move

The proposed scope covers the 18 completed orders through the first invoice review. Dispatch stays open. New completions go on a separate change list. Historical invoices and payment collection stay outside this cutover.

| Option | Central billing | Legacy billing | Decision |
| --- | ---: | ---: | --- |
| Delay all | 0 | 18 jobs, $11,000 | Keep one billing queue while the team checks the fix. |
| Move Appleton only | 6 jobs, $4,050 | 12 jobs, $6,950 | Consider only if Billing can isolate both queues. A clean Appleton file alone cannot establish that. |
| Move all three | 18 jobs, $11,000 | 0 | Reconsider after both failed orders and all 16 controls pass against the signed tickets. |

## Proposed cutover call

All times are Central. The checkpoint times are part of the exercise.

| When | Who | Required action |
| --- | --- | --- |
| 5:15 AM | Dispatch lead | Save the source batch and ticket list. Track later completions, edits and orders already billed. |
| 5:30 AM | Migration lead and billing clerk | Run the full import. Compare every draft to the signed ticket. Keep the original failures with the [retest record](acceptance.md). |
| 5:45 AM | Implementation lead | Present the exceptions and options. For a split, prove the two queues have no orders in common and cover all 18 exactly once. Confirm independent routing with both operators. |
| 6:00 AM | Billing lead and customer sponsor | Billing signs off on the tested file. The sponsor records the decision, exact scope, file revision, time and approvers. Missing approval keeps all branches on legacy. |
| 7:00 AM | Implementation lead | Update branch leads and Support on unresolved work, who owns each item and the next review time. |

Even a `READY FOR REVIEW` result needs human approval. A changed file or branch selection requires a fresh check and approval. Before any later attempt, remove orders already billed from the proposed transfer and reconcile the change list. If a released file fails, [stop both queues and account for posted invoices](runbook.md#stop-and-recover).

## Draft update for branch leads

> Please continue using legacy billing at all three branches. We found two drafts totaling $1,250 assigned to the wrong accounts. The migration team is checking the customer mapping by branch. Billing will compare all 18 drafts with the signed tickets before we ask for approval. Please flag changes to those orders with Dispatch. We'll update you at 7:00 AM Central.
