#!/usr/bin/env python3
"""Review a deploy or platform design (markdown) against the devops-mind checklist.

Usage:
    python check_deploy_design.py design.md

Checks that the design covers scope and owners, the delivery path, immutable
artifacts with digests, build-once promotion, pinning, least-privilege access,
secrets handling, rollout steps, rollback, observability, toil and cost. It
also reads four figures: deploy frequency per week, rollback minutes, monthly
cost and toil hours. Red-flag phrases (console changes, latest tags, fix-forward
only, credentials in the doc) take points off.

Each check prints OK, WARN or FAIL. Score: OK counts 1, WARN counts 0.5, FAIL
counts 0, over all checks, then each red flag takes points off (FAIL 5, WARN 2),
never below 0. Exit code is always 0.
"""
import argparse
import re

DIGIT = re.compile(r"\d")

# (label, patterns, need). OK when at least `need` patterns hit, WARN when at
# least one hits, FAIL when none hit.
KEYWORD_CHECKS = [
    ("scope: system, environments and owners",
     [r"scope|system|service", r"environment", r"owner"], 3),
    ("delivery path: ordered steps and frequency",
     [r"commit", r"build", r"deploy", r"per (week|day)|frequency"], 3),
    ("artifacts: immutable tag and digest",
     [r"artifact", r"digest|sha|immutable", r"tag"], 2),
    ("build once: same artifact promoted",
     [r"promot", r"build once|same artifact|no rebuild|rebuild"], 1),
    ("pinning: lockfile, base digest or version",
     [r"pin|lockfile|lock file|digest", r"version"], 1),
    ("access: least privilege per job or role",
     [r"least privilege|scoped|per[- ]job|role", r"ttl|short[- ]lived|session|oidc"], 2),
    ("secrets: store, injection and rotation",
     [r"secret", r"rotat", r"secret store|secrets manager|vault|key store"], 2),
    ("rollout: strategy with steps",
     [r"canary|blue[- ]green|progressive|rolling|percent"], 1),
    ("rollback: command and measured time",
     [r"rollback|roll back|revert", r"rehears|measured|tested"], 2),
    ("observability: dashboards, alerts and logs",
     [r"dashboard", r"alert", r"log"], 3),
    ("toil: hours tracked and automation target",
     [r"toil", r"automat"], 2),
    ("cost: monthly figure and budget owner",
     [r"cost|spend|budget", r"per month|monthly|/month", r"tag|owner"], 2),
    ("decisions: numbered, open questions owned",
     [r"\bD\d+\b|decision", r"open question|owner"], 1),
]

# (topic regex, unit regex, label). A figure is a line with the topic, a digit and the unit.
FIGURES = [
    (r"deploy|release", r"\b(day|week|month)\b", "deploy frequency per week"),
    (r"rollback|roll back|revert", r"\b(min|minutes|sec|seconds)\b", "rollback time in minutes"),
    (r"cost|spend|budget", r"month|USD|EUR|INR|\$", "monthly cost"),
    (r"toil", r"hour|hrs|h/week|%", "toil hours"),
]

# (regex, message, penalty, mode). mode "no-number" skips lines that carry a digit.
RED_FLAGS = [
    (r"console|click ?ops|manual(ly)? (change|edit|tweak)|hand[- ]edit", "change made outside code", 5, "always"),
    (r"\blatest\b|hotfix forward|fix forward (only|always)", "mutable tag or fix-forward-only plan", 5, "always"),
    (r"shared (admin|root|login)|root access for|everyone has admin", "shared or broad admin access", 5, "always"),
    (r"(password|secret|token)\s*[:=]\s*\S+", "credential written in the doc", 5, "always"),
    (r"ssh (into|to) (the )?(prod|production)|run (it|the script) by hand", "manual production change", 5, "always"),
    (r"monitoring (later|after launch)|alerts? later|add (dashboards|monitoring) later", "observability deferred", 2, "always"),
    (r"quarterly (release|deploy)|release train|big[- ]bang", "large infrequent releases", 2, "always"),
    (r"works on my machine|it works locally", "no reproducible environment", 2, "always"),
    (r"\b(cheap|fine|should be fine|we will see)\b", "claim with no figure", 2, "no-number"),
    (r"\b(TBD|TODO)\b|\?\?\?", "unresolved TBD or TODO", 2, "always"),
]


def has(text, pattern):
    return re.search(pattern, text, re.I) is not None


def lines_with(text, pattern):
    return [ln for ln in text.splitlines() if re.search(pattern, ln, re.I)]


def keyword_result(text, label, patterns, need):
    hits = [p for p in patterns if has(text, p)]
    if len(hits) >= need:
        return "OK", f"{label}: {len(hits)} of {len(patterns)} signals found"
    if hits:
        missing = [p for p in patterns if p not in hits]
        return "WARN", f"{label}: {len(hits)} of {need} needed signals, missing {missing[0]}"
    return "FAIL", f"{label}: no signal found"


def figure_result(text, topic, unit, label):
    figs = [ln for ln in lines_with(text, topic) if DIGIT.search(ln) and re.search(unit, ln, re.I)]
    if figs:
        return "OK", f"figure: {label} stated with a number and unit"
    if lines_with(text, topic):
        return "WARN", f"figure: {label} named but no number with a unit"
    return "FAIL", f"figure: {label} not stated"


def run(text):
    res = [keyword_result(text, label, patterns, need) for label, patterns, need in KEYWORD_CHECKS]
    res += [figure_result(text, topic, unit, label) for topic, unit, label in FIGURES]
    return res


def red_flags(text):
    found = []
    for pattern, message, penalty, mode in RED_FLAGS:
        for ln in lines_with(text, pattern):
            if mode == "no-number" and DIGIT.search(ln):
                continue
            found.append((message, penalty, ln.strip()[:90]))
            break
    return found


def score(res, flags):
    total = len(res)
    base = 100 * (sum(1 for s, _ in res if s == "OK") + 0.5 * sum(1 for s, _ in res if s == "WARN")) / total
    return max(0, round(base - sum(p for _, p, _ in flags)))


def main():
    ap = argparse.ArgumentParser(description="Review a deploy or platform design against the devops-mind checklist.")
    ap.add_argument("design", help="path to the design markdown file")
    args = ap.parse_args()
    try:
        with open(args.design, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as exc:
        print(f"Could not read {args.design}: {exc}")
        print("Score: 0/100")
        return 0

    res = run(text)
    flags = red_flags(text)
    print(f"Deploy design check: {args.design}")
    print()
    for status, msg in res:
        print(f"[{status:<4}] {msg}")
    for msg, penalty, ln in flags:
        status = "FAIL" if penalty >= 5 else "WARN"
        print(f"[{status:<4}] red flag: {msg} (-{penalty}): \"{ln}\"")
    ok = sum(1 for s, _ in res if s == "OK")
    warn = sum(1 for s, _ in res if s == "WARN")
    fail = sum(1 for s, _ in res if s == "FAIL")
    print()
    print(f"OK {ok}  WARN {warn}  FAIL {fail}  of {len(res)} checks, {len(flags)} red flags")
    print(f"Score: {score(res, flags)}/100")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
