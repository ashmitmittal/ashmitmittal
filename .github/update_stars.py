"""Refresh the public, non-fork totals and featured project counts together."""
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def fetch():
    stars = {}
    page = 1
    while True:
        endpoint = f"users/ashmitmittal/repos?type=owner&per_page=100&page={page}"
        repos = json.loads(subprocess.check_output(["gh", "api", endpoint]))
        for repo in repos:
            if not repo["fork"] and not repo["private"]:
                stars[repo["name"]] = repo["stargazers_count"]
        if len(repos) < 100:
            return stars
        page += 1


def update(stars, root=ROOT):
    total = sum(stars.values())
    readme = root / "README.md"
    banner = root / "assets/profile.svg"
    text = readme.read_text(encoding="utf-8")
    svg = banner.read_text(encoding="utf-8")
    text, count = re.subn(r'\d+(?= stars across my original repos)', str(total), text)
    if count != 1:
        raise ValueError("Missing or duplicated total in README")
    text, count = re.subn(
        r'(<a href="https://github.com/ashmitmittal/([\w.-]+)">[^\n]*?⭐&nbsp;)\d+',
        lambda match: match[1] + str(stars[match[2]]), text)
    if count != 4:
        raise ValueError("Expected four featured projects")
    size = min(23, 62 // len(str(total)))
    svg, count = re.subn(
        r'(<text id="stars" [^>]+font-size=")\d+("[^>]*>)\d+(?=</text>)',
        lambda match: f"{match[1]}{size}{match[2]}{total}", svg)
    if count != 1:
        raise ValueError("Missing or duplicated SVG total")
    readme.write_text(text, encoding="utf-8")
    banner.write_text(svg, encoding="utf-8")
    print(f"{total} stars across {len(stars)} original public repositories")


if __name__ == "__main__":
    update(fetch())
