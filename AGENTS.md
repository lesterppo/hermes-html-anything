# AGENTS.md — Hermes HTML Anything

## What This Is

A Hermes Agent skill that generates ship-ready single-file HTML documents using 78 design templates from [nexu-io/html-anything](https://github.com/nexu-io/html-anything) (Apache-2.0). Hermes IS the coding agent — no external CLI, no API keys.

## How Other Hermes Agents Discover It

1. **Skill auto-discovery:** drop this repo into `~/.hermes/skills/creative/html-anything/`. Hermes scans `~/.hermes/skills/` at startup. The `SKILL.md` frontmatter declares `category: creative`, `tags: [html, design, export, templates]`. Any Hermes session will see it in `skills_list`.

2. **Template discovery:** load `templates/index.json` (~9KB, grouped by category) to find the right template by keyword match. Then load the specific `templates/<id>/SKILL.md` for the full design spec.

3. **Export tool:** `scripts/html_export.py` provides three subcommands:
   - `check in.html --json` → `{"ok":true,"n":0}`
   - `png in.html -o out.png --json` → `{"ok":true,"f":"...","kb":N,"w":W,"h":H}`
   - `inline in.html -o out.html --json` → `{"ok":true,"f":"...","kb":N}`
   
   All use `--json` for token-efficient pointer output. Always invoke with `--json` in agent contexts.

4. **Visual QA pattern:** after generating HTML, capture screenshots with Playwright, submit to Gemini Pro Web via `gemini-cli -m pro -c /tmp/qa.json` in a multi-turn session. Fix ALL issues, re-capture, re-submit. Repeat until Pro says PASS. This is MANDATORY — first render ALWAYS has bugs.

## Key Workflow (Agent-Optimized)

```
1. read_file('templates/index.json')  →  find matching template by category
2. skill_view('html-anything', 'templates/<id>/SKILL.md')  →  load design spec
3. Write single-file .html matching the spec
4. terminal('python3 scripts/html_export.py check in.html --json')  →  validate
5. Capture screenshots via Playwright  →  Gemini Pro QA (same session, multi-turn)
6. terminal('python3 scripts/html_export.py png in.html -o out.png --json')  →  export
```

## File Structure

```
hermes-html-anything/
├── SKILL.md                # Main skill — agent loads this first
├── AGENTS.md               # This file — integration guide for other agents
├── README.md               # Human-readable project overview
├── install.sh              # One-command install
├── scripts/
│   └── html_export.py      # Export tool (check, png, inline) with --json flag
├── templates/
│   ├── index.json          # Machine-readable catalog (78 entries, 9KB)
│   └── <id>/SKILL.md       # Per-template design spec (78 templates)
└── references/
    └── template-catalog.md # Human-readable catalog with design principles
```

## Template Categories

| Category | Count | Description |
|----------|-------|-------------|
| slides | 22 | Decks, presentations, keynote slides |
| prototype | 8 | Web prototypes, landing pages, wireframes |
| dashboard | 8 | KPI dashboards, kanban boards, analytics |
| card | 7 | Twitter cards, XHS cards, social graphics |
| video | 8 | Hyperframes, motion graphics, title frames |
| poster | 5 | Editorial posters, device mockups |
| doc | 8 | Specs, runbooks, memos, meeting notes |
| article | 3 | Magazine articles, blog posts |
| data | 2 | Data reports, experiment readouts |
| finance | 2 | Finance reports, invoices |
| mobile | 3 | App screens, onboarding flows |
| resume | 1 | Single-page modern resume |
| email | 1 | Marketing email template |
| ppt | 1 | Keynote-style slide deck |

## Prerequisites

- `premailer` — CSS inlining (`pip install premailer cssutils`)
- `playwright` — PNG export via headless Chromium (`pip install playwright && playwright install chromium`)
- `gemini-cli` — optional but recommended for visual QA (install from `lesterppo/gemini-web-cli`)

## Anti-Patterns (Proven Bugs)

These CSS/JS patterns WILL produce broken output. Documented from 4-round Gemini Pro visual review of a Swiss International deck:

1. **AP1:** `style.display='flex'` inline overrides CSS classes → all slides composite
2. **AP2:** `.slide.active{flex-direction:column}` breaks row layouts
3. **AP3:** `flex:1` child without parent `height:100vh` → content clips
4. **AP4:** `text-align:center` on KPI labels → jagged negative space
5. **AP5:** KPI bar heights inverted (smallest = tallest)
6. **AP6:** Timeline dots on the line, blue dates compete with black titles

See SKILL.md Anti-Patterns section for detection and fix for each.

## Reference Implementation

`templates/deck-swiss-international/example.html` — 8-slide Klein Blue deck, 4-round Gemini Pro-validated. Study its JS navigation, CSS-only display toggling, KPI towers, H-bar charts, and 16-column grid layout.
