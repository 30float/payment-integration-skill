#!/usr/bin/env python3
"""Deterministic repo checks for payment-integration-skill.

Secret findings are reported as file, commit, and type only. Raw values are never printed.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

REQUIRED_FILES = [
    "AGENTS.md",
    ".gitignore",
    "SKILL.md",
    "README.md",
    "references/stripe-security.md",
    "references/webhook-truth-model.md",
    "references/stripe-default-architecture.md",
    "scripts/check.sh",
    "scripts/check.py",
]

REQUIRED_GITIGNORE_PATTERNS = [
    ".env",
    ".env.*",
    "*.pem",
    "*.key",
]

REQUIRED_PHRASES = {
    "AGENTS.md": [
        "Do not push directly to `main`",
        "QA PASS",
        "2-strike stop rule",
        "Never print raw secret values",
    ],
    "SKILL.md": [
        "references/stripe-security.md",
        "raw request body",
        "client-supplied price",
        "idempoten",
        "trusted application origin",
    ],
    "references/stripe-security.md": [
        "raw request body",
        "idempoten",
        "NEXT_PUBLIC_",
        "untrusted price ID",
        "trusted application origin",
        "tolerance to `0`",
    ],
    "references/webhook-truth-model.md": [
        "raw request body",
        "idempoten",
        "Stripe-Signature",
    ],
    "references/stripe-default-architecture.md": [
        "server",
        "price",
        "authenticated",
    ],
    "templates/verification-checklist.md": [
        "client-supplied",
        "duplicate",
        "invalid signature",
    ],
}

SECRET_PATTERNS = [
    ("stripe_live_secret", re.compile(r"sk_live_[A-Za-z0-9]{8,}")),
    ("stripe_live_restricted", re.compile(r"rk_live_[A-Za-z0-9]{8,}")),
    ("stripe_webhook_secret", re.compile(r"whsec_[A-Za-z0-9]{16,}")),
    ("stripe_test_secret", re.compile(r"sk_test_[A-Za-z0-9]{8,}")),
    ("stripe_test_restricted", re.compile(r"rk_test_[A-Za-z0-9]{8,}")),
    ("aws_access_key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("github_pat", re.compile(r"ghp_[A-Za-z0-9]{20,}")),
    ("github_fine_pat", re.compile(r"github_pat_[A-Za-z0-9_]{20,}")),
    ("private_key_block", re.compile(r"-----BEGIN (?:RSA |OPENSSH |EC |DSA |ENCRYPTED )?PRIVATE KEY-----")),
    ("slack_token", re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}")),
]

SENSITIVE_NAME = re.compile(
    r"(^|/)\.env($|\.)|(^|/)id_rsa|(^|/)id_ed25519|\.pem$|\.p12$|\.pfx$|credentials\.json$",
    re.IGNORECASE,
)

PLACEHOLDER = re.compile(
    r"(?i)(your[_-]?|example|placeholder|replace|changeme|dummy|sample|<[^>]+>|\$\{|\.\.\.)"
)


def run_git(args: list[str]) -> str:
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True, stderr=subprocess.DEVNULL)


def fail(errors: list[str], message: str) -> None:
    errors.append(message)


def scan_text(text: str) -> list[str]:
    hits: list[str] = []
    for kind, pattern in SECRET_PATTERNS:
        for match in pattern.finditer(text):
            window = text[max(0, match.start() - 40) : match.end() + 40]
            if PLACEHOLDER.search(window) or PLACEHOLDER.search(match.group(0)):
                continue
            hits.append(kind)
    return hits


def check_required_files(errors: list[str]) -> None:
    for relative in REQUIRED_FILES:
        if not (ROOT / relative).is_file():
            fail(errors, f"missing required file: {relative}")


def check_gitignore(errors: list[str]) -> None:
    path = ROOT / ".gitignore"
    if not path.is_file():
        fail(errors, "missing .gitignore")
        return
    content = path.read_text(encoding="utf-8")
    for pattern in REQUIRED_GITIGNORE_PATTERNS:
        if pattern not in content:
            fail(errors, f".gitignore missing pattern: {pattern}")


def check_phrases(errors: list[str]) -> None:
    for relative, phrases in REQUIRED_PHRASES.items():
        path = ROOT / relative
        if not path.is_file():
            fail(errors, f"missing file for phrase check: {relative}")
            continue
        text = path.read_text(encoding="utf-8")
        lowered = text.lower()
        for phrase in phrases:
            haystack = lowered if phrase.islower() or phrase == "idempoten" else text
            needle = phrase.lower() if haystack is lowered else phrase
            if needle not in haystack:
                fail(errors, f"{relative} missing required guidance: {phrase}")


def check_tracked_sensitive_files(errors: list[str]) -> None:
    tracked = run_git(["ls-files"]).splitlines()
    for path in tracked:
        if SENSITIVE_NAME.search(path) and not path.endswith(".env.example"):
            fail(errors, f"tracked sensitive file: {path}")


def check_working_tree_secrets(errors: list[str]) -> None:
    tracked = run_git(["ls-files"]).splitlines()
    for path in tracked:
        full = ROOT / path
        if not full.is_file():
            continue
        try:
            text = full.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for kind in scan_text(text):
            fail(errors, f"CRITICAL_SECRET_LEAK: {path}, working_tree, {kind}")


def check_history_secrets(errors: list[str]) -> None:
    commits = run_git(["rev-list", "--all"]).splitlines()
    seen: set[tuple[str, str]] = set()
    for commit in commits:
        files = run_git(["ls-tree", "-r", "--name-only", commit]).splitlines()
        for path in files:
            if SENSITIVE_NAME.search(path) and not path.endswith(".env.example"):
                fail(errors, f"CRITICAL_SECRET_LEAK: {path}, {commit}, sensitive_filename")
            try:
                blob = run_git(["rev-parse", f"{commit}:{path}"]).strip()
            except subprocess.CalledProcessError:
                continue
            key = (blob, path)
            if key in seen:
                continue
            seen.add(key)
            try:
                text = run_git(["show", f"{commit}:{path}"])
            except subprocess.CalledProcessError:
                continue
            for kind in scan_text(text):
                fail(errors, f"CRITICAL_SECRET_LEAK: {path}, {commit}, {kind}")


def check_manifests(errors: list[str]) -> None:
    manifests = [
        "package.json",
        "package-lock.json",
        "yarn.lock",
        "pnpm-lock.yaml",
        "requirements.txt",
        "Pipfile",
        "go.mod",
        "Cargo.toml",
    ]
    present = [name for name in manifests if (ROOT / name).exists()]
    if present:
        fail(
            errors,
            "package manifest present; run the matching dependency audit and update this check: "
            + ", ".join(present),
        )


def main() -> int:
    os.chdir(ROOT)
    errors: list[str] = []
    check_required_files(errors)
    check_gitignore(errors)
    check_phrases(errors)
    check_tracked_sensitive_files(errors)
    check_working_tree_secrets(errors)
    check_history_secrets(errors)
    check_manifests(errors)

    if errors:
        print("CHECK_FAILED")
        for error in errors:
            print(f"- {error}")
        if any(item.startswith("CRITICAL_SECRET_LEAK:") for item in errors):
            print("CRITICAL_SECRET_LEAK: see findings above (values redacted)")
        else:
            print("CRITICAL_SECRET_LEAK: none")
        return 1

    print("CHECK_PASSED")
    print("CRITICAL_SECRET_LEAK: none")
    print("manifests: none")
    return 0


if __name__ == "__main__":
    sys.exit(main())
