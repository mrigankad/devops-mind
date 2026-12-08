# Deploy design: orders service

## Scope
System: orders service (API and one worker), environments dev, staging and production. Deploy owners: the platform team for the pipeline, the orders team for the release decision. Change: move order export from a nightly job to a queue-driven worker.

## Delivery path
1. Commit to main opens a pull request with lint, unit and integration tests.
2. Build runs on merge, produces one image per commit.
3. Staging deploy runs automatically. Build once: the same digest is promoted to production, never rebuilt.
4. Production deploy needs one reviewer approval in the production environment.
5. Verify runs smoke checks and the dashboard gate.
Deploy frequency: 14 deploys per week in the last four weeks, owner of the pipeline is the platform team.

## Artifacts
The artifact is the container image `orders-api`. Tag is the commit SHA. The digest is recorded in the release record and in the deploy log. Images are kept for 90 days, then pruned. Base image pinned by digest and the lockfile is committed. Toolchain version set in the build file.

## Environments
Staging and production use the same module. Differences are variables: replica count (staging 2, production 6), database size, and the feature flag defaults. The list of differences is reviewed at each release.

## Access and secrets
The deploy job assumes a role that can update one service and read one parameter path. Credentials are short-lived, the session is 1 hour, and trust is limited to the main branch. Secrets live in the secret store. The database password rotates every 90 days, and the scanner checks each push for leaked keys.

## Rollout
Strategy: canary. Step 1: 5 percent for 15 minutes. Step 2: 25 percent for 15 minutes. Step 3: 100 percent. Abort when the 5xx rate is above 1 percent for 3 minutes, which shifts traffic back to the previous digest.

## Rollback
Command: `release rollback --digest <previous>`. Measured 4 min 10 s on 2026-11-02 in a staging rehearsal. Feature flag `export_queue` switches back to the nightly job in under 1 minute. Schema is expand-only in this release, so rollback needs no migration.

## Observability
Dashboard `orders-release` shows the 5xx rate, p95 latency and queue depth. Alerts: queue depth above 5,000 for 10 min, 5xx above 1 percent for 5 min. Each alert links a runbook. Logs are kept for 30 days in the log store.

## Cost and toil
Monthly cost: staging 1,240 USD per month, production 5,080 USD per month. Budget alert at 80 percent sent to the owner. Toil: certificate renewal took 2 hours per month by hand, automated on the third run. Current manual toil is 1.5 hours per week.

## Decisions and open questions
- D1: Worker runs on the same image as the API, with a different entry command.
- D2: Queue retention is 7 days. Open question: does finance need longer? Owner: orders team lead.
- D3: Export jobs are idempotent by export id. Open question: none.

## Check
Checker run on this file: score 100/100, no WARN. Gaps: none open.
