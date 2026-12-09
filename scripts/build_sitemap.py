#!/usr/bin/env python3
"""Regenerate sitemap.xml from the HTML pages tracked in this repo.

Standard library only. Run from anywhere: python scripts/build_sitemap.py

- Pages: every git-tracked *.html file, minus the exclusions below.
- URLs: index.html -> https://shuenyang.github.io/, others -> absolute URL.
- <lastmod>: date of the last commit touching the file (git log -1 --format=%cs).
  Needs full history (fetch-depth: 0 in CI), otherwise every date is the tip commit.
"""
import fnmatch
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote
from xml.sax.saxutils import escape

BASE_URL = "https://shuenyang.github.io/"
EXCLUDE_FILES = {"404.html", "privacy.html", "matlab.html"}  # matched against the repo-relative path (matlab.html: redirect stub)
EXCLUDE_GLOBS = ["google*.html"]              # matched against the file name, any folder
EXCLUDE_DIRS = (".github/", "scripts/", "node_modules/")

ROOT = Path(__file__).resolve().parent.parent


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, check=True,
                          capture_output=True, text=True, encoding="utf-8").stdout


def pages():
    # -z: NUL-separated, so paths with spaces or non-ASCII names are not quoted/mangled
    files = [f for f in git("ls-files", "-z", "--", "*.html").split("\0") if f]
    keep = []
    for f in files:
        name = f.rsplit("/", 1)[-1]
        if f in EXCLUDE_FILES or f.startswith(EXCLUDE_DIRS):
            continue
        if any(fnmatch.fnmatch(name, g) for g in EXCLUDE_GLOBS):
            continue
        keep.append(f)
    # Homepage first, then alphabetical, so the output is stable between runs
    return sorted(keep, key=lambda f: (f != "index.html", f))


def url_for(path):
    if path == "index.html":
        return BASE_URL
    return BASE_URL + quote(path)


def lastmod(path):
    date = git("log", "-1", "--format=%cs", "--", path).strip()
    if not date:
        sys.exit(f"error: no commit found for {path}")
    return date


def build():
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for p in pages():
        lines += ["  <url>",
                  f"    <loc>{escape(url_for(p))}</loc>",
                  f"    <lastmod>{lastmod(p)}</lastmod>",
                  "  </url>"]
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    xml = build()
    # Write bytes with LF endings so the output is identical on every OS
    (ROOT / "sitemap.xml").write_bytes(xml.encode("utf-8"))
    print(xml, end="")
