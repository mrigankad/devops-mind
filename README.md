<p align="center"><img src="assets/logo.png" width="88" alt="devops-mind logo"></p>
<h1 align="center">devops-mind</h1>
<p align="center">How a strong DevOps engineer thinks: everything as code, reproducible builds, small deploys, rollback first, least privilege, no secrets in repos.</p>
<p align="center"><a href="https://github.com/mrigankad/devops-mind/releases"><img src="https://img.shields.io/github/v/release/mrigankad/devops-mind?color=111111&label=release" alt="release"></a> <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-111111" alt="MIT"></a> <img src="https://img.shields.io/badge/python-3.8%2B-111111?logo=python&logoColor=white" alt="python"> <img src="https://img.shields.io/badge/Claude%20Code-skill-111111?logo=anthropic&logoColor=white" alt="Claude Code skill"></p>
<p align="center"><img src="assets/hero.png" alt="devops-mind"></p>
## What it does
Makes the agent think like a strong DevOps and platform engineer before it writes pipelines, infrastructure, release plans or runbooks: everything as code, reproducible builds, build once and promote, small frequent deploys, rollback before roll forward, least privilege, secrets outside repos, observability before launch, toil budget and cost. Includes a checker that reviews a deploy or platform design markdown against that checklist and red-flag phrases, and scores it out of 100. Use when someone says "deploy design", "platform design", "release plan", "how should we ship this", "DevOps review", or asks for a rollout or environment design.

## How it works
1. **Scope gate.** Write the system, environments, deploy owners and the change in two sentences. Stop and ask if the production path is unknown.
2. **Map the path.** List commit, build, test, artifact, promotion, deploy, verify and rollback as ordered steps, each with an owner.
3. **Decide the artifact.** Name it, its tag (commit SHA), where it is stored and how long it is kept.
4. **Write access and secrets.** For each job or role, state the permission, how the credential is issued and how long it lives.
5. **Write rollback and observability.** Name the rollback command with its measured time, and the dashboard and alert shipped before the first deploy.
6. **Count cost and toil.** Monthly cost per environment and hours per week of manual work, as figures.
7. **Check and fix.** Run `python -I scripts/check_deploy_design.py design.md`. Fix every FAIL. Decide each WARN and write one sentence on why it stays. Run again until there are no FAILs and the score is at least 90.
8. **Return** the design, the checker output and the open questions with owners.

## Install
```sh
git clone https://github.com/mrigankad/devops-mind ~/.claude/skills/devops-mind
```
Restart Claude Code, then ask for it by name or run `/devops-mind`.

## Check the output
Every run ends with a checker pass. You can also run it yourself, no dependencies:
```sh
python scripts/check_deploy_design.py scripts/examples/design.bad.md
```

## The rules (12)
| # | Rule |
|---|---|
| 1 | Everything as code |
| 2 | Reproducible builds |
| 3 | Build once, promote the same artifact |
| 4 | Replace immutable artifacts, do not patch them |
| 5 | Small, frequent deploys |
| 6 | Rollback before roll forward |
| 7 | Expand, then contract |
| 8 | Least privilege for people and machines |
| 9 | Secrets never live in repos or logs |
| 10 | Observability before the first deploy |
| 11 | Toil has a budget |
| 12 | Cost is a design input |

Full rules with examples are in [SKILL.md](SKILL.md).

## Repo layout
| Path | What |
|---|---|
| `SKILL.md` | the skill Claude loads |
| `references/deploy-design-checklist.md` | deploy design checklist |
| `references/release-and-rollback-numbers.md` | release and rollback numbers |
| `references/toil-and-cost-worksheet.md` | toil and cost worksheet |
| `scripts/check_deploy_design.py` | output checker |

## Part of a set
One of a family of Claude Code skills that ship with a checker and a designed README. See also [humanize](https://github.com/mrigankad/humanize).

## Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md).

## License
[MIT](LICENSE)
