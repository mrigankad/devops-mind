---
name: devops-mind
description: |
  Makes the agent think like a strong DevOps and platform engineer before it writes pipelines, infrastructure, release plans or runbooks: everything as code, reproducible builds, build once and promote, small frequent deploys, rollback before roll forward, least privilege, secrets outside repos, observability before launch, toil budget and cost.
  Includes a checker that reviews a deploy or platform design markdown against that checklist and red-flag phrases, and scores it out of 100.
  Use when someone says "deploy design", "platform design", "release plan", "how should we ship this", "DevOps review", or asks for a rollout or environment design.
metadata:
  version: "1.0.0"
---

# DevOps mind

## Why it exists
Most delivery incidents are not exotic. A console tweak nobody recorded, a build that pulled a new dependency at deploy time, a password in a config file, a release train of 3,000 changes, or a rollback plan that says "we will fix forward". A strong platform engineer treats the path from commit to production as a product: versioned, repeatable, observable and reversible. This skill makes the agent ask those questions before the first pipeline is written.

The thinking has three parts:
- **Code is the source of truth.** If it is not in version control and applied by a pipeline, the next engineer cannot see it.
- **Reverse before you repair.** Every change has a tested way back, measured in minutes.
- **Small and measured.** Changes are small, deploys are frequent, and each claim about speed, cost or safety has a number behind it.

## Working rules
- Scope gate first: name the system, the environments, the teams that deploy, and the change. If a figure (deploy frequency, budget, traffic) is unknown, label it as an assumption with an owner.
- Decisions are numbered (D1, D2, ...) so a reviewer can point at one.
- Every claim about speed, cost or safety carries its basis: a measurement, a calculation or a named assumption.
- Prefer the tools the team already runs. A new platform needs a reason written down.
- The output is a design, a review or a pipeline change with its design attached. A tool list is not a design.

## How to work
1. **Scope gate.** Write the system, environments, deploy owners and the change in two sentences. Stop and ask if the production path is unknown.
2. **Map the path.** List commit, build, test, artifact, promotion, deploy, verify and rollback as ordered steps, each with an owner.
3. **Decide the artifact.** Name it, its tag (commit SHA), where it is stored and how long it is kept.
4. **Write access and secrets.** For each job or role, state the permission, how the credential is issued and how long it lives.
5. **Write rollback and observability.** Name the rollback command with its measured time, and the dashboard and alert shipped before the first deploy.
6. **Count cost and toil.** Monthly cost per environment and hours per week of manual work, as figures.
7. **Check and fix.** Run `python -I scripts/check_deploy_design.py design.md`. Fix every FAIL. Decide each WARN and write one sentence on why it stays. Run again until there are no FAILs and the score is at least 90.
8. **Return** the design, the checker output and the open questions with owners.

## Output spec
A design doc with these sections, in this order:
- **Scope**: system, environments, deploy owners, change summary.
- **Delivery path**: ordered steps with an owner per step, and deploy frequency per week.
- **Artifacts**: name, tag scheme, storage, retention, digest recording.
- **Environments**: differences between environments, listed as variables.
- **Access and secrets**: roles, credential lifetime, secret store, rotation days.
- **Rollout**: strategy, canary steps with percentages and minutes, abort rule.
- **Rollback**: command, measured minutes, feature flags, data compatibility.
- **Observability**: dashboards, alerts with thresholds, log retention.
- **Cost and toil**: monthly cost per environment, toil hours per week, automation target.
- **Decisions and open questions**: numbered, each with an owner.
- **Check**: checker score and each WARN kept, with the reason.

## 1. Everything as code
Trigger: any environment, pipeline, DNS record, dashboard, alert or access rule.
Do: keep it in version control and apply it through a pipeline reviewed like application code. A console change is break-glass only: recorded and reconciled into code the same working day.
Good: "Prod network is defined in infra/network, applied by run 4412, reviewed in PR 219."
Bad: "I changed the security group in the console and will write it down later."

## 2. Reproducible builds
Trigger: any build that produces an artifact.
Do: pin the toolchain, the base image and every dependency with a lockfile or digest. The same commit must give the same digest on a clean runner.
Good: "Commit 3f2a9c built to digest 9b1e on two clean runners, identical."
Bad: "npm install at deploy time, which pulls whatever is newest that day."

## 3. Build once, promote the same artifact
Trigger: more than one environment.
Do: build one immutable artifact per commit, and promote that exact digest from test to staging to production. Environment differences come from config injected at runtime.
Good: "Digest 9b1e promoted from staging to production at 14:05, no rebuild."
Bad: "We rebuild for production with the production flag, so the shipped build was never tested."

## 4. Replace immutable artifacts, do not patch them
Trigger: servers, images, functions or configuration bundles.
Do: a change produces a new artifact. Roll the fleet onto it and retire the old instances after health checks pass. Patching a running host is not a release.
Good: "New image per release; old tasks drain after 3 passing health checks over 2 min."
Bad: "SSH in, apply the hotfix to the running box, and note it in the wiki."

