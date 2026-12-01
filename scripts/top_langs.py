"""Generate a 'Most Used Languages' SVG card from the GitHub API.

Usage: GITHUB_TOKEN=... python scripts/top_langs.py <username> <output.svg>
"""
import json
import os
import sys
import urllib.request
from html import escape

USER = sys.argv[1] if len(sys.argv) > 1 else "ShreyasDr71"
OUT = sys.argv[2] if len(sys.argv) > 2 else "assets/top-langs.svg"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
COUNT = 10
EXCLUDE = set()  # add language names here to hide them, e.g. {"Jupyter Notebook"}
COLORS_URL = "https://raw.githubusercontent.com/ozh/github-colors/master/colors.json"


def get(url, auth=True):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json",
                                               "User-Agent": "top-langs-card"})
    if auth and TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def main():
    repos, page = [], 1
    while True:
        batch = get(f"https://api.github.com/users/{USER}/repos?type=owner&per_page=100&page={page}")
        repos += batch
        if len(batch) < 100:
            break
        page += 1

    totals = {}
    for repo in repos:
        if repo.get("fork") or repo.get("archived"):
            continue
        for lang, size in get(repo["languages_url"]).items():
            if lang not in EXCLUDE:
                totals[lang] = totals.get(lang, 0) + size

    try:
        colors = get(COLORS_URL, auth=False)
    except Exception:
        colors = {}

    top = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)[:COUNT]
    total = sum(v for _, v in top) or 1
    langs = [(name, size / total * 100, (colors.get(name) or {}).get("color") or "#858585")
             for name, size in top]

    width, pad = 400, 25
    bar_w = width - 2 * pad
    rows = (len(langs) + 1) // 2
    height = 90 + rows * 25

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="Most Used Languages">',
        "<style>.t{font:600 18px 'Segoe UI',Ubuntu,Sans-Serif;fill:#70a5fd}"
        ".l{font:400 11px 'Segoe UI',Ubuntu,Sans-Serif;fill:#38bdae}</style>",
        f'<rect x="0.5" y="0.5" rx="4.5" width="{width-1}" height="{height-1}" fill="#1a1b27" stroke="#1a1b27"/>',
        f'<text x="{pad}" y="35" class="t">Most Used Languages</text>',
        f'<clipPath id="c"><rect x="{pad}" y="55" width="{bar_w}" height="8" rx="5"/></clipPath>',
        '<g clip-path="url(#c)">',
    ]
    x = pad
    for _, pct, color in langs:
        w = bar_w * pct / 100
        parts.append(f'<rect x="{x:.2f}" y="55" width="{w + 0.5:.2f}" height="8" fill="{color}"/>')
        x += w
    parts.append("</g>")
    for i, (name, pct, color) in enumerate(langs):
        cx = pad + (i % 2) * (bar_w / 2)
        cy = 90 + (i // 2) * 25
        parts.append(f'<circle cx="{cx + 5}" cy="{cy - 4}" r="5" fill="{color}"/>')
        parts.append(f'<text x="{cx + 16}" y="{cy}" class="l">{escape(name)} {pct:.2f}%</text>')
    if not langs:
        parts.append(f'<text x="{pad}" y="90" class="l">No language data yet</text>')
    parts.append("</svg>")

    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(parts) + "\n")
    print(f"Wrote {OUT}: " + ", ".join(f"{n} {p:.1f}%" for n, p, _ in langs))


if __name__ == "__main__":
    main()
