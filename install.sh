#!/usr/bin/env bash
# install.sh — Install Hermes HTML Anything skill
# Usage: ./install.sh [HERMES_HOME]
# Default HERMES_HOME: ~/.hermes

set -euo pipefail

HERMES_HOME="${1:-$HOME/.hermes}"
SKILL_DIR="$HERMES_HOME/skills/creative/html-anything"

echo "=== Hermes HTML Anything Installer ==="
echo ""
echo "Target: $SKILL_DIR"

if [ -d "$SKILL_DIR" ]; then
    echo "⚠  Skill directory already exists. Overwrite? [y/N] "
    read -r answer
    if [ "$answer" != "y" ] && [ "$answer" != "Y" ]; then
        echo "Aborted."
        exit 0
    fi
    rm -rf "$SKILL_DIR"
fi

# Copy skill files
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$SKILL_DIR"
cp "$SCRIPT_DIR/SKILL.md" "$SKILL_DIR/"
cp "$SCRIPT_DIR/AGENTS.md" "$SKILL_DIR/"
cp -r "$SCRIPT_DIR/scripts" "$SKILL_DIR/"
cp -r "$SCRIPT_DIR/templates" "$SKILL_DIR/"
cp -r "$SCRIPT_DIR/references" "$SKILL_DIR/"

echo "✓ Skill installed to $SKILL_DIR"
echo ""

# Check prerequisites
echo "=== Checking prerequisites ==="

if python3 -c "import premailer" 2>/dev/null; then
    echo "✓ premailer available"
else
    echo "⚠ premailer not found. Install: pip install premailer cssutils"
fi

if python3 -c "from playwright.sync_api import sync_playwright" 2>/dev/null; then
    echo "✓ playwright available"
else
    echo "⚠ playwright not found. Install: pip install playwright && playwright install chromium"
fi

echo ""
echo "=== Done ==="
echo "Load in Hermes: /skill html-anything"
echo "Export tool:   python3 $SKILL_DIR/scripts/html_export.py --help"
