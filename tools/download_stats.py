#!/usr/bin/env python3
"""Daily download statistics for Cynthology (run by .github/workflows/download-stats.yml).

GitHub only keeps running totals per release file. This records them once a day in stats/downloads.csv so the
trend is visible, and rewrites stats/README.md with the latest numbers and the change per day.

Counts include new installs AND updates (the NAS updater downloads the same installer), and the release tests
(they install the previous release). Checksum and signature files are left out of the totals.
"""
import csv
import datetime
import json
import os
import urllib.request

REPO = "RusTus/cynthology"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(ROOT, "stats", "downloads.csv")
README = os.path.join(ROOT, "stats", "README.md")
FIELDS = ["date", "installer", "iso", "total", "latest", "latest_installer", "releases", "stars", "forks"]


def api(path: str):
    req = urllib.request.Request(f"https://api.github.com/{path}", headers={"Accept": "application/vnd.github+json", "User-Agent": "cynthology-stats"})
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", f"Bearer {os.environ['GITHUB_TOKEN']}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def collect() -> dict:
    releases, page = [], 1
    while True:
        batch = api(f"repos/{REPO}/releases?per_page=100&page={page}")
        releases += batch
        if len(batch) < 100:
            break
        page += 1
    def count(rel, test):
        return sum(a["download_count"] for a in rel["assets"] if test(a["name"]))
    is_installer = lambda n: n.endswith("install.tar.gz")
    is_iso = lambda n: n.endswith(".iso")
    published = [r for r in releases if not r.get("draft")]
    latest = next((r for r in published if not r.get("prerelease")), published[0] if published else None)
    repo = api(f"repos/{REPO}")
    inst = sum(count(r, is_installer) for r in published)
    iso = sum(count(r, is_iso) for r in published)
    return {"date": datetime.date.today().isoformat(), "installer": inst, "iso": iso, "total": inst + iso,
            "latest": latest["tag_name"] if latest else "", "latest_installer": count(latest, is_installer) if latest else 0,
            "releases": len(published), "stars": repo.get("stargazers_count", 0), "forks": repo.get("forks_count", 0)}


def main() -> None:
    row = collect()
    rows = []
    if os.path.exists(CSV):
        with open(CSV, newline="") as f:
            rows = [r for r in csv.DictReader(f) if r["date"] != row["date"]]     # (one line per day; a re-run replaces it)
    rows.append({k: str(v) for k, v in row.items()})
    rows.sort(key=lambda r: r["date"])
    os.makedirs(os.path.dirname(CSV), exist_ok=True)
    with open(CSV, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    lines = ["# Cynthology downloads", "",
             f"Updated daily from GitHub's release download counts (all data: [downloads.csv](downloads.csv)). Last update: {row['date']}.", "",
             f"- **Latest release:** {row['latest']} - installer downloaded {row['latest_installer']} times",
             f"- **All releases:** installer {row['installer']} · ISO {row['iso']} · {row['releases']} releases",
             f"- **GitHub:** {row['stars']} stars · {row['forks']} forks", "",
             "Counts include new installs, updates (the NAS updater downloads the installer) and the release tests, which",
             "install the previous release. Watch the change per day rather than the totals.", "",
             "| Date | Installer (total) | ISO (total) | New installer downloads | New ISO downloads | Stars |",
             "|---|---:|---:|---:|---:|---:|"]
    recent = rows[-60:]
    for i, r in enumerate(reversed(recent)):
        prev = recent[-i - 2] if len(recent) - i - 2 >= 0 else None
        d_inst = int(r["installer"]) - int(prev["installer"]) if prev else ""
        d_iso = int(r["iso"]) - int(prev["iso"]) if prev else ""
        lines.append(f"| {r['date']} | {r['installer']} | {r['iso']} | {d_inst} | {d_iso} | {r['stars']} |")
    with open(README, "w") as f:
        f.write("\n".join(lines) + "\n")
    print(json.dumps(row))


if __name__ == "__main__":
    main()
