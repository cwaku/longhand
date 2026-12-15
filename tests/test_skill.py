import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "plugin" / "skills" / "longhand"
CHECK = SKILL / "scripts" / "check.py"


def text_of(path):
    return Path(path).read_text(encoding="utf-8")


class Skill(unittest.TestCase):
    def test_every_version_agrees(self):
        plugin = json.loads(text_of(ROOT / "plugin/.claude-plugin/plugin.json"))
        market = json.loads(text_of(ROOT / ".claude-plugin/marketplace.json"))
        front = re.search(r'(?m)^  version: "(.+)"$', text_of(SKILL / "SKILL.md"))
        record = re.search(
            r"(?m)^- Skill version: (\S+)$", text_of(SKILL / "references/maintenance.md"))
        newest = re.search(r"(?m)^## (\S+)", text_of(ROOT / "CHANGELOG.md"))
        self.assertEqual(
            {market["plugins"][0]["version"], front.group(1), record.group(1), newest.group(1)},
            {plugin["version"]})

    def test_the_skill_follows_its_own_dash_rule(self):
        files = [SKILL / "SKILL.md"] + sorted((SKILL / "references").glob("*.md"))
        result = subprocess.run(
            [sys.executable, str(CHECK), "--only", "dashes"] + [str(f) for f in files],
            stdout=subprocess.PIPE, universal_newlines=True)
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_every_file_the_skill_names_exists(self):
        names = set(re.findall(r"(?:references|scripts)/[\w-]+\.\w+", text_of(SKILL / "SKILL.md")))
        self.assertTrue(names)
        for name in names:
            self.assertTrue((SKILL / name).is_file(), name)

    def test_the_skill_carries_the_license(self):
        self.assertEqual(text_of(SKILL / "LICENSE"), text_of(ROOT / "LICENSE"))

    def test_the_package_holds_one_skill_folder(self):
        with tempfile.TemporaryDirectory() as out:
            subprocess.run(
                [sys.executable, str(ROOT / "scripts/package.py"), out],
                check=True, stdout=subprocess.PIPE)
            with zipfile.ZipFile(str(Path(out) / "longhand.skill")) as archive:
                names = archive.namelist()
        wanted = {"longhand/" + p.relative_to(SKILL).as_posix() for p in SKILL.rglob("*")
                  if p.is_file() and "__pycache__" not in p.parts}
        self.assertEqual(set(names), wanted)


class CheckScript(unittest.TestCase):
    def check(self, text, *args):
        return subprocess.run(
            [sys.executable, str(CHECK)] + list(args) + ["-"], input=text.encode("utf-8"),
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            env=dict(os.environ, PYTHONIOENCODING="utf-8")).returncode

    def test_fails_on_each_kind(self):
        for text in ("a \u2014 b", "1\u20132", ":contentReference[oaicite:0]", "[Your Name]",
                     "citeturn0search0", "[link to the revised article]", "INSERT_SOURCE_URL_30",
                     "https://example.com/?utm_source=chatgpt.com", "a &mdash; b",
                     "```\na\n```\nDear [Your Name]"):
            self.assertEqual(self.check(text), 1, text)

    def test_leaves_code_and_ordinary_names_alone(self):
        for text in ("Use `[Your Name]` here", "```\n[Your Name]\n```",
                     "```\n[Your Name]\n`````\n", "Raise INSERT_BATCH_SIZE",
                     "Press [Insert] to toggle", "Open [Your account][1].",
                     "https://example.com/a\u2014b", "text " + "`" * 20000):
            self.assertEqual(self.check(text), 0, text[:40])

    def test_dashes_can_be_allowed(self):
        os.environ["LONGHAND_DASHES"] = "allow"
        self.addCleanup(os.environ.pop, "LONGHAND_DASHES")
        self.assertEqual(self.check("a \u2014 b"), 0)
        self.assertEqual(self.check("[Your Name]"), 1)

    def test_markdown_code_blocks(self):
        name = "[Your Name]"
        for text, wanted in (
                ("```\r\nx\r\n```\r\n%s\r\n", 1),
                ("Run:\n\n    %s\n\n    %s\n\nDone.\n", 0),
                ("Run:\n\n\t%s\n", 0),
                ("# Usage\n    %s\n", 0),
                ("a paragraph\n    %s\n", 1),
                ("- one\n\n    %s\n", 1),
                ("- one\n\n      %s\n", 0),
                ("1. one\n   ```\n   %s\n   ```\n", 0),
                ("- ```\n  %s\n  ```\n", 0),
                ("- ```\n  x\n  ```\n\n%s\n", 1),
                ("> ```\n> %s\n> ```\n", 0),
                ("> ```\n> x\n\n%s\n", 1),
                ("```\n> ```\n%s\n```\n", 0),
                ("~~~\n```\n%s\n~~~\n", 0),
                ("> %s\n", 1)):
            with tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / "a.md"
                path.write_bytes(text.replace("%s", name).encode("utf-8"))
                result = subprocess.run(
                    [sys.executable, str(CHECK), str(path)], stdout=subprocess.PIPE)
                self.assertEqual(result.returncode, wanted, text)

    def test_reads_office_files(self):
        cells = {"word/document.xml": "<w:p>a<w:p>b</w:p>Dear [Your Name]</w:p>",
                 "ppt/slides/slide1.xml": "<a:p><a:t>Dear [Your Name]</a:t></a:p>",
                 "xl/sharedStrings.xml": "<sst><si><t>Dear [Your Name]</t></si></sst>",
                 "xl/worksheets/sheet3.xml":
                     '<c r="A1" t="str"/><c t="str"><f>A1&amp;"x"</f><v>Dear [Your Name]</v></c>',
                 "xl/worksheets/sheet2.xml": "<x:c><x:is><x:t>[Your Name]</x:t></x:is></x:c>",
                 "xl/worksheets/sheet1.xml":
                     '<c t="inlineStr"><is><t xml:space="preserve">Dear [Your Name]</t></is></c>'}
        for name, xml in cells.items():
            with tempfile.TemporaryDirectory() as folder:
                kind = {"w": ".docx", "p": ".pptx", "x": ".xlsx"}[name[0]]
                book = str(Path(folder) / ("a" + kind))
                with zipfile.ZipFile(book, "w") as archive:
                    archive.writestr(name, xml)
                result = subprocess.run(
                    [sys.executable, str(CHECK), book], stdout=subprocess.PIPE)
                self.assertEqual(result.returncode, 1, name)

    def test_residue_only_fails_when_strict(self):
        self.assertEqual(self.check("Great question!"), 0)
        self.assertEqual(self.check("Great question!", "--strict"), 1)


if __name__ == "__main__":
    unittest.main()