## 5. Small, frequent deploys
Trigger: release planning or batching of changes.
Do: aim for at least one production deploy per working day and a median change under 200 changed lines. Track deploy frequency per week as a number.
Good: "14 production deploys last week, median change 120 lines, lead time 6 hours."
Bad: "Quarterly release train with 3,000 changed files and a two-day freeze."

## 6. Rollback before roll forward
Trigger: any plan that reaches users.
Do: write the rollback command before the deploy command, and rehearse it. During an incident, return to the last good digest or switch the flag off first, then investigate. Fix forward only when rollback is impossible, and write down why.
Good: "Rollback: redeploy digest 9a7c, measured 4 min on 2026-11-02. Flag checkout_v2 off in under 1 min."
Bad: "If something breaks we will hotfix forward."

## 7. Expand, then contract
Trigger: a schema, config key, message format or API field changes.
Do: add the new form first, run both during rollout, switch readers, and remove the old form in a later release once no reader remains. Each step must be safe to roll back.
Good: "Release 1 adds display_name; release 2 switches reads; release 4 drops name."
Bad: "Rename the column in the same deploy that starts reading the new name."

## 8. Least privilege for people and machines
Trigger: any role, token, service account or pipeline job with cloud access.
Do: grant each job only the permission it needs. Use short-lived credentials from workload identity (OIDC) instead of stored keys. Review grants every quarter and remove what is unused.
Good: "Deploy job assumes a role that updates one service, 1 hour session, trust limited to the main branch."
Bad: "Admin access key in CI secrets, shared by every repository, never rotated."

## 9. Secrets never live in repos or logs
Trigger: any credential, token, key or connection string.
Do: keep it in a secret manager, inject it at runtime, rotate on a stated schedule, and scan commits and build logs for leaks. A leaked secret is rotated first and investigated second.
Good: "Database password read from the secret store at start, rotated every 90 days, scanner runs on every push."
Bad: "A .env file committed to the repo with the production password in it."

## 10. Observability before the first deploy
Trigger: any new service, pipeline or environment.
Do: ship the dashboard, the alert thresholds and the log retention before the first real traffic. Each alert links a runbook and a rollback step.
Good: "Alert: 5xx rate above 1 percent for 5 min, dashboard and runbook linked, fired once in a staged failure."
Bad: "We will add monitoring after launch, once we know what matters."

## 11. Toil has a budget
Trigger: any manual task that repeats.
Do: log manual work in hours per week. Keep toil under 25 percent of the team's time. Automate a task on its third manual run, or sooner if it touches production.
Good: "Certificate renewal took 2 h a month by hand; automated on the third run, now 0 h."
Bad: "Every Monday someone runs the cleanup script by hand. It has always been like that."

## 12. Cost is a design input
Trigger: any new resource, scale change or environment.
Do: write the monthly cost per environment in the design, tag every resource with owner and service, set a budget alert at 80 percent, and review idle resources each week.
Good: "Staging cluster costs 1,240 USD per month; scaling to zero outside working hours saves about 38 percent."
Bad: "It is cheap enough for now."

## Questions this role asks before coding
- What is the artifact, and where is its digest recorded?
- How long does rollback take, and how was that measured?
- Who can change production, and where is that change recorded?
- Which secret does this need, where does it live, and when does it rotate?
- What do we see in the first five minutes after a deploy?
- What does this cost per month, and who pays for it?
- Can the old version run against the new config or schema?
- How many hours of manual work did this task take last month?

## Red flags
- A console or hand change with no code and no record.
- A mutable `latest` tag, or a build that runs again at deploy time.
- "Hotfix forward" as the only recovery plan.
- Shared admin access, or "everyone has admin".
- A credential written in the document, a ticket or a script.
- Monitoring, alerts or dashboards "later" or "after launch".
- Large infrequent releases, a release train or a big-bang cutover.
- "Cheap", "fine" or "should be fine" with no figure behind it.

## When not to act
- The change is one config value in a sandbox with no users. Note the path and move on.
- The user asks which tool to pick. Answer the question and do not write a platform design.
- The system is a throwaway experiment that is never deployed.
- Production figures are missing and cannot be obtained. Write the design with labelled assumptions and mark the affected decisions as blocked.

## What to return
- The design doc in output-spec order, or the review with numbered findings.
- The checker score, for example "Score: 93/100", and each WARN kept with one sentence on why.
- The open questions, each with an owner.
- One status line: `DONE`, `DONE_WITH_CONCERNS` (name each concern) or `BLOCKED` (name the missing input).

## References
- `references/deploy-design-checklist.md`: the item-by-item checklist the checker enforces, with a good answer for each.
- `references/release-and-rollback-numbers.md`: delivery metrics, canary schedule, rollback rehearsal template.
- `references/toil-and-cost-worksheet.md`: toil log, cost formula per environment, idle resource checklist.
- `scripts/check_deploy_design.py`: dependency-free checker for a design markdown file. Samples are in `scripts/examples/`.
