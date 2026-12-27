#!/usr/bin/env python3
"""Recompute the 2026-12-22..2026-12-27 table in docs/yield.md from the receipts here.

Reads every yield-*.json in this directory. An entry is counted only when
green_on_head is true; other entries are reported as head-fail excluded.
A (repo, pr) pair is counted once even if it appears in two files
(floci-io/floci-ui #497 was measured in both its API and frontend suites).
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DOC = ROOT.parent / "yield.md"

# Totals of the original 21 rows already in docs/yield.md (6 foundation rows
# plus the 15-PR cornerstone batch); kept here so the combined sample can be
# printed without parsing the prose of the old sections.
OLD_SAMPLE = {
    "repos": 5,
    "prs": 21,
    "tests": 238,
    "assertion": 91,
    "runtime": 35,
    "build": 78,
    "unknown": 9,
    "green": 25,
    "prs_with_assertion": 19,
}

MARK = {"intlify/vue-i18n": "†", "floci-io/floci-ui": "‡"}


def load():
    entries = []
    for path in sorted(ROOT.glob("yield-*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, list):
            raise SystemExit(f"{path.name}: expected a JSON list")
        entries.extend(data)
    return entries


def summarize(entries):
    per_repo = defaultdict(
        lambda: {"prs": set(), "has_assertion": set(), "tests": Counter(), "headfail": set()}
    )
    for entry in entries:
        repo = entry["repo"]
        row = per_repo[repo]
        if entry.get("green_on_head") is True:
            row["prs"].add(entry["pr"])
            for result in entry.get("results", []):
                cls = result["class"]
                row["tests"][cls] += 1
                if cls == "assertion":
                    row["has_assertion"].add(entry["pr"])
        else:
            row["headfail"].add(entry["pr"])
    return per_repo


def fmt_row(repo, row):
    mark = MARK.get(repo, "")
    c = row["tests"]
    return (
        f"| `{repo}`{mark} | {len(row['prs'])} | {sum(c.values())} | "
        f"{c['assertion']} | {c['runtime']} | {c['build']} | {c['unknown']} | "
        f"{c['green']} | {len(row['has_assertion'])} | {len(row['headfail'])} |"
    )


def main():
    per_repo = summarize(load())
    totals = Counter()
    prs = 0
    has_assertion = 0
    headfail = 0
    lines = []
    for repo in sorted(per_repo, key=str.lower):
        row = per_repo[repo]
        c = row["tests"]
        totals.update(c)
        prs += len(row["prs"])
        has_assertion += len(row["has_assertion"])
        headfail += len(row["headfail"])
        lines.append(fmt_row(repo, row))

    total_line = (
        f"| **{len(per_repo)} repositories** | **{prs}** | **{sum(totals.values())}** | "
        f"**{totals['assertion']}** | **{totals['runtime']}** | **{totals['build']}** | "
        f"**{totals['unknown']}** | **{totals['green']}** | **{has_assertion}** | **{headfail}** |"
    )
    lines.append(total_line)

    print("| Repository | Valid PRs | Tests | `assertion` | `runtime` | `build` | `unknown` | `green` | PRs with `assertion` | Head-fail excluded |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    print("\n".join(lines))

    print()
    print(
        "new waves: "
        f"{len(per_repo)} repos, {prs} PRs, {sum(totals.values())} tests "
        f"({totals['assertion']} assertion, {totals['runtime']} runtime, "
        f"{totals['build']} build, {totals['unknown']} unknown, {totals['green']} green; "
        f"{has_assertion} PRs with assertion; {headfail} head-fail excluded)"
    )
    print(
        "old sample: "
        f"{OLD_SAMPLE['repos']} repos, {OLD_SAMPLE['prs']} PRs, {OLD_SAMPLE['tests']} tests "
        f"({OLD_SAMPLE['assertion']} assertion, {OLD_SAMPLE['runtime']} runtime, "
        f"{OLD_SAMPLE['build']} build, {OLD_SAMPLE['unknown']} unknown, {OLD_SAMPLE['green']} green; "
        f"{OLD_SAMPLE['prs_with_assertion']} PRs with assertion)"
    )
    combined = Counter()
    for key in ("assertion", "runtime", "build", "unknown", "green"):
        combined[key] = totals[key] + OLD_SAMPLE[key]
    print(
        f"combined: {OLD_SAMPLE['repos'] + len(per_repo)} repos, "
        f"{OLD_SAMPLE['prs'] + prs} PRs, {OLD_SAMPLE['tests'] + sum(totals.values())} tests "
        f"({combined['assertion']} assertion, {combined['runtime']} runtime, "
        f"{combined['build']} build, {combined['unknown']} unknown, {combined['green']} green; "
        f"{OLD_SAMPLE['prs_with_assertion'] + has_assertion} PRs with assertion)"
    )

    if DOC.exists():
        doc = DOC.read_text(encoding="utf-8")
        missing = [line for line in lines if line not in doc]
        if missing:
            print(f"\nMISMATCH: {len(missing)} generated rows are missing from {DOC}", file=sys.stderr)
            for line in missing:
                print("  " + line, file=sys.stderr)
            return 1
        print(f"\nok: all {len(lines)} generated rows match {DOC}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
