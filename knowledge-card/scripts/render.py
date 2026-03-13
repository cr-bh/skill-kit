#!/usr/bin/env python3
"""
render.py — Knowledge Card renderer.

Reads a JSON file (or directory of JSON files), validates against the
KnowledgeCardContent schema, renders an HTML template with Jinja2,
and captures a PNG screenshot via Playwright.

Usage:
    python render.py --input content.json --output ./output/
    python render.py --input ./json_dir/ --style glass --output ./output/
"""

import argparse
import asyncio
import json
import logging
import os
import re
import sys
from enum import Enum
from pathlib import Path
from typing import List, Optional

from jinja2 import Environment, FileSystemLoader
from pydantic import BaseModel, Field

# ---------------------------------------------------------------------------
# Schema (self-contained so the script has zero intra-project imports)
# ---------------------------------------------------------------------------

class CardStyle(str, Enum):
    GLASS = "glass"
    BRUTALISM = "brutalism"
    MINIMAL = "minimal"
    CYBERPUNK = "cyberpunk"


class KnowledgeCardContent(BaseModel):
    """单张卡片内容"""
    title: str = Field(..., description="标题 (Max 15 chars)")
    one_liner: str = Field(..., description="核心金句 (Max 30 chars)")
    style: CardStyle = Field(CardStyle.GLASS, description="视觉风格")
    key_points: List[str] = Field(..., description="3-4 个关键知识点，每点 < 20 chars，开头用 Emoji")
    tags: List[str] = Field(..., description="3-5 个标签")
    author: Optional[str] = Field(None, description="作者署名")


class KnowledgeCardSeries(BaseModel):
    """多卡片系列：一篇笔记拆分为多张卡片"""
    series_title: str = Field(..., description="系列总标题")
    style: CardStyle = Field(CardStyle.GLASS, description="整组卡片的视觉风格")
    cards: List[KnowledgeCardContent] = Field(..., description="卡片列表，每张聚焦一个模块")

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("render")

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

SCRIPT_DIR = Path(__file__).resolve().parent
TEMPLATE_DIR = SCRIPT_DIR.parent / "assets" / "templates"

# ---------------------------------------------------------------------------
# Renderer
# ---------------------------------------------------------------------------


def load_content(path: Path, style_override: Optional[str] = None) -> list[KnowledgeCardContent]:
    """Load JSON file. Supports both single card and series format. Returns list of cards."""
    raw = json.loads(path.read_text(encoding="utf-8"))

    if "cards" in raw:
        # Series format
        series = KnowledgeCardSeries(**raw)
        cards = series.cards
        # Inherit series-level style to each card unless card overrides
        for card in cards:
            if style_override:
                card.style = CardStyle(style_override)
            elif card.style == CardStyle.GLASS and series.style != CardStyle.GLASS:
                card.style = series.style
    else:
        # Single card format
        if style_override:
            raw["style"] = style_override
        cards = [KnowledgeCardContent(**raw)]

    return cards


def render_html(content: KnowledgeCardContent, template_name: str = "tech_card.html") -> str:
    """Render Jinja2 template to an HTML string."""
    env = Environment(loader=FileSystemLoader(str(TEMPLATE_DIR)))
    env.filters["regex_replace"] = lambda s, pattern, repl="": re.sub(pattern, repl, s)
    template = env.get_template(template_name)
    return template.render(data=content)


async def capture_screenshot(html: str, output_path: Path) -> Path:
    """Write HTML to a temp file, launch Playwright, screenshot, clean up."""
    from playwright.async_api import async_playwright

    temp_html = output_path.parent / f"_tmp_{output_path.stem}.html"
    temp_html.write_text(html, encoding="utf-8")

    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            await page.set_viewport_size({"width": 1080, "height": 1440})
            await page.goto(f"file://{temp_html}")
            # Wait for layout to settle, then screenshot the actual content height
            await page.wait_for_load_state("networkidle")
            await page.screenshot(path=str(output_path), full_page=True)
            await browser.close()
    finally:
        if temp_html.exists():
            temp_html.unlink()

    return output_path


async def render_card(
    json_path: Path,
    output_dir: Path,
    style_override: Optional[str] = None,
) -> list[Path]:
    """Full pipeline: load JSON -> validate -> render HTML -> screenshot for each card."""
    cards = load_content(json_path, style_override)
    results = []

    for i, content in enumerate(cards):
        html = render_html(content)
        safe_name = content.title.replace(" ", "_").replace("/", "_")
        if len(cards) > 1:
            output_path = output_dir / f"{safe_name}_{i+1}of{len(cards)}.png"
        else:
            output_path = output_dir / f"{safe_name}.png"

        log.info("Rendering '%s' [%d/%d] (style=%s) -> %s",
                 content.title, i+1, len(cards), content.style.value, output_path)
        await capture_screenshot(html, output_path)
        results.append(output_path)

    log.info("Done: %d card(s) rendered", len(results))
    return results


async def main(input_path: Path, output_dir: Path, style: Optional[str] = None) -> list[Path]:
    """Entry point: handle single file or directory of .json files."""
    output_dir.mkdir(parents=True, exist_ok=True)

    if input_path.is_dir():
        json_files = sorted(input_path.glob("*.json"))
        if not json_files:
            log.warning("No .json files found in %s", input_path)
            return []
        log.info("Batch mode: found %d JSON files in %s", len(json_files), input_path)
    else:
        json_files = [input_path]

    results = []
    for jf in json_files:
        try:
            card_results = await render_card(jf, output_dir, style)
            results.extend(card_results)
        except Exception:
            log.exception("Failed to render %s", jf)
    return results


def cli():
    parser = argparse.ArgumentParser(description="Knowledge Card Renderer")
    parser.add_argument("--input", required=True, help="JSON file or directory of JSON files")
    parser.add_argument("--style", choices=["glass", "brutalism", "minimal", "cyberpunk"],
                        default=None, help="Override card style")
    parser.add_argument("--output", default="./output", help="Output directory for PNGs")
    args = parser.parse_args()

    results = asyncio.run(main(Path(args.input), Path(args.output), args.style))
    if results:
        for r in results:
            print(r)
    else:
        sys.exit(1)


if __name__ == "__main__":
    cli()
