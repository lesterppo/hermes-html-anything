---
name: html-anything
description: Generate ship-ready HTML from any input using 78 design templates.
version: 1.2.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [html, design, export, templates, slides, poster, prototype]
    category: creative
    related_skills: [slide-deck-builder, ui-generator, excalidraw]
platforms: [linux, macos, wsl]
---

# HTML Anything — Agent-Native Workflow

Generate self-contained single-file HTML from content (markdown, CSV, JSON, text, SQL results) using 78 design templates from [nexu-io/html-anything](https://github.com/nexu-io/html-anything) (Apache-2.0). Hermes IS the coding agent — no external CLI needed.

## Quick Reference

| Action | Command |
|--------|---------|
| Find template | `read_file('templates/index.json')` — pick by category+match |
| Load spec | `skill_view('html-anything', 'templates/<id>/SKILL.md')` |
| Generate HTML | Write single-file .html matching the template spec |
| Validate | `scripts/html_export.py check in.html --json` → `{"ok":true/false,"n":N,"i":[...]}` |
| Export PNG | `scripts/html_export.py png in.html -o out.png --json` → `{"ok":true,"f":"...","kb":N,"w":W,"h":H}` |
| Inline CSS | `scripts/html_export.py inline in.html -o out.html --json` → `{"ok":true,"f":"...","kb":N}` |

**Slash command shortcut:** `/html-export <png|inline|check> <path> [-o out]`

**All tools use `--json` for token-efficient pointer output.** Full output on disk; stdout is ~60 bytes.

## Procedure

### 1. Match Template

Load `templates/index.json` (9KB, grouped by category). Find match:

```
user: "make a poster" → scan poster entries → best match by description
user: "slide deck about X" → scan slides → match by tone (data→swiss-international, dev→hermes-cyber, editorial→guizang-editorial)
user: "twitter card" → card → card-twitter
user: "SaaS landing page" → prototype → saas-landing
```

Load the specific template: `skill_view('html-anything', 'templates/<matched-id>/SKILL.md')`.

### 2. Generate HTML

Write a single-file `.html` matching the template's design spec exactly. Rules:

- CSS in `<style>` tag or Tailwind CDN. No external CSS files.
- No external image URLs — inline SVG or CSS art only.
- Real data only — numbers from user input. Chart heights proportional.
- Vanilla HTML/CSS/JS — no frameworks (React, Vue, etc.).
- Avoid the **6 Anti-Patterns** below.

### 3. Validate

```bash
python3 scripts/html_export.py check <file>.html --json
# → {"ok":true,"n":0}  ← proceed
# → {"ok":false,"n":3,"i":["ap1","no-bg","tag:div"]}  ← fix, re-validate
```

### 4. Visual QA (MANDATORY — Web Gemini Pro, same multi-turn session)

First render ALWAYS has bugs. Submit to **Gemini Pro Web** (via `gemini-cli`, which uses browser-cookie auth — zero API key, reuses your logged-in gemini.google.com session at <your-google-account>). Fix ALL issues in one batch, re-capture, re-submit. Repeat until Pro says PASS.

**CRITICAL — SAME session across ALL rounds.** Gemini Pro accumulates context across turns. If you start a fresh session each round, Pro forgets its own prior review and produces generic or self-contradicting feedback. The `-c` flag persists conversation state; only round 1 uses `--new`.

```bash
# Capture screenshots (once before round 1, re-run after each fix batch)
python3 -c "
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(headless=True)
    pg=b.new_page(viewport={'width':1440,'height':900},device_scale_factor=2)
    pg.goto('file://<absolute-path>.html#s1',wait_until='networkidle',timeout=15000)
    pg.wait_for_timeout(3000)
    for i in range(N):
        pg.screenshot(path=f'/tmp/s_{i+1:02d}.png')
        if i<N-1: pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(800)
    b.close()
"

# Round 1 — start fresh
gemini-cli -m pro -c /tmp/qa.json --new -i /tmp/s_*.png \
  "=== VISUAL QA === Review this [template name] for: compositing, alignment, typography, color, data proportions, spacing. Be brutal."

# Round 2+ — CONTINUE SAME SESSION (no --new!)
gemini-cli -m pro -c /tmp/qa.json -i /tmp/s_*.png \
  "=== ROUND N === Fixed: [list what changed]. PASS or FAIL?"

# NEVER do this:
# gemini-cli -m pro -c /tmp/qa.json --new ...   ← WRONG — starts fresh, loses context
# gemini-cli -m pro --new ...                    ← WRONG — no session file at all
# GEMINI_BROWSER=chrome gemini-cli ...            ← WRONG — switches account mid-review
```

**Session rules (HARDLINE):**
- ONE session file (`-c /tmp/qa.json`) across all rounds
- ONE account (<your-google-account>, Firefox cookies — the default)
- `--new` on round 1 ONLY — every subsequent round omits it
- Same model (`-m pro`) throughout — never downgrade to Flash mid-review
- If rate-limited (error 1097): WAIT 30-60s, retry same session. Never switch accounts.
- Stdout confirms continuity: `"c": "c_xxx", "t": 2"` → same session, turn 2 → correct

**Failure modes:**
- `"c": "c_newid", "t": 1"` → you accidentally started fresh. Delete `/tmp/qa.json` and restart from round 1.
- Pro file uploads time out with `AUTH_EXPIRED` → fall back to text-only prompts describing the issues. Do NOT switch accounts.

### 5. Export

```bash
python3 scripts/html_export.py png <file>.html -o <out>.png --json
# → {"ok":true,"f":"/path/out.png","kb":123,"w":1440,"h":3200}

python3 scripts/html_export.py inline <file>.html -o <out>.html --json
# → {"ok":true,"f":"/path/out.html","kb":45}
```

## Anti-Patterns (Proven Bugs)

These WILL produce broken output. Check for them before shipping.

| # | Bug | Detection | Fix |
|---|-----|-----------|-----|
| AP1 | `style.display='flex'` inline overrides CSS classes → all slides composite | check mode detects `ap1` | Clear inline: `slides[prev].style.display=''` |
| AP2 | `.slide.active{flex-direction:column}` breaks row layouts | Visually: split-screen slides stack vertically | Add `.slide-closing.active{flex-direction:row;height:100vh}` |
| AP3 | `flex:1` child without parent `height:100vh` → content clips at ~40% | Visually: accent block cut off mid-text | Set `height:100vh` on parent flex container |
| AP4 | `text-align:center` on KPI labels → jagged space under bars | Visually: labels don't anchor to bar edges | `.kpi-label{text-align:left;padding-left:2px}` |
| AP5 | KPI bar heights inverted (smallest number = tallest bar) | Visually: "4" taller than "17k+" | Sort by value: largest = tallest |
| AP6 | Timeline dots sit ON the line, blue dates compete with black titles | Visually: cramped timeline | Offset dots by 3-4px, mute dates to `var(--muted)` |

## Design Standards

1. **Fonts**: Inter Tight (display), Inter (body), Noto Sans SC (CJK), JetBrains Mono (data)
2. **Grid**: 8px baseline minimum; decks use 16-column grid
3. **Colors**: max 3 (paper + ink + accent). No rainbow palettes.
4. **Contrast**: body ≥ 4.5:1 against background
5. **Real data**: heights proportional, numbers from user input
6. **No decoration**: every element must serve hierarchy
7. **Single-file**: one .html with inline/CSS+CDN only
8. **Deck nav**: ← → keys, hash routing, `№ NN/NN` counter

## Pitfalls

- **Template SKILL.md files are specs**, not output. Generate HTML matching them.
- **CSS-only charts**: flexbox bars, CSS grids, inline SVG. No Chart.js/ECharts.
- **Body needs explicit background-color** or PNG export gets transparent background.
- **`premailer` not `juice`**: juice has install failure. premailer is mature, already installed.
- **pip3/python3**: Hermes venv at `~/.hermes/hermes-agent/.venv/bin/` uses pip3/python3.
- **Reference implementation**: `templates/deck-swiss-international/example.html` — 8-slide Klein Blue deck, 4-round Gemini Pro-validated. Study its JS navigation, CSS display toggling, KPI towers, H-bar charts, timelines.
