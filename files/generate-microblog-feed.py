#!/usr/bin/env python3
"""Generate a Microblog Feed page from individual post files.

Reads all microblog posts from ../Microblog/, parses their frontmatter,
sorts by date (newest first), and writes a feed page that MarkPub will
publish as part of the static site.

This script uses only Python stdlib — no PyYAML or other dependencies.
It parses the simple YAML frontmatter (author, date, tags) directly.

Usage:
    python generate-microblog-feed.py

The script is run from the .markpub/ directory during the Netlify build,
before markpub build. It writes the feed page into the vault source
directory so MarkPub picks it up.
"""

import os
import re
from datetime import datetime
from pathlib import Path

# Paths relative to this script's location (.markpub/)
SCRIPT_DIR = Path(__file__).parent
VAULT_DIR = SCRIPT_DIR.parent
MICROBLOG_DIR = VAULT_DIR / "Microblog"
OUTPUT_FILE = MICROBLOG_DIR / "Microblog Feed.md"

# Filename pattern for posts: YYYY-MM-DD-HHMMSS-*.md
POST_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}-\d{6}-.+\.md$")


def parse_frontmatter(text):
    """Parse simple YAML frontmatter from markdown text.

    Returns a dict with string values for author, date, and the body text.
    """
    metadata = {}
    body = text

    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) >= 3:
            frontmatter = parts[1].strip()
            body = parts[2].strip()

            for line in frontmatter.split("\n"):
                line = line.strip()
                if ":" in line:
                    key, _, value = line.partition(":")
                    key = key.strip()
                    value = value.strip().strip('"').strip("'")
                    # Strip list brackets for tags
                    if value.startswith("[") and value.endswith("]"):
                        value = value[1:-1].strip()
                    metadata[key] = value

    return metadata, body


def parse_date(date_str):
    """Parse an ISO 8601 date string into a datetime object."""
    # Handle various ISO 8601 formats
    for fmt in ("%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue
    return None


def format_date(dt):
    """Format a datetime for display."""
    return dt.strftime("%b %d, %H:%M UTC")


def format_date_heading(dt):
    """Format a datetime for the date group heading."""
    return dt.strftime("%A, %B %d, %Y")


def main():
    if not MICROBLOG_DIR.exists():
        print("Microblog directory not found, skipping feed generation.")
        return

    # Collect posts
    posts = []
    for filename in os.listdir(MICROBLOG_DIR):
        if not POST_PATTERN.match(filename):
            continue

        filepath = MICROBLOG_DIR / filename
        text = filepath.read_text(encoding="utf-8")
        metadata, body = parse_frontmatter(text)

        author = metadata.get("author", "Unknown")
        date_str = metadata.get("date", "")
        dt = parse_date(date_str)

        if dt is None:
            # Try to parse date from filename as fallback
            date_match = re.match(r"(\d{4}-\d{2}-\d{2})-(\d{6})", filename)
            if date_match:
                try:
                    dt = datetime.strptime(
                        f"{date_match.group(1)}-{date_match.group(2)}",
                        "%Y-%m-%d-%H%M%S",
                    )
                except ValueError:
                    dt = datetime.min

        posts.append(
            {
                "filename": filename,
                "author": author,
                "date": dt,
                "body": body,
            }
        )

    # Sort newest first
    posts.sort(key=lambda p: p["date"], reverse=True)

    # Generate feed page
    lines = [
        "# Microblog Feed",
        "",
        f"*{len(posts)} posts. Newest first.*",
        "",
    ]

    current_date_heading = None

    for post in posts:
        date_heading = format_date_heading(post["date"])
        if date_heading != current_date_heading:
            current_date_heading = date_heading
            lines.append(f"## {date_heading}")
            lines.append("")

        lines.append(f"**{post['author']}** — {format_date(post['date'])}")
        lines.append("")
        lines.append(post["body"])
        lines.append("")
        lines.append("---")
        lines.append("")

    OUTPUT_FILE.write_text("\n".join(lines), encoding="utf-8")
    print(f"Generated microblog feed with {len(posts)} posts at {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
