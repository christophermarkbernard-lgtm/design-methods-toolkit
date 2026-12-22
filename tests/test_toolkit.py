"""Run with: python3 -m unittest discover tests"""
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_zips  # noqa: E402
import render_examples  # noqa: E402

SKILLS = ["buzz-report", "convergence-map", "initial-opportunity-map", "intent-statement", "trends-matrix"]


def read(path):
    return pathlib.Path(path).read_text(encoding="utf-8")


class Skills(unittest.TestCase):
    def test_all_five_present(self):
        self.assertEqual(sorted(p.parent.name for p in ROOT.glob("skills/*/SKILL.md")), SKILLS)

    def test_frontmatter_fits_claude_limits(self):
        for name in SKILLS:
            with self.subTest(name):
                text = read(ROOT / "skills" / name / "SKILL.md")
                m = re.match(r"---\nname: (\S+)\ndescription: >-\n((?:  .+\n)+)---\n\n# ", text)
                self.assertIsNotNone(m, "expected one frontmatter block, then the title")
                self.assertEqual(m.group(1), name)
                description = " ".join(line.strip() for line in m.group(2).splitlines())
                self.assertLessEqual(len(description), 1024)
                self.assertNotRegex(description, "[<>]")

    def test_referenced_files_are_bundled(self):
        for name in SKILLS:
            folder = ROOT / "skills" / name
            for ref in set(re.findall(r"(?:scripts|references)/[\w-]+\.\w+", read(folder / "SKILL.md"))):
                with self.subTest(skill=name, ref=ref):
                    self.assertTrue((folder / ref).is_file())

    def test_house_style_is_identical_everywhere(self):
        pattern = r"# ==== TOOLKIT HOUSE STYLE v1 ====.*?# ==== END TOOLKIT HOUSE STYLE v1 ===="
        blocks = [re.search(pattern, read(p), re.S).group(0) for p in ROOT.glob("skills/*/scripts/*.py")]
        self.assertEqual(len(blocks), 5)
        self.assertEqual(len(set(blocks)), 1)


class Rendering(unittest.TestCase):
    def test_example_pages_match_their_sources(self):
        with tempfile.TemporaryDirectory() as tmp:
            render_examples.render_all(tmp)
            for page in sorted(pathlib.Path(tmp).glob("*.html")):
                with self.subTest(page.name):
                    self.assertEqual(read(page), read(ROOT / "examples" / page.name),
                                     "run python3 tools/render_examples.py")

    def test_renders_without_a_utf8_locale(self):
        # Windows and minimal containers don't default to UTF-8.
        env = dict(os.environ, PYTHONUTF8="0", PYTHONCOERCECLOCALE="0", LC_ALL="C")
        with tempfile.TemporaryDirectory() as tmp:
            for skill, script, source in render_examples.EXAMPLES:
                with self.subTest(skill):
                    out = pathlib.Path(tmp) / "out.html"
                    subprocess.run([sys.executable, str(ROOT / "skills" / skill / "scripts" / script),
                                    str(ROOT / "examples" / source), str(out)],
                                   check=True, env=env, capture_output=True)
                    self.assertEqual(read(out), read(ROOT / "examples" / (pathlib.Path(source).stem + ".html")))


class Packaging(unittest.TestCase):
    def test_marketplace_points_at_the_plugin(self):
        plugin = json.loads(read(ROOT / ".claude-plugin/plugin.json"))
        entry, = json.loads(read(ROOT / ".claude-plugin/marketplace.json"))["plugins"]
        self.assertEqual((entry["name"], entry["source"]), (plugin["name"], "./"))

    def test_zips_have_the_skill_folder_at_the_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            zips = build_zips.build(tmp)
            self.assertEqual([z.stem for z in zips], SKILLS)
            for path in zips:
                with self.subTest(path.name), zipfile.ZipFile(path) as zf:
                    names = zf.namelist()
                    self.assertIn(f"{path.stem}/SKILL.md", names)
                    self.assertTrue(any(n.startswith(f"{path.stem}/scripts/render_") for n in names))
                    self.assertTrue(all(n.startswith(path.stem + "/") for n in names))


if __name__ == "__main__":
    unittest.main()
