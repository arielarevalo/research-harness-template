#!/usr/bin/env python3
"""Crawl4ai-based scraper for extracting web content as markdown.

Supports single-page scraping with automatic nav/footer stripping.
Handles JS-rendered SPAs, image downloading, and content validation.

Usage:
    # Single page (nav/footer auto-stripped)
    .venv/bin/python scrape.py --url URL --output path.md --images-dir images/

    # Single page with JS scroll (for SPAs like anthropic.com)
    .venv/bin/python scrape.py --url URL --output path.md --images-dir images/ --js-scroll --delay 8

    # Disable nav/footer stripping
    .venv/bin/python scrape.py --url URL --output path.md --exclude-tags ""
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import re
import sys
from pathlib import Path
from urllib.parse import urljoin, urlparse

# Patterns for post-processing noise removal
_SKIP_LINK_RE = re.compile(r"^\[Skip to [^\]]*\]\([^)]*\)\s*$", re.MULTILINE)
_EMPTY_LINK_RE = re.compile(r"^\[]\([^)]+\)\s*$", re.MULTILINE)
_FOOTER_MARKERS = [
    re.compile(r"^©\s*\d{4}", re.MULTILINE),
    re.compile(r"^\[Privacy Policy\]", re.MULTILINE),
    re.compile(r"^\[Terms of Service\]", re.MULTILINE),
    re.compile(r"^\[Terms & Conditions\]", re.MULTILINE),
]


def strip_noise(markdown: str) -> str:
    """Remove common nav/footer noise from scraped markdown.

    Applied as post-processing after crawl4ai's excluded_tags (which operates
    at the HTML level). Catches residual noise that survives HTML-level stripping.
    """
    # Remove [Skip to ...] navigation links
    markdown = _SKIP_LINK_RE.sub("", markdown)

    # Remove empty-text links like [](url) — typically social icons
    markdown = _EMPTY_LINK_RE.sub("", markdown)

    # Trim everything after the earliest footer marker
    earliest_pos = len(markdown)
    for pattern in _FOOTER_MARKERS:
        match = pattern.search(markdown)
        if match and match.start() < earliest_pos:
            earliest_pos = match.start()

    if earliest_pos < len(markdown):
        markdown = markdown[:earliest_pos]

    # Collapse runs of 3+ blank lines into 2
    markdown = re.sub(r"\n{4,}", "\n\n\n", markdown)

    return markdown.strip() + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Scrape web content to markdown")
    parser.add_argument("--url", required=True, help="URL to scrape")
    parser.add_argument("--output", required=True, help="Output file (.md) or directory (site mode)")
    parser.add_argument("--mode", choices=["single", "site"], default="single", help="Scraping mode")
    parser.add_argument("--images-dir", default=None, help="Directory to download images to")
    parser.add_argument("--js-scroll", action="store_true", help="Inject JS to scroll page (for SPAs)")
    parser.add_argument("--delay", type=float, default=2.0, help="Page load delay in seconds")
    parser.add_argument("--max-pages", type=int, default=100, help="Max pages for site mode")
    parser.add_argument("--max-depth", type=int, default=5, help="Max link depth for site mode")
    parser.add_argument("--exclude-pattern", default=None, help="Regex pattern to exclude URLs in site mode")
    parser.add_argument(
        "--exclude-tags",
        default="nav,footer,header,aside",
        help="Comma-separated HTML tags to strip before conversion (default: nav,footer,header,aside). "
        "Set to empty string to disable.",
    )
    return parser.parse_args()


JS_SCROLL_SCRIPT = """
await new Promise(r => setTimeout(r, 1000));
window.scrollTo(0, document.body.scrollHeight);
await new Promise(r => setTimeout(r, 3000));
window.scrollTo(0, 0);
await new Promise(r => setTimeout(r, 1000));
"""


def download_images(markdown: str, *, base_url: str, images_dir: Path, output_path: Path) -> str:
    """Download images from markdown and rewrite paths to local relative paths."""
    import urllib.request

    images_dir.mkdir(parents=True, exist_ok=True)
    img_pattern = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")
    rel_images = Path(images_dir).relative_to(output_path.parent)

    def replace_image(match: re.Match[str]) -> str:
        alt_text = match.group(1)
        img_url = match.group(2)

        if img_url.startswith("data:"):
            return match.group(0)

        absolute_url = urljoin(base_url, img_url)
        parsed = urlparse(absolute_url)
        ext = Path(parsed.path).suffix or ".png"
        if ext not in {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".ico"}:
            ext = ".png"

        filename = hashlib.md5(absolute_url.encode()).hexdigest()[:12] + ext
        local_path = images_dir / filename

        if not local_path.exists():
            try:
                urllib.request.urlretrieve(absolute_url, local_path)
            except Exception as e:
                print(f"  Warning: Failed to download image {absolute_url}: {e}", file=sys.stderr)
                return match.group(0)

        return f"![{alt_text}]({rel_images / filename})"

    return img_pattern.sub(replace_image, markdown)


def slugify(url: str) -> str:
    """Convert a URL to a filesystem-safe slug."""
    parsed = urlparse(url)
    path = parsed.path.strip("/").replace("/", "-") or "index"
    return re.sub(r"[^\w\-]", "_", path)[:80]


async def scrape_single(args: argparse.Namespace) -> None:
    """Scrape a single page to markdown with automatic noise stripping."""
    from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig

    excluded_tags = (
        [t.strip() for t in args.exclude_tags.split(",") if t.strip()]
        if args.exclude_tags
        else []
    )

    browser_config = BrowserConfig(headless=True)

    config_kwargs: dict = {
        "word_count_threshold": 10,
        "page_timeout": 60000,
        "delay_before_return_html": args.delay,
    }
    if excluded_tags:
        config_kwargs["excluded_tags"] = excluded_tags

    try:
        crawl_config = CrawlerRunConfig(**config_kwargs)
    except TypeError:
        # crawl4ai version doesn't support excluded_tags — fall back to
        # post-processing only (strip_noise handles it)
        print(
            "Note: crawl4ai excluded_tags not supported; using post-processing fallback.",
            file=sys.stderr,
        )
        config_kwargs.pop("excluded_tags", None)
        crawl_config = CrawlerRunConfig(**config_kwargs)

    if args.js_scroll:
        crawl_config.js_code = [JS_SCROLL_SCRIPT]
        crawl_config.wait_for = "js:() => document.body.scrollHeight > 500"

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    async with AsyncWebCrawler(config=browser_config) as crawler:
        result = await crawler.arun(url=args.url, config=crawl_config)

        if not result.success:
            print(f"Error: Crawl failed — {result.error_message}", file=sys.stderr)
            sys.exit(1)

        markdown = result.markdown or ""

        # Post-processing: strip residual nav/footer noise
        markdown = strip_noise(markdown)

        if args.images_dir:
            markdown = download_images(
                markdown,
                base_url=args.url,
                images_dir=Path(args.images_dir),
                output_path=output_path,
            )

        output_path.write_text(markdown, encoding="utf-8")
        char_count = len(markdown)
        print(f"Saved {output_path} ({char_count} chars)")



async def scrape_site(args: argparse.Namespace) -> None:
    """Scrape multiple pages via BFS crawl."""
    from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig
    from crawl4ai.deep_crawling import BFSDeepCrawlStrategy

    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    browser_config = BrowserConfig(headless=True)

    crawl_strategy = BFSDeepCrawlStrategy(
        max_depth=args.max_depth,
        max_pages=args.max_pages,
        include_external=False,
    )

    if args.exclude_pattern:
        exclude_re = re.compile(args.exclude_pattern)
        original_should_follow = crawl_strategy.should_follow_link

        def filtered_should_follow(url: str) -> bool:
            if exclude_re.search(url):
                return False
            return original_should_follow(url)

        crawl_strategy.should_follow_link = filtered_should_follow

    crawl_config = CrawlerRunConfig(
        word_count_threshold=10,
        page_timeout=60000,
        delay_before_return_html=args.delay,
        deep_crawl_strategy=crawl_strategy,
    )

    page_count = 0
    async with AsyncWebCrawler(config=browser_config) as crawler:
        results = await crawler.arun(url=args.url, config=crawl_config)

        if not isinstance(results, list):
            results = [results]

        for result in results:
            if not result.success:
                print(f"  Skipped (error): {result.url} — {result.error_message}", file=sys.stderr)
                continue

            markdown = result.markdown or ""
            if len(markdown) < 10:
                continue

            slug = slugify(result.url)
            file_path = output_dir / f"{slug}.md"
            file_path.write_text(markdown, encoding="utf-8")
            page_count += 1

    print(f"Saved {page_count} pages to {output_dir}/")
    if page_count == 0:
        print("Warning: No pages were saved. Check the URL and crawl settings.", file=sys.stderr)


async def main() -> None:
    args = parse_args()

    if args.mode == "site":
        await scrape_site(args)
    else:
        await scrape_single(args)


if __name__ == "__main__":
    asyncio.run(main())
