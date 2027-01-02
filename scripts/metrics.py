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
    colors = ["#3ccbe0", "#a78bfa", "#e4b96b"]
    for i, (label, value) in enumerate(values.items()):
        x = 38 + i * 332
        c = colors[i % len(colors)]
        items += f'<g transform="translate({x} 76)"><path d="M0 12L15 0H284L269 12Z" fill="{c}" fill-opacity=".55"/><path d="M269 12L284 0V98L269 110Z" fill="{c}" fill-opacity=".33"/><rect y="12" width="269" height="98" rx="10" fill="#ffffff" fill-opacity=".70" stroke="#9aadd0"/><text x="20" y="42" fill="#253d75" font-size="15">{html.escape(label)}</text><text x="20" y="91" fill="#122354" font-size="40" font-weight="bold">{int(value):,}</text><path d="M228 35h20" stroke="{c}" stroke-width="4"/></g>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="230" viewBox="0 0 1024 230" role="img" aria-label="Public GitHub account metrics"><defs><linearGradient id="bg" x2="1" y2="1"><stop stop-color="#e4f7fc"/><stop offset=".5" stop-color="#f8f6ff"/><stop offset="1" stop-color="#eddcf9"/></linearGradient></defs><rect x="1" y="1" width="1022" height="228" rx="20" fill="url(#bg)" stroke="#aec4de"/><g font-family="Arial,sans-serif"><text x="38" y="39" fill="#263e70" font-size="23" font-weight="bold">Public GitHub metrics</text>{items}<text x="38" y="209" fill="#455d83" font-size="13">Updated {html.escape(timestamp)} UTC · Public repositories only</text></g></svg>'

def main():
    target = Path("dist/metrics.svg")
    text = render(collect(), dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M"))
    target.parent.mkdir(exist_ok=True)
    target.write_text(text, encoding="utf-8")

if __name__ == "__main__":
    main()
