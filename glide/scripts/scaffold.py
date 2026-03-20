#!/usr/bin/env python3
"""Scaffold a Glide presentation project from the template."""

import argparse
import re
import shutil
import sys
import unicodedata
from datetime import datetime
from pathlib import Path


def slugify(name: str) -> str:
    """Convert a string to a filesystem-safe slug."""
    slug = unicodedata.normalize("NFKD", name)
    slug = slug.encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", slug).strip("-").lower()
    return slug or "presentation"


def extract_title(md_content: str) -> str:
    """Extract first H1 heading from markdown content."""
    for line in md_content.splitlines():
        m = re.match(r"^#\s+(.+)", line.strip())
        if m:
            return m.group(1).strip()
    return ""


def main():
    parser = argparse.ArgumentParser(description="Scaffold Glide project")
    parser.add_argument("--template", required=True, help="Path to template directory")
    parser.add_argument("--dest", required=True, help="Destination project directory")
    parser.add_argument("--images", nargs="*", default=[], help="source:slug image pairs")
    parser.add_argument("--title", default="", help="Project title (for naming)")
    args = parser.parse_args()

    template = Path(args.template).resolve()
    dest = Path(args.dest).resolve()

    if not template.is_dir():
        print(f"Error: Template not found: {template}", file=sys.stderr)
        sys.exit(1)

    if dest.exists():
        print(f"Error: Destination already exists: {dest}", file=sys.stderr)
        sys.exit(1)

    # Copy template
    shutil.copytree(template, dest)

    # Copy images
    img_dir = dest / "public" / "images"
    img_dir.mkdir(parents=True, exist_ok=True)

    for pair in args.images:
        if ":" in pair:
            src, slug = pair.rsplit(":", 1)
        else:
            src = pair
            slug = Path(pair).name
        src_path = Path(src)
        if src_path.is_file():
            shutil.copy2(src_path, img_dir / slug)

    print(str(dest))


if __name__ == "__main__":
    main()
