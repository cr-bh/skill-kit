#!/usr/bin/env python3
"""Input parser for Glide: extracts markdown content and image metadata."""

import argparse
import json
import os
import re
import sys
import tempfile
import unicodedata
import zipfile
from pathlib import Path

from PIL import Image

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".avif"}


def slugify(name: str) -> str:
    """Convert filename to ASCII-safe slug, preserving extension."""
    stem = Path(name).stem
    ext = Path(name).suffix.lower()
    # Normalize unicode, strip accents
    slug = unicodedata.normalize("NFKD", stem)
    slug = slug.encode("ascii", "ignore").decode("ascii")
    # Replace non-alphanumeric with hyphens
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", slug).strip("-").lower()
    if not slug:
        slug = "image"
    return slug + ext


def analyze_image(path: str) -> dict:
    """Read image dimensions and classify orientation."""
    img = Image.open(path)
    w, h = img.size
    ratio = round(w / h, 2) if h else 0
    if ratio > 1.05:
        orientation = "landscape"
    elif ratio < 0.95:
        orientation = "portrait"
    else:
        orientation = "square"
    return {"width": w, "height": h, "aspect_ratio": ratio, "orientation": orientation}


def find_images_in_tree(root: Path) -> list[Path]:
    """Recursively find all image files under a directory."""
    images = []
    for f in sorted(root.rglob("*")):
        if f.suffix.lower() in IMAGE_EXTS and f.is_file():
            images.append(f)
    return images


def find_images_near(md_path: Path) -> list[Path]:
    """Find image files in the same directory or common subdirs."""
    base = md_path.parent
    images = []
    for d in [base, base / "images", base / "assets", base / "img"]:
        if d.is_dir():
            for f in sorted(d.iterdir()):
                if f.suffix.lower() in IMAGE_EXTS and f.is_file():
                    images.append(f)
    return images


def process_zip(zip_path: Path, tmp_dir: Path) -> tuple[str, list[dict]]:
    """Extract zip, find markdown and images."""
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(tmp_dir)

    # Find markdown file
    md_files = list(tmp_dir.rglob("*.md"))
    if not md_files:
        print("Error: No .md file found in zip", file=sys.stderr)
        sys.exit(1)
    md_file = md_files[0]
    md_content = md_file.read_text(encoding="utf-8")

    # Find all images in extracted tree
    images = []
    slug_map = {}
    for f in sorted(tmp_dir.rglob("*")):
        if f.suffix.lower() in IMAGE_EXTS and f.is_file():
            slug = slugify(f.name)
            # Handle duplicates
            if slug in slug_map:
                stem = Path(slug).stem
                ext = Path(slug).suffix
                slug = f"{stem}-{len(slug_map)}{ext}"
            slug_map[slug] = True
            info = analyze_image(str(f))
            images.append({
                "filename": slug,
                "original_name": f.name,
                "source_path": str(f.resolve()),
                **info,
            })

    return md_content, images


def process_md(md_path: Path) -> tuple[str, list[dict]]:
    """Read markdown file and find nearby images."""
    md_content = md_path.read_text(encoding="utf-8")
    image_files = find_images_near(md_path)

    images = []
    slug_map = {}
    for f in image_files:
        slug = slugify(f.name)
        if slug in slug_map:
            stem = Path(slug).stem
            ext = Path(slug).suffix
            slug = f"{stem}-{len(slug_map)}{ext}"
        slug_map[slug] = True
        info = analyze_image(str(f))
        images.append({
            "filename": slug,
            "original_name": f.name,
            "source_path": str(f.resolve()),
            **info,
        })

    return md_content, images


def process_dir(dir_path: Path) -> tuple[str, list[dict]]:
    """Process a folder: find .md file as script, collect all images as attachments."""
    md_files = list(dir_path.rglob("*.md"))
    if not md_files:
        print(f"Error: No .md file found in {dir_path}", file=sys.stderr)
        sys.exit(1)
    md_file = md_files[0]
    md_content = md_file.read_text(encoding="utf-8")

    image_files = find_images_in_tree(dir_path)

    images = []
    slug_map = {}
    for f in image_files:
        slug = slugify(f.name)
        if slug in slug_map:
            stem = Path(slug).stem
            ext = Path(slug).suffix
            slug = f"{stem}-{len(slug_map)}{ext}"
        slug_map[slug] = True
        info = analyze_image(str(f))
        images.append({
            "filename": slug,
            "original_name": f.name,
            "source_path": str(f.resolve()),
            **info,
        })

    return md_content, images


def main():
    parser = argparse.ArgumentParser(description="Glide input parser")
    parser.add_argument("--input", required=True, help="Path to folder, .md, or .zip file")
    args = parser.parse_args()

    input_path = Path(args.input).resolve()
    if not input_path.exists():
        print(f"Error: {input_path} not found", file=sys.stderr)
        sys.exit(1)

    if input_path.is_dir():
        md_content, images = process_dir(input_path)
    elif input_path.suffix.lower() == ".zip":
        tmp_dir = Path(tempfile.mkdtemp(prefix="glide_"))
        md_content, images = process_zip(input_path, tmp_dir)
    elif input_path.suffix.lower() in (".md", ".markdown"):
        md_content, images = process_md(input_path)
    else:
        print(f"Error: Unsupported file type: {input_path.suffix}", file=sys.stderr)
        sys.exit(1)

    report = {"markdown_content": md_content, "images": images}
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
