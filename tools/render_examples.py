#!/usr/bin/env python3
"""Render every example page from its source. Usage: python3 tools/render_examples.py [output_dir]"""
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXAMPLES = [  # (skill, renderer, source file)
    ("buzz-report", "render_buzz_report.py", "1-buzz-report.md"),
    ("trends-matrix", "render_trends_matrix.py", "2-trends-matrix.json"),
    ("convergence-map", "render_convergence_map.py", "3-convergence-map.json"),
    ("initial-opportunity-map", "render_opportunity_map.py", "4-opportunity-map.json"),
    ("intent-statement", "render_intent_statement.py", "5-intent-statement.json"),
]


def render_all(out_dir):
    out_dir = pathlib.Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for skill, script, source in EXAMPLES:
        src = ROOT / "examples" / source
        subprocess.run(
            [sys.executable, str(ROOT / "skills" / skill / "scripts" / script), str(src),
             str(out_dir / (src.stem + ".html"))],
            check=True, stdout=subprocess.DEVNULL)


if __name__ == "__main__":
    render_all(sys.argv[1] if len(sys.argv) > 1 else ROOT / "examples")
