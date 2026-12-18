"""Generate original readable SVG schematic cards; no external assets."""

import csv
import html
from pathlib import Path
from textwrap import wrap


def main():
    root = Path("artifacts/local/atlas")
    root.mkdir(parents=True, exist_ok=True)
    with Path("docs/research/capability_registry.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            lines = [r["id"] + " / " + r["capability"], "", "Hypothesized mechanism:"]
            lines += wrap(r["hypothesized mechanism"], 75)
            lines += ["", "Falsification criterion:"]
            lines += wrap(r["falsification test"], 75)
            height = 55 + len(lines) * 26
            tspans = "".join(
                f'<text x="24" y="{40 + i * 26}">{html.escape(t)}</text>'
                for i, t in enumerate(lines)
            )
            svg = (
                f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{height}">'
                f'<rect width="100%" height="100%" rx="12" fill="#102a43"/>'
                f'<g fill="#e5f6f4" font-family="sans-serif" font-size="18">{tspans}</g></svg>'
            )
            (root / f"{r['id']}.svg").write_text(svg)


if __name__ == "__main__":
    main()
