# AGENTS.md — Project Instructions

## Read Order

1. Read `master_prompt_claude_code.md` first — it defines the full execution protocol
2. Read `project_review/index.md` — architecture blueprint
3. Read `validation_plan/index.md` — master task status

## Memory Hierarchy Mandate

Keep `MEMORY.md` as a concise index (**under 200 lines**) linking to topic files. Create separate `.md` files for detailed notes (e.g., `completed-tasks.md`, `key-findings.md`, `architecture-decisions.md`). Never let MEMORY.md grow into a monolith.

## Directory Conventions

| Directory | Contents |
|-----------|----------|
| `project_review/` | Architecture blueprint (living document). `index.md` = core framing; `findings/` = one file per validated finding |
| `validation_plan/` | Action plan (living document). `index.md` = master task status table; `phase-N.md` = task details per phase |
| `deliverables/` | One file per completed task, prefixed with task number (e.g., `1.1_task_name.md`) |
| `reports/` | Teammate working papers (surveys, analyses, critiques) |
| `sources/` | Corpus materials (PDFs + Markdown), per the Source Handling Mandate |
| `source-inbox/` | User-dropped files awaiting processing (checked at start of every session) |
| `notebooks/` | Experimental code and scripts |
| Root | Master prompt and `script.sh` only |

## Commit Conventions

- Clear messages describing the logical change
- One logical change per commit
- Never push without explicit instruction from the user

## Source Handling

All sources must comply with the Source Handling Mandate defined in `master_prompt_claude_code.md`:
- Dual format (PDF + Markdown where applicable)
- Clean content (no navigation chrome)
- Kebab-case filenames
- Indexed in `sources/index.md`
