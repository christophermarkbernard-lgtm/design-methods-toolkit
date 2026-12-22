#!/usr/bin/env python3
"""Build one uploadable ZIP per skill. Usage: python3 tools/build_zips.py [output_dir]

Each ZIP holds the skill's folder at its root (buzz-report/SKILL.md, ...), which is
the layout Claude expects for an uploaded skill.
"""
import pathlib
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent


def build(out_dir):
    out_dir = pathlib.Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    built = []
    for skill in sorted(p.parent for p in (ROOT / "skills").glob("*/SKILL.md")):
        target = out_dir / f"{skill.name}.zip"
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as zf:
            for path in sorted(skill.rglob("*")):
                hidden = any(part.startswith(".") for part in path.relative_to(skill).parts)
                if path.is_file() and not hidden and "__pycache__" not in path.parts:
                    zf.write(path, (pathlib.PurePosixPath(skill.name) / path.relative_to(skill).as_posix()).as_posix())
            zf.write(ROOT / "LICENSE", f"{skill.name}/LICENSE")
        built.append(target)
    return built


if __name__ == "__main__":
    for zip_path in build(sys.argv[1] if len(sys.argv) > 1 else ROOT / "dist"):
        print(zip_path)
