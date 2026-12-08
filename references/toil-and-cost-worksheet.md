# Toil and cost worksheet

Two numbers decide where platform time goes: hours of manual work per week (toil) and money per month per environment (cost). Both belong in the design, with a name, an owner and a date.

## Toil log

Log every manual task for two weeks before deciding what to automate. One row per occurrence.

| Date | Task | Who | Minutes | Touches production | Times done this quarter |
|------|------|-----|---------|--------------------|-------------------------|
| 2026-11-03 | Renew internal certificate | ops on-call | 120 | no | 3 |
| 2026-11-04 | Clear stuck queue messages | ops on-call | 25 | yes | 9 |
| 2026-11-05 | Copy build artifact to a bucket | release lead | 15 | no | 6 |

Summary line for the design: "Toil: 2.3 hours per week across 3 tasks, 14 percent of the on-call budget."

Decision rules:
- Automate a task on its third manual run.
- Automate sooner when it touches production, because a manual production step is also a risk.
- Keep toil under 25 percent of the team's time. Above that, the next sprint is automation, not features.
- Delete a task that nobody needs before automating it.

## Cost per environment

Write the monthly cost for each environment in one table.

| Environment | Compute | Storage | Network | Other | Total per month |
|-------------|---------|---------|---------|-------|-----------------|
| production | 3,900 USD | 410 USD | 620 USD | 150 USD | 5,080 USD |
| staging | 1,040 USD | 90 USD | 60 USD | 50 USD | 1,240 USD |
| development | 310 USD | 20 USD | 10 USD | 0 USD | 340 USD |

Formula: total per environment equals the sum of the rows, and the design states the currency once. Use the cloud bill for the last full month, not the list price.

## Cost controls to state in the design

- Tag every resource with `owner`, `service` and `environment`. A resource with no owner tag is reviewed first.
- Budget alert at 80 percent of the monthly figure, sent to the owner and the finance contact.
- Scale-to-zero or schedule for non-production environments outside working hours. State the expected saving as a percent, from the bill.
- Review idle resources weekly: unattached volumes, load balancers with no targets, snapshots older than the retention policy.
- Retention for logs and snapshots in days, written in the design. Unbounded retention is a cost decision nobody made.

## Worked example

Staging runs 1,240 USD per month. Scaling the node group to zero from 19:00 to 07:00 on weekdays and all weekend cuts compute hours by about 62 percent, which the bill shows as about 640 USD per month saved. The change takes one pipeline run and needs an approval from the service owner.

## Questions the worksheet answers
- Which task costs the most hours, and how often does it happen?
- Which environment costs the most per user it serves?
- Which resource has no owner, and what does it cost per month?
