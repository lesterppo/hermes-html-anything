#!/usr/bin/env python3
"""
html_export.py — Export HTML to PNG / CSS-inlined HTML.
AI-agent-native: pointer JSON on stdout, full output on disk.

Usage:
  python3 html_export.py png in.html [-o out.png] [-s 2] [-w 1440] [--json]
  python3 html_export.py inline in.html [-o out.html] [--json]
  python3 html_export.py check in.html [--json]

JSON output (--json):
  png:     {"ok":true, "f":"/path.png",  "kb":31, "w":1440, "h":900}
  inline:  {"ok":true, "f":"/path.html", "kb":15}
  check:   {"ok":true, "n":0}
  error:   {"ok":false, "e":"message"}
  check fail: {"ok":false, "n":3, "i":["no-bg","ap1","tag:div"]}
"""

import argparse, json, os, re, sys
from pathlib import Path


def _json_ok(**kw):
    print(json.dumps({"ok": True, **kw}, ensure_ascii=False))
    sys.exit(0)


def _json_err(msg):
    print(json.dumps({"ok": False, "e": msg}, ensure_ascii=False))
    sys.exit(1)


# ─── png ──────────────────────────────────────────────────────────────

def export_png(input_path, output_path, scale=2, width=1440, json_out=False):
    from playwright.sync_api import sync_playwright

    p = Path(input_path).resolve()
    if not p.exists():
        return _json_err(f"not found: {p}") if json_out else sys.exit(f"Error: {p}")

    html = p.read_text(encoding="utf-8")

    with sync_playwright() as pw:
        b = pw.chromium.launch(headless=True)
        page = b.new_page(viewport={"width": width, "height": 800}, device_scale_factor=1)
        page.set_content(html, wait_until="networkidle", timeout=30000)
        try:
            page.wait_for_load_state("networkidle", timeout=10000)
        except Exception:
            pass
        page.wait_for_timeout(1000)

        bh = page.evaluate("() => document.body.scrollHeight")
        hh = page.evaluate("() => document.documentElement.scrollHeight")
        content_h = max(bh, hh, 800)
        page.set_viewport_size({"width": width, "height": content_h})
        page.wait_for_timeout(500)

        page.screenshot(path=output_path, full_page=True, scale="device" if scale == 1 else "css")
        b.close()

    kb = os.path.getsize(output_path) / 1024
    if json_out:
        _json_ok(f=output_path, kb=round(kb), w=width, h=content_h)
    else:
        print(f"PNG exported: {output_path} ({kb:.0f} KB, {width}×{content_h}px)")


# ─── inline ───────────────────────────────────────────────────────────

def export_inline(input_path, output_path, json_out=False):
    from premailer import transform

    p = Path(input_path).resolve()
    if not p.exists():
        return _json_err(f"not found: {p}") if json_out else sys.exit(f"Error: {p}")

    html = p.read_text(encoding="utf-8")
    result = transform(html, remove_classes=False, strip_important=False, cssutils_logging_level=50)
    Path(output_path).write_text(result, encoding="utf-8")

    kb = os.path.getsize(output_path) / 1024
    if json_out:
        _json_ok(f=output_path, kb=round(kb))
    else:
        print(f"CSS inlined: {output_path} ({kb:.0f} KB)")


# ─── check ────────────────────────────────────────────────────────────

def check_html(input_path, json_out=False):
    """Validate HTML. Returns list of issue codes or []."""
    p = Path(input_path).resolve()
    if not p.exists():
        if json_out:
            _json_err(f"not found: {p}")
        print(f"✗ File not found: {p}")
        sys.exit(1)

    html = p.read_text(encoding="utf-8")
    issues = []

    # 1. Tag balance
    ot = re.findall(r"<(?!area|base|br|col|embed|hr|img|input|link|meta|param|source|track|wbr)([a-zA-Z0-9]+)[^>]*>", html)
    ct = re.findall(r"</([a-zA-Z0-9]+)>", html)
    oc, cc = {}, {}
    for t in ot: oc[t] = oc.get(t, 0) + 1
    for t in ct: cc[t] = cc.get(t, 0) + 1
    for tag in sorted(set(list(oc) + list(cc))):
        if oc.get(tag, 0) != cc.get(tag, 0) and tag not in ("br","hr","img","input","meta","link"):
            issues.append(f"tag:{tag}")

    # 2. Body bg
    if not re.search(r"body\s*\{[^}]*background(?:-color)?\s*:", html, re.I) and \
       not re.search(r'<body[^>]*style\s*=\s*"[^"]*background(?:-color)?\s*:', html, re.I):
        issues.append("no-bg")

    # 3. Font imports reachable
    imports = set(re.findall(r"@import\s+(?:url\([\"']?)?([^)\"'\s;]+)", html))
    if imports:
        from urllib.request import urlopen, Request
        for url in list(imports)[:5]:
            try:
                urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=8)
            except Exception:
                issues.append(f"font:{url.split('/')[-1][:20]}")

    # 4. Slide deck display check
    if re.search(r"\.slide\s*\{[^}]*display\s*:\s*none", html) and \
       not re.search(r"\.slide\.active\s*\{[^}]*display\s*:\s*(?!none)", html):
        issues.append("slide-disp")

    # 5. AP1: inline style.display
    ap1 = re.compile(r"style\.display\s*=\s*(?P<q>['\"])flex(?P=q)")
    ap1c = re.compile(r"style\.display\s*=\s*(?P<q>['\"])\s*(?P=q)")
    if ap1.search(html) and not ap1c.search(html):
        issues.append("ap1")

    if json_out:
        if issues:
            print(json.dumps({"ok": False, "n": len(issues), "i": issues}, ensure_ascii=False))
        else:
            print(json.dumps({"ok": True, "n": 0}, ensure_ascii=False))
    else:
        if not issues:
            print(f"✓ All checks passed — {p}")
        else:
            for code in issues: print(f"  ✗ {code}")
            print(f"✗ {len(issues)} issue(s) — {p}")
    sys.exit(min(len(issues), 1))


# ─── main ─────────────────────────────────────────────────────────────

def main():
    p = argparse.ArgumentParser(description="Export HTML. Use --json for agent-native output.")
    sub = p.add_subparsers(dest="cmd", required=True)

    png = sub.add_parser("png")
    png.add_argument("input")
    png.add_argument("-o", "--output")
    png.add_argument("-s", "--scale", type=int, default=2)
    png.add_argument("-w", "--width", type=int, default=1440)
    png.add_argument("--json", action="store_true")

    il = sub.add_parser("inline")
    il.add_argument("input")
    il.add_argument("-o", "--output")
    il.add_argument("--json", action="store_true")

    ch = sub.add_parser("check")
    ch.add_argument("input")
    ch.add_argument("--json", action="store_true")

    args = p.parse_args()

    if args.cmd == "png":
        o = args.output or str(Path(args.input).with_suffix(".png"))
        export_png(args.input, o, args.scale, args.width, args.json)
    elif args.cmd == "inline":
        o = args.output or str(Path(args.input).with_suffix("")) + "-inlined.html"
        export_inline(args.input, o, args.json)
    elif args.cmd == "check":
        check_html(args.input, args.json)


if __name__ == "__main__":
    main()
