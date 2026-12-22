# Why this rollout

The December 21, 2026 portfolio review compared four project ideas against 500 saved role descriptions across 410 employer groups. Customer rollout and cutover had the widest direct fit, with 183 roles at 171 groups. Those counts reflect judgments about duties in that selection. They do not measure hiring demand.

The recurring question was how an implementation lead would know the customer could use the new system. Branchline follows one charge from a signed ticket to the release decision.

| Saved role | Responsibility in the posting | Where it appears here |
| --- | --- | --- |
| [Fleetworthy, Implementation Specialist, Enterprise](https://job-boards.greenhouse.io/bestpass/jobs/4734695006) · I002 | Confirm sold scope and validate account and asset assignments across locations. | The [cutover scope](cutover.md) fixes the batch. The [mapping](../data/crosswalk.csv) shows why the right count can conceal the wrong assignment. |
| [Upshop, Implementation Consultant](https://job-boards.greenhouse.io/upshop/jobs/5223885007) · P299 | Map incoming data, validate business outcomes and support launch. | The [SQL comparison](../config/reconcile.sql) checks who would receive the invoice. |
| [AssetWatch, Salesforce Business Systems Analyst](https://job-boards.greenhouse.io/assetwatch/jobs/4734571005) · O010 | Triage Salesforce requests, manage Jira work and coordinate user acceptance. | [The handoff](../evidence/README.md) puts a retest request in Jira. [The acceptance record](acceptance.md) identifies who must verify it. |
| [NiCE, Senior Program Manager, Forward Deployed Engineering](https://job-boards.greenhouse.io/nice/jobs/5036136101) · T038 | Reconcile customer commitments with delivery work and report progress. | The [support procedure](runbook.md) requires someone to confirm the task and update the customer case. |
| [Linear, Implementation Manager](https://jobs.ashbyhq.com/Linear/cec84487-60f2-4216-a514-dcf190c86c1e) · P100 | Plan rollout waves and own the first month after launch. | The [Appleton decision](cutover.md#what-can-move) and [day 30 review](runbook.md#transfer-to-support) give the team a phased option and a follow-up. |
| [hh2 Cloud Services, Implementation Project Manager](https://www.hh2.com/careers/project-manager) · I023 | Obtain client sign-off and transfer responsibility directly to Support. | The [transfer procedure](runbook.md#transfer-to-support) keeps Implementation responsible until Support acknowledges coverage. |

The references are from the saved `PortfolioIdeas.md` and `PortfolioFit.tsv` review. Job links are historical and may expire. AssetWatch and NiCE were partial matches for the full rollout and especially relevant to the handoff. These examples explain the project choices. No employer participated in the exercise or supplied customer data.
The review files are not included in this repository, so the counts cannot be checked here.
