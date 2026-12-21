# Walk through the Green Bay retest

A reviewer can follow this path on GitHub without a Salesforce or Jira login. The screenshots show the integration. The files show what the implementation team would do with the request.

## Find the customer

Open [Dispatch](../data/dispatch.csv) and locate WO-1051. The job is in Green Bay, local customer 1088, amount 40,500 cents. The [ticket ledger](../data/tickets.csv) identifies BA-624.

Look at rows 2 and 4 in the [crosswalk](../data/crosswalk.csv). Both use 1088. The [first import](../evidence/replay/v1.csv) found two matches and used row 2. Monroe Market would have received Fox River Studio's $405 charge. WO-1049 used the same row correctly for Madison. The batch total stays the same either way.

## Follow the request

Open the [Salesforce and Jira captures](../evidence/README.md). Compare the subject and all eight digits of the case number. Read the work instruction below the Jira heading. Billing needs to compare the corrected draft to the ticket before lifting the hold.

The customer conversation stays in Salesforce. The delivery team gets the work in Jira. Someone still needs to take ownership and report the result back. Creating KAN-6 completed only the initial handoff.

## Make the call

Compare [the corrected row](../evidence/replay/v2.csv) with the [four decisions](../evidence/replay/review.md). WO-1051 now uses row 4. The corrected batch stays on hold until the separate acceptance record agrees with the current revision. Check WO-1048 as well. The same lookup error went the other direction in Madison.

Appleton has $4,050 in clean drafts. The team has a proposed split file and no accepted split rehearsal. Keep all three branches on legacy until Billing proves which queue owns each job. The [decision memo](cutover.md) assigns the call and first follow-up.

## Try one change locally

From the repository root, use an unused folder under `out`. This example changes one synthetic test to the previous revision while keeping all charges and customer accounts correct.

```sh
python3 -c "from shutil import copytree; copytree('data', 'out/stale')"
python3 -c "from pathlib import Path; p=Path('out/stale/retest.csv'); p.write_text(p.read_text().replace('v2,WO-1051','v1,WO-1051'))"
python3 tools/rollout.py --data out/stale
```

The final row changes to `HOLD` with `awaitingRetest` and the process returns 1. Run `python3 tools/rollout.py` again to use the unchanged source files. The last row returns to `READY FOR REVIEW`.

For an authorized new demonstration, use [the configured Flow and a fresh case](setup.md#check-a-new-handoff). Running the commands here never contacts either service.
