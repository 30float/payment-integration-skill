# AGENTS.md

Instructions for agents working **on this repository**. Agents using the payment skill to implement billing in another app should follow [`SKILL.md`](./SKILL.md) instead.

## Repo purpose

Public, docs-only skill for AI coding agents that plan and implement Stripe subscription billing in Next.js SaaS apps. Canonical skill instructions live in `SKILL.md`. Supporting architecture and safety guidance live in `references/`, `templates/`, and `examples/`.

This repository must never contain live credentials, customer data, or runnable payment backends.

## Verification commands

Run these from the repo root before opening or updating a PR:

```bash
bash scripts/check.sh
```

`scripts/check.sh` runs the deterministic checks in `scripts/check.py`:

- tracked-file and git-history secret scan (reports file, commit, and secret **type** only)
- required guardrail files (`.gitignore`, `AGENTS.md`, Stripe security guidance)
- required Stripe safety phrases in the skill docs
- no tracked `.env`, key, or credential files

If a package manifest is added later, also run the matching dependency audit (`npm audit`, `pip-audit`, etc.) and fix high/critical CVEs before merge.

## Secret-handling rules

- Never commit API keys, webhook signing secrets, passwords, tokens, private keys, or `.env` files.
- Never print raw secret values in logs, check output, PR bodies, issues, or chat summaries.
- If a real secret is found, report only `CRITICAL_SECRET_LEAK: <file, commit SHA, secret type>`, rotate the credential, and remove it from history.
- Stripe secret keys (`sk_`, `rk_`) and webhook signing secrets stay in server environment variables. Publishable keys (`pk_`) are the only Stripe keys that may appear in client code.
- Do not add example snippets that contain realistic-looking live keys.

## Git and merge rules

- Do not push directly to `main`.
- Do not merge your own PR.
- Do not enable auto-merge.
- Open a PR targeting the default branch and wait for independent QA.
- Auto-merge is forbidden unless an independent reviewer records **QA PASS**.

## 2-strike stop rule

If the same verification command fails twice after a fix attempt, stop. Do not keep retrying the same change. Report the failing command, the two failure outputs, and the remaining blocker.
