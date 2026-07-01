# Hermes HTML Anything

Generate ship-ready single-file HTML documents from any input using 78 design templates. A [Hermes Agent](https://github.com/NousResearch/hermes-agent) skill based on [nexu-io/html-anything](https://github.com/nexu-io/html-anything) (7.5k★, Apache-2.0).

**Hermes IS the coding agent** — no external CLI, no API keys. You provide content, pick a template, and Hermes generates professionally designed HTML ready to share, export to PNG, or paste into WeChat/Zhihu.

## Quick Install

```bash
git clone https://github.com/lesterppo/hermes-html-anything.git
cd hermes-html-anything
./install.sh
```

Or one-liner:

```bash
git clone https://github.com/lesterppo/hermes-html-anything.git ~/.hermes/skills/creative/html-anything
```

## What You Get

- **78 design templates** across 14 categories: slide decks, posters, social cards, dashboards, data reports, prototypes, resumes, invoices, and more
- **AI-agent-native export tool** with `--json` flag for token-efficient output
- **Built-in validation** that catches common CSS bugs before export
- **Gemini Pro visual QA workflow** — documented multi-turn review pattern
- **Reference implementation** — a battle-tested Swiss International deck with 6 documented anti-patterns

## Usage (Inside Hermes)

```
/skill html-anything
```

Then ask Hermes:
- "Generate a Swiss International slide deck from this data..."
- "Turn this CSV into a data report..."
- "Create a magazine poster about our architecture..."
- "Export this HTML to PNG"
- "Make this WeChat-pasteable"

Or run the export tool directly:

```bash
# Validate
python3 scripts/html_export.py check deck.html --json
# → {"ok":true,"n":0}

# Export PNG
python3 scripts/html_export.py png deck.html -o deck.png --json
# → {"ok":true,"f":"deck.png","kb":123,"w":1440,"h":3200}

# Inline CSS for WeChat/Zhihu
python3 scripts/html_export.py inline article.html -o article-wechat.html --json
# → {"ok":true,"f":"article-wechat.html","kb":45}
```

## Template Categories

| Category | Count | Examples |
|----------|-------|---------|
| slides | 22 | swiss-international, hermes-cyber, guizang-editorial, replit |
| prototypes | 8 | saas-landing, waitlist-page, wireframe-sketch |
| dashboards | 8 | live-dashboard, kanban-board, social-media-dashboard |
| cards | 7 | twitter, xiaohongshu, spotify, reddit |
| posters | 5 | magazine-poster, poster-hero, mockup-device-3d |
| documents | 8 | exec-briefing-memo, pm-spec, eng-runbook |
| data | 2 | data-report, experiment-readout |
| finance | 2 | finance-report, invoice |
| video | 8 | hyperframes, glitch-title, cinema-light-leak |
| +5 more categories | | articles, mobile, resume, email, keynote |

## Prerequisites

```bash
pip install premailer cssutils playwright
playwright install chromium
```

Optional for visual QA: [gemini-web-cli](https://github.com/lesterppo/gemini-web-cli)

## Credits

Template design specifications from [nexu-io/html-anything](https://github.com/nexu-io/html-anything) (Apache-2.0), built by the Open Design team. This project adds the Hermes Agent integration layer — skill packaging, token-efficient tooling, validation pipeline, and documented visual QA workflow.

## License

MIT — the integration layer. Template specifications remain Apache-2.0 per upstream.
