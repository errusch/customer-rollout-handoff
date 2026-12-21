# Billing review

Synthetic rehearsal. No invoices or system updates.

| Checkpoint | Selected | Draft value | Wrong or unresolved | Decision | Rule |
| --- | ---: | ---: | ---: | --- | --- |
| First import | 18 | $11,000.00 | 2 | HOLD | `wrongRecipient` |
| Appleton only | 6 | $4,050.00 | 0 | HOLD | `awaitingRetest` |
| Corrected import | 18 | $11,000.00 | 0 | HOLD | `awaitingRetest` |
| Billing retest | 18 | $11,000.00 | 0 | READY FOR REVIEW | `sponsorReview` |

## Retest notes for case 00001027 and KAN-6

The case and key come from the sanitized demo. These notes have not been sent.

| Order | Branch | Local ID | Signed | First import | Corrected | Charge |
| --- | --- | --- | --- | --- | --- | ---: |
| WO-1048 | MAD | 1042 | BA-711 | BA-310 | BA-711 | $845.00 |
| WO-1051 | GB | 1088 | BA-624 | BA-405 | BA-624 | $405.00 |

First import exposure was $1,250.00. After correction, 18 of 18 drafts match their tickets.

Billing must confirm the current file and both queues. The customer sponsor owns approval.
Support must verify the actual Jira disposition and update Salesforce manually.
