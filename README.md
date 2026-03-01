# Research Harness Template

A template for structured, multi-agent research projects using Claude Code. Provides a master prompt orchestrating multi-agent debate loops, phased validation plans, living documents, source corpus management, and a full scientific skills suite.

## Prerequisites

- [Claude Code CLI](https://docs.anthropic.com/en/docs/claude-code) installed
- A Claude Code config directory (e.g., `~/.claude` or a workspace-specific config)

## Quick Start

1. **Create your repo** from this template:
   ```bash
   gh repo create my-project --template arielarevalo/research-harness-template --private --clone
   cd my-project
   ```

2. **Launch Claude Code** in the project directory:
   ```bash
   claude
   ```

3. **Run the interactive setup prompt** (copy-paste the block below into Claude Code):

### Interactive Setup Prompt

```
I just created this project from the research-harness-template. Please help me set it up interactively.

Read AGENTS.md and master_prompt_claude_code.md first. Then ask me the following questions one at a time, and fill in the template based on my answers:

1. What is the project name? (used in headers and references)
2. What is the project's goal? (1-2 sentences — what are we trying to plan/architect/validate?)
3. What are the core constraints? (up to 3 named constraints that define what's in/out of scope)
4. Any key terminology I should know? (project-specific terms and their definitions)
5. What should the team members focus on? (or accept defaults: researcher, architect, skeptic)
6. What are the initial phases of the validation plan? (or accept a default 3-phase structure)

After I answer, fill in the {{PLACEHOLDERS}} in master_prompt_claude_code.md, scaffold the living documents, and create the initial phase files.
```

4. **Run the task loop** to iterate through your validation plan:
   ```bash
   chmod +x script.sh
   ./script.sh
   ```

## How It Works

### The Task Loop

`script.sh` scans your validation plan for the next pending task, feeds it to Claude Code alongside the master prompt, and waits for your steering. When you `/exit`, it moves to the next task. This keeps each session focused on one task with a clean context window.

### Living Documents

Two living documents evolve as the project progresses:

- **Architecture Blueprint** (`project_review/`) — the conceptual model, key decisions, and validated findings
- **Validation Plan** (`validation_plan/`) — phased task queue with status tracking

### Multi-Agent Team

Each session spawns a team of three persistent agents:

| Role | Focus |
|------|-------|
| **Researcher** | Literature review, source gathering, state-of-the-art precedents |
| **Architect** | Deliverable drafting — schemas, prompts, designs, specifications |
| **Skeptic** | Destruction testing — finds edge cases, scope creep, logical flaws |

### The 5-Step Execution Loop

- **Step 0**: Process `source-inbox/` (mandatory — new sources dropped between sessions)
- **Step 1**: Delegate the current task to the team
- **Step 2**: Execute and cross-examine (skeptic challenges the architect's proposals)
- **Step 3**: Update the architecture blueprint with validated findings
- **Step 4**: Discover new tasks from the critique — expand the validation plan
- **Step 5**: Mark complete and ask the user for steering

## Working with Sources

### The `source-inbox/` Workflow

Drop files (URLs, stubs, PDFs) into `source-inbox/` between sessions. Step 0 of every session processes them automatically using a two-test relevance evaluation:

1. **Dimensional Relevance** — Does the source relate to your project's core concepts or pending tasks?
2. **Expressiveness Test** — Does the source implement patterns relevant to your project, even if it uses different vocabulary?

A source passes if **either** test succeeds. Vocabulary-based rejection is prohibited.

### Source Handling Mandate

All sources stored in `sources/` must follow these rules:

- **Dual format**: PDF sources stored as both PDF and Markdown
- **Clean content**: Stripped of navigation chrome, cookie banners, site furniture
- **Kebab-case naming**: e.g., `anthropic-effective-agents.pdf` / `.md`
- **Index maintenance**: Every source categorized in `sources/index.md`

The `resource-extraction` skill automates most of this workflow.

## MEMORY.md Best Practice

Claude Code's auto-memory should be kept hierarchical:

- `MEMORY.md` serves as a concise index (under 200 lines)
- Detailed notes go in separate topic files (e.g., `completed-tasks.md`, `key-findings.md`)
- AGENTS.md instructs Claude Code to follow this pattern

## Available Skills

| Skill | Description |
|-------|-------------|
| `document-skills` | Generate DOCX, PPTX, XLSX, and PDF documents |
| `hypothesis-generation` | Formulate testable hypotheses from observations |
| `literature-review` | Systematic literature search across academic databases |
| `markitdown` | Convert files (PDF, DOCX, HTML, etc.) to Markdown |
| `peer-review` | Structured manuscript/grant review with checklists |
| `resource-extraction` | Download and save sources per the Source Handling Mandate |
| `scholar-evaluation` | Quantitative scoring of research quality |
| `scientific-critical-thinking` | Evaluate claims and evidence quality |
| `scientific-schematics` | Create scientific diagrams (flowcharts, architectures) |
| `scientific-slides` | Build slide decks for research presentations |
| `scientific-visualization` | Publication-quality figures with journal formatting |
| `scientific-writing` | Write structured prose in IMRAD format with citations |

## Customization Points

| What | Where | Notes |
|------|-------|-------|
| Project identity | `master_prompt_claude_code.md` `PROJECT CONFIGURATION` block | Name, goal, constraints, terminology |
| Team personas | `master_prompt_claude_code.md` `THE TEAM MEMBERS` section | Modify focus areas or add/remove roles |
| Phase structure | `validation_plan/phase-*.md` | Add phases, rename themes |
| Skills | `.claude/skills/` and `.claude/settings.json` | Add or remove skill directories and permissions |
| Blueprint structure | `project_review/index.md` | Add sections as the project evolves |
| Source evaluation | `master_prompt_claude_code.md` Step 0 | Adjust the two-test criteria to your domain |
