"""Weekly commit counts from local clones -> chart/weekly.json (counts only, no repo names or messages).

python3 chart/collect.py --author NAME [--author NAME ...] --since 2025-02-03 REPO [REPO ...]
"""
import argparse, collections, datetime as dt, json, pathlib, subprocess

p = argparse.ArgumentParser()
p.add_argument("repos", nargs="+")
p.add_argument("--author", action="append", required=True)
p.add_argument("--since", type=dt.date.fromisoformat, required=True, help="a Monday")
a = p.parse_args()

seen = set()
for repo in a.repos:
    out = subprocess.run(
        ["git", "-C", repo, "log", "--all", "--no-merges", "-i", "--format=%aI%x09%s", *[f"--author={x}" for x in a.author]],
        check=True, capture_output=True, text=True, errors="replace").stdout
    seen.update(out.splitlines())  # rebased and cherry-picked copies share date + subject: count once

days = [d for d in (dt.date.fromisoformat(l[:10]) for l in seen) if d >= a.since]
weeks = collections.Counter(d - dt.timedelta(d.weekday()) for d in days)
data, w = {}, a.since
while w <= max(weeks):
    data[w.isoformat()] = weeks[w]
    w += dt.timedelta(7)
pathlib.Path(__file__).with_name("weekly.json").write_text(json.dumps({"to": max(days).isoformat(), "weeks": data}, indent=1) + "\n")
print(sum(data.values()), "commits in", len(data), "weeks, to", max(days))
