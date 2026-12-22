#!/usr/bin/env python3
"""Render public account statistics without third-party metric APIs."""
import datetime as dt
import html
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

USER = "vivekteja0308-007"
API = "https://api.github.com"

def get(path):
    headers = {"Accept": "application/vnd.github+json",
               "X-GitHub-Api-Version": "2022-11-28",
               "User-Agent": "vivek-profile-metrics"}
    token = os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = "Bearer " + token
    with urlopen(Request(API + path, headers=headers), timeout=25) as response:
        return json.load(response)

def collect():
    account = get(f"/users/{USER}")
    stars = 0
    page = 1
    while True:
        repos = get(f"/users/{USER}/repos?type=owner&per_page=100&page={page}")
        if not isinstance(repos, list):
            raise ValueError("Unexpected repository response")
        stars += sum(int(r["stargazers_count"]) for r in repos)
        if len(repos) < 100:
            break
        page += 1
        if page > 100:
            raise ValueError("Repository count exceeds pagination limit")
    return {"Public repositories": int(account["public_repos"]),
            "Followers": int(account["followers"]), "Repository stars": stars}

def render(values, timestamp):
    items = ""
    for i, (label, value) in enumerate(values.items()):
        x = 38 + i * 332
        items += f'<g transform="translate({x} 76)"><rect width="284" height="103" rx="12" fill="#0c1828" stroke="#273f56"/><text x="20" y="28" fill="#9ab7cd" font-size="14">{html.escape(label)}</text><text x="20" y="75" fill="#e8f3ff" font-size="38" font-weight="bold">{int(value):,}</text><path d="M246 24h16" stroke="#ff4059" stroke-width="3"/></g>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="230" viewBox="0 0 1024 230" role="img" aria-label="Public GitHub account metrics"><rect x="1" y="1" width="1022" height="228" rx="16" fill="#07101b" stroke="#29445f"/><g font-family="Arial,sans-serif"><text x="38" y="39" fill="#6ecbff" font-size="18" font-weight="bold" letter-spacing="2">PUBLIC GITHUB METRICS</text>{items}<text x="38" y="210" fill="#a1b9cc" font-size="13">Updated {html.escape(timestamp)} UTC · Public repositories only</text></g></svg>'

def main():
    target = Path("dist/metrics.svg")
    text = render(collect(), dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M"))
    target.parent.mkdir(exist_ok=True)
    target.write_text(text, encoding="utf-8")

if __name__ == "__main__":
    main()
