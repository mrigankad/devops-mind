# Deploy design checklist

Each row is one item the checker looks for. A design passes an item when it states the answer in its own words, with a number where the row says so.

| # | Item | What a good answer contains | Typical gap |
|---|------|-----------------------------|-------------|
| 1 | Scope | System name, environments, deploy owners, one-sentence change | "The platform" with no owner |
| 2 | Delivery path | Ordered steps from commit to verify, owner per step, deploys per week | A diagram with no owners |
| 3 | Artifact | Name, tag = commit SHA, digest recorded, retention in days | Tag `latest`, no digest |
| 4 | Build once | Same digest promoted through each environment | "We rebuild for production" |
| 5 | Pinning | Lockfile, base image digest, toolchain version | `npm install` at deploy time |
| 6 | Access | Per-job role, session length in hours or minutes, trust scope | "Admin key in CI" |
| 7 | Secrets | Store name, injection method, rotation in days | Secret in a file or a wiki |
| 8 | Rollout | Strategy, percentages, minutes per step, abort rule | "Rolling update" with no abort rule |
| 9 | Rollback | Command, measured minutes, flag names, data compatibility | "Hotfix forward" |
| 10 | Observability | Dashboard name, alert with threshold and window, log retention in days | "Monitoring later" |
| 11 | Toil | Hours per week of manual work, automation target | Silent acceptance of manual steps |
| 12 | Cost | Monthly figure per environment, budget alert percent, owner | "Cheap enough" |
| 13 | Decisions | Numbered decisions, each open question with an owner | Open items with no owner |

## Worked example: rollout row

Weak: "We roll out gradually and watch the errors."

Strong: "Rollout: 5 percent for 15 min, then 25 percent for 15 min, then 100 percent. Abort and roll back when the 5xx rate is above 1 percent for 3 consecutive minutes or p95 latency is above 600 ms."

The strong version names the steps, the time in each step, the abort signal and the threshold. A reviewer can check each one against the dashboard.

## Worked example: access row

Weak: "The pipeline has the permissions it needs."

Strong: "Access: the deploy job assumes role `svc-deploy-orders` through OIDC. The role may update one ECS service and read one parameter path. Session length 1 hour. Trust is limited to the `main` branch and the `release` environment with a required reviewer."

## How to use this list
- Walk the rows in order. Write the answer for each row before the design gets a second page.
- If a row cannot be answered, write the gap as an open question with an owner. Do not fill it with a plausible guess.
- The checker only detects keywords and figures. A row can pass the check and still be weak. Read each answer once.
