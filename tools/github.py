#!/usr/bin/env python3
# writes the github numbers the site shows (stars and public repos, forks excluded, plus stars per repo)
# as a small json file. runs on the server from cron, like lastfm.py. stdlib only, no token needed
# (one unauthenticated request per page of 100 repos; set GITHUB_TOKEN to lift the 60/hour limit).
#   python3 tools/github.py /var/www/g8row.xyz/github.json
# with no path it refreshes tools/github.json, the snapshot baked into the page by build.py.
import json, os, sys, time, urllib.request

USER = os.environ.get("GITHUB_USER", "g8row")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "github.json")

def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "g8row.xyz-stats"})
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.load(r)

repos, page = [], 1
while True:
    batch = get("https://api.github.com/users/%s/repos?type=owner&per_page=100&page=%d" % (USER, page))
    repos += batch
    if len(batch) < 100: break
    page += 1

own = [r for r in repos if not r["fork"]]
data = {
    "stars": sum(r["stargazers_count"] for r in own),
    "repos": len(own),
    "by": {r["name"]: r["stargazers_count"] for r in own if r["stargazers_count"]},
    "t": int(time.time()),
}
os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
with open(OUT + ".tmp", "w", encoding="utf-8") as f:
    json.dump(data, f, separators=(",", ":"))
os.replace(OUT + ".tmp", OUT)
