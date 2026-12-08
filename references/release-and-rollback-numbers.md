# Release and rollback numbers

Delivery performance is four measured numbers. Record them for each service and each month, from the pipeline and the incident log, not from memory.

| Metric | Definition | Measure it from | Healthy target for a product team |
|--------|------------|-----------------|-----------------------------------|
| Deploy frequency | Production deploys per week | Pipeline runs with a production deploy step | At least 5 per week, one per day is better |
| Lead time | Hours from first commit on a change to it running in production | Commit timestamp to deploy timestamp | Under 24 hours for a median change |
| Change failure rate | Share of deploys that need a rollback, hotfix or flag-off | Deploy log tagged with an outcome | Under 15 percent |
| Time to restore | Minutes from user impact start to service restored | Incident timeline | Under 60 minutes, measured per incident |

Targets are starting points for a product team. A regulated system may set slower targets, but it should still measure all four.

## Canary schedule template

```text
Step 1: 5 percent of traffic for 15 minutes. Gate: 5xx below 0.5 percent, p95 within 10 percent of baseline.
Step 2: 25 percent for 15 minutes. Same gate.
Step 3: 100 percent. Keep the old digest warm for 60 minutes.
Abort: 5xx above 1 percent for 3 consecutive minutes, or any step's gate failing twice. Action: shift traffic to the old digest.
```

Each step names a percentage, a duration in minutes and a gate with a number. A canary without numbers is a delay, not a control.

## Rollback rehearsal template

Run the rollback once in staging before the first production release, and again after any change to the pipeline.

```text
Rollback rehearsal, 2026-11-02
Starting digest: 9a7c (current in staging)
Target digest: 4b21 (previous good release)
Steps: 1) run rollback workflow with digest 4b21, 2) wait for health checks, 3) run smoke test.
Measured: step 1 at 00:40, health checks green at 03:10, smoke test at 04:05.
Result: 4 min 5 s from decision to verified. Target was 5 min. Pass.
Data check: schema version unchanged, no migration to reverse.
```

## Rollback decision rule

Roll back when all three hold:
- The error or latency gate has failed for the window in the rollout plan.
- The most recent change is the likely cause, or the cause is unknown.
- The rollback time is shorter than the time to a confident fix.

Roll forward only when a rollback would break data compatibility, and write that reason in the design.

## Common mistakes in release numbers
- Counting a deploy to staging as a production deploy. Keep the two series apart.
- Averaging lead time. Use the median and the 90th percentile, because one large change moves an average a lot.
- Measuring rollback time from the moment someone decides to roll back, instead of from the start of user impact. Record both.
- Reporting "99.9 percent" with no window. State the window in days.
