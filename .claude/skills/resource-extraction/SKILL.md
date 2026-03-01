---
name: add-source
description: >
  Download and save a source into the sources/ directory per the Source Handling
  Mandate. Use when a teammate needs to import a referenced paper, article, guide,
  or open-source repo into the workspace. Handles web pages, PDFs, arxiv papers,
  and GitHub repos. Enforces dual-format (PDF + Markdown), clean content, and
  kebab-case naming.
---

# Add Source Skill

Import a URL into the flat `sources/` directory following the Source Handling Mandate from `master_prompt_claude_code.md`.

**Before starting**: Read `references/gotchas.md` in this skill directory for site-specific configurations and known pitfalls.

---

## Rules (from the Source Handling Mandate)

1. **Dual format:** Every PDF source must be stored as both a PDF (for archival) and a Markdown file (for multimodal parsing). Markdown files must preserve inline images where applicable. Web pages should preferably be stored as Markdown.
2. **Clean content:** Web-sourced PDFs and scrapes must be stripped of navigation chrome, headers, footers, cookie banners, and other site furniture. Only the substantive content of the page should be retained.
3. **Consistent naming:** Use descriptive, kebab-case filenames that identify the source at a glance (e.g., `anthropic-effective-harnesses-for-long-running-agents.pdf` / `.md`, `openai-harness-engineering.pdf` / `.md`). Do not use opaque hashes or auto-generated names.
4. **Fetching resilience:** Some sites return 403 to standard user-agents. If a direct fetch fails, retry using `crawl4ai` or an equivalent headless tool before giving up on a source.
5. **Retroactive compliance:** At the start of each session, audit `sources/` and bring any existing files into compliance with these rules (rename, re-scrape, add missing format, etc.) before processing new tasks.

---

## Phase 1 — Classify URL

Determine the extraction strategy based on URL pattern:

| Pattern | Type | Strategy |
|---|---|---|
| `arxiv.org/abs/*`, `alphaxiv.org/abs/*` | Paper | Download PDF + create companion .md (title, abstract, link to local PDF) |
| `github.com/*/*` | Repository | Index .md only (description, key features, link to repo) |
| Direct PDF URLs, `drive.google.com/file/d/*`, local `.pdf` | PDF | Download/copy PDF + create companion .md (title, brief description, link to local PDF) |
| Everything else (blogs, docs, guides) | Web page | Scrape to .md using `scrape.py` (nav/footer auto-stripped) + download images |

**Verify URL is accessible first.** If 404 or unreachable, use WebSearch to find the correct URL. For GitHub repos, verify with:
```bash
gh api repos/{owner}/{repo} --jq '.full_name'
```

---

## Phase 2 — Determine File Stem

All files go directly into `sources/` (flat directory, no subcategories).

### Naming convention

Format: `{source-lowercase}-{descriptive-title-kebab}`

Examples:
- `anthropic-effective-harnesses-for-long-running-agents`
- `openai-harness-engineering`
- `sakana-darwin-godel-machine`
- `dspy-programming-not-prompting`

The same stem is used for both formats when dual-format applies:
- `sources/anthropic-effective-harnesses-for-long-running-agents.pdf`
- `sources/anthropic-effective-harnesses-for-long-running-agents.md`

---

## Phase 3 — Set Up crawl4ai (if needed)

Only needed for web page scraping. Skip for PDFs, repos, and papers (which are downloaded directly).

```bash
# Only if .venv doesn't already exist at project root
uv venv .venv
uv pip install crawl4ai -p .venv/bin/python
.venv/bin/playwright install chromium
```

**Note:** Do NOT use global pip install — macOS enforces PEP 668. Always use a venv.

---

## Phase 4 — Extract Content

### Web Pages (blogs, docs, guides)

```bash
.venv/bin/python .claude/skills/resource-extraction/scripts/scrape.py \
  --url "URL" \
  --output "sources/{file-stem}.md" \
  --images-dir "sources/images"
```

For SPAs (Anthropic, Google blogs), add flags per `references/gotchas.md`:
```bash
.venv/bin/python .claude/skills/resource-extraction/scripts/scrape.py \
  --url "URL" \
  --output "sources/{file-stem}.md" \
  --images-dir "sources/images" \
  --js-scroll --delay 8
```

After scraping, **review the output** for residual nav/footer noise. Remove manually if needed.

### Papers (arxiv, alphaxiv)

1. Download the PDF:
```bash
curl -L -o "sources/{file-stem}.pdf" "https://arxiv.org/pdf/{paper-id}"
```

2. Create a companion .md with: title as `#` heading, abstract (makes the paper searchable), and a link to the local PDF: `[PDF]({file-stem}.pdf)`.

### Repositories

**Do not clone.** Create an index .md at `sources/{file-stem}.md` with:
- Repository name as `#` heading
- 2-3 sentence description of purpose and capabilities
- Key features / notable components
- Link to the GitHub repo: `[Repository](https://github.com/{owner}/{repo})`

### PDFs (Google Drive, direct links, local files)

For Google Drive:
```bash
# Extract FILE_ID from URL: drive.google.com/file/d/{FILE_ID}/...
curl -L -o "sources/{file-stem}.pdf" \
  "https://drive.google.com/uc?export=download&id={FILE_ID}"
```

For direct PDF URLs:
```bash
curl -L -o "sources/{file-stem}.pdf" "URL"
```

For local files:
```bash
cp "{local-path}" "sources/{file-stem}.pdf"
```

Verify with `file sources/{file-stem}.pdf` — should report "PDF document".

Create a companion .md with: title as `#` heading, 1-2 sentence description, link to local PDF: `[PDF]({file-stem}.pdf)`.

---

## Phase 5 — Cleanup & Verify

### Remove temporary environment

```bash
# Only if .venv was created during this extraction
rm -rf .venv
```

### Verification checklist

- [ ] Scraped .md files have no nav/footer noise (check first and last 10 lines)
- [ ] PDFs validate: `file sources/*.pdf` reports "PDF document"
- [ ] Images downloaded to `sources/images/` and paths in .md are relative
- [ ] All filenames are descriptive kebab-case
- [ ] Dual format is satisfied: every PDF has a companion .md (and vice versa where applicable)

Report results: what was extracted, file sizes, any warnings.
