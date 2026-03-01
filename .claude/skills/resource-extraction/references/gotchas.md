# Source Extraction — Gotchas & Site-Specific Configs

Lessons learned from extracting sources into `sources/`.

## Site-Specific Crawl Configurations

| Site | Flags | Notes |
|---|---|---|
| `anthropic.com` | `--js-scroll --delay 8` | SPA — content is empty/22 chars without JS scroll |
| `developers.googleblog.com` | `--delay 5` | Needs extra time for JS rendering |
| `blog.langchain.com` | (default) | Works without special flags |
| `docs.langchain.com` | (default) | Works without special flags |
| `promptingguide.ai` | (default) | Works without special flags |
| `sakana.ai` | (default) | Works without special flags |
| `harborframework.com` | (default) | Works without special flags |
| `dspy.ai` | (default) | Works without special flags |
| `openai.com` | (default) | Works without special flags |

## Known Pitfalls

### 1. Anthropic.com is an SPA

The engineering blog at `anthropic.com/engineering/*` is a single-page app. Without `--js-scroll --delay 8`, crawl4ai returns empty or minimal content (~22 chars of boilerplate). Always use those flags for any Anthropic URL.

### 2. Google blog needs delay

`developers.googleblog.com` uses JS rendering that needs `--delay 5` to fully load. Default 2s delay results in incomplete content.

### 3. Verify excluded_tags works with your crawl4ai version

The scraper passes `excluded_tags` to `CrawlerRunConfig` for HTML-level nav/footer stripping. If your crawl4ai version doesn't support this parameter, the scraper falls back to post-processing only and prints a note to stderr. In that case, review the output more carefully for residual navigation elements.

### 4. PEP 668 — no global pip install on macOS

macOS enforces PEP 668, which prevents `pip install` into the system Python. Always create a venv:
```bash
uv venv .venv
uv pip install crawl4ai -p .venv/bin/python
```

### 5. alphaxiv abstract pages are mostly chrome

Scraping alphaxiv.org abstract pages yields mostly navigation elements (~686 chars of useful content). The PDF is the real content — download it directly:
```bash
curl -L -o sources/{file-stem}.pdf "https://arxiv.org/pdf/{paper-id}"
```

### 7. Verify GitHub repo URLs before cloning

Some repos have non-obvious org names. Example: Harbor is at `laude-institute/harbor`, not `harbor-ai/harbor`. Always verify:
```bash
gh api repos/{org}/{repo} --jq '.full_name'
```

### 8. Google Drive PDF download

Google Drive share links don't directly serve the file. Convert the share URL to a download URL:
```bash
# Extract FILE_ID from: drive.google.com/file/d/{FILE_ID}/view
curl -L -o sources/{file-stem}.pdf "https://drive.google.com/uc?export=download&id={FILE_ID}"
```

For large files, Google may show a confirmation page. Add `confirm=t` parameter:
```bash
curl -L -o sources/{file-stem}.pdf "https://drive.google.com/uc?export=download&confirm=t&id={FILE_ID}"
```
