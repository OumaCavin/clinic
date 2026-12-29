"""Validate that every Mermaid diagram parses and renders.

The diagrams are loaded into a real browser with the Mermaid library and then
parsed and rendered, which is the same code path GitHub uses to display them.

Usage
-----
    python scripts/validate_mermaid.py
"""

import pathlib
import sys

from playwright.sync_api import sync_playwright

MERMAID_JS = "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js"
DIAGRAM_DIR = pathlib.Path("docs/diagrams")


def main():
    """Render every diagram and report the result."""
    files = sorted(DIAGRAM_DIR.glob("*.mmd"))
    failures = []

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(args=["--no-sandbox"])
        page = browser.new_page()
        page.goto("about:blank")
        page.add_script_tag(url=MERMAID_JS)
        page.evaluate(
            "window.mermaid.initialize({ startOnLoad: false, securityLevel: 'loose' })"
        )

        for path in files:
            source = path.read_text(encoding="utf-8")
            try:
                page.evaluate(
                    "async (source) => { await window.mermaid.parse(source); }", source
                )
                svg = page.evaluate(
                    "async (source) => { const r = await window.mermaid.render('g' + Date.now(), source); return r.svg; }",
                    source,
                )
                length = len(svg or "")
                status = "PASS" if length > 100 else "FAIL"
                if status == "FAIL":
                    failures.append(f"{path.name}: rendered output was empty")
                print(f"[{status}] {path.name} rendered {length} characters of SVG")
            except Exception as error:  # noqa: BLE001
                failures.append(f"{path.name}: {error}")
                print(f"[FAIL] {path.name} -> {str(error)[:400]}")

        browser.close()

    print("\n" + "=" * 60)
    print(f"Validated {len(files)} diagrams, {len(failures)} failed")
    print("=" * 60)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
