import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOOKS = ROOT / "plugin" / "hooks"
WRAPPER = HOOKS / "run-hook.sh"
DASH = "—"

sys.dont_write_bytecode = True
sys.path.insert(0, str(HOOKS))
import inject  # noqa: E402


def run(*args, data=None, raw=None, env=None, wrapper=WRAPPER):
    clean = {k: v for k, v in os.environ.items() if not k.startswith("LONGHAND_")}
    clean.update(env or {})
    # Claude Code sends raw UTF-8, so the test must not escape it.
    text = raw if raw is not None else json.dumps(data or {}, ensure_ascii=False)
    return subprocess.run(
        ["/bin/bash", str(wrapper)] + list(args), input=text.encode("utf-8"),
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=clean,
    )


def write(path, content):
    return {"tool_name": "Write", "tool_input": {"file_path": path, "content": content}}


def bash(command):
    return {"tool_name": "Bash", "tool_input": {"command": command}}


class Inject(unittest.TestCase):
    def context(self, part, env=None, **data):
        data.setdefault("hook_event_name", "SessionStart")
        result = run("inject", str(part), data=data, env=env)
        self.assertEqual(result.returncode, 0)
        if not result.stdout:
            return ""
        return json.loads(result.stdout.decode("utf-8"))["hookSpecificOutput"]["additionalContext"]

    def registered(self, event):
        config = json.loads((HOOKS / "hooks.json").read_text("utf-8"))
        commands = [h["command"] for group in config["hooks"][event] for h in group["hooks"]]
        return [int(c.rsplit(" ", 1)[1]) for c in commands]

    def test_every_part_of_the_skill_is_registered(self):
        parts = inject.split(inject.SKILL.read_text(encoding="utf-8"))
        wanted = list(range(1, len(parts) + 1))
        self.assertEqual(self.registered("SessionStart"), wanted)
        self.assertEqual(self.registered("SubagentStart"), wanted)

    def test_the_parts_hold_the_whole_skill(self):
        body = inject.SKILL.read_text(encoding="utf-8").split("\n---\n", 1)[1]
        together = "\n".join(self.context(n) for n in self.registered("SessionStart"))
        for line in body.splitlines():
            self.assertIn(line, together)

    def test_every_output_stays_under_the_preview_cut(self):
        for part in self.registered("SessionStart"):
            result = run("inject", str(part), data={}, env={"LONGHAND_DASHES": "allow"})
            self.assertLess(len(result.stdout), 10000)

    def test_a_part_past_the_end_prints_nothing(self):
        self.assertEqual(self.context(99), "")

    def test_names_the_event_it_answers(self):
        result = run("inject", "1", data={"hook_event_name": "SubagentStart"})
        output = json.loads(result.stdout.decode("utf-8"))["hookSpecificOutput"]
        self.assertEqual(output["hookEventName"], "SubagentStart")

    def test_skips_agents_that_only_search(self):
        self.assertEqual(self.context(1, agent_type="Explore"), "")
        self.assertNotEqual(self.context(1, agent_type="general-purpose"), "")

    def test_a_resumed_session_loads_it_once(self):
        with tempfile.TemporaryDirectory() as folder:
            session = Path(folder) / "abc.jsonl"
            session.write_text("{}\n", encoding="utf-8")
            data = {"source": "resume", "transcript_path": str(session)}
            first = self.context(1, **data)
            self.assertNotEqual(first, "")
            session.write_text(json.dumps(first), encoding="utf-8")
            self.assertEqual(self.context(1, **data), "")
            self.assertEqual(self.context(2, **data), "")
            self.assertNotEqual(self.context(1, **dict(data, source="compact")), "")

            # A changed dash setting reaches a session that has the skill.
            allow = {"LONGHAND_DASHES": "allow"}
            changed = self.context(1, env=allow, **data)
            self.assertIn("allows dashes", changed)
            self.assertLess(len(changed), 200)
            with open(str(session), "a", encoding="utf-8") as lines:
                lines.write("\n" + changed)
            self.assertEqual(self.context(1, env=allow, **data), "")
            self.assertIn("no longer allows", self.context(1, **data))

    def test_switches(self):
        self.assertEqual(self.context(1, env={"LONGHAND_INJECT": "off"}), "")
        self.assertIn("allows dashes", self.context(1, env={"LONGHAND_DASHES": "allow"}))
        self.assertNotIn("allows dashes", self.context(1))


class Checking(unittest.TestCase):
    def flagged(self, data, env=None):
        # A message is held back only in a session that keeps a transcript.
        data = dict({"transcript_path": os.devnull}, **data)
        result = run("check", data=data, env=env)
        self.assertIn(result.returncode, (0, 2), result.stderr)
        self.assertEqual(result.stdout, b"")
        self.assertEqual(bool(result.stderr), result.returncode == 2)
        return result.returncode == 2


class CheckFiles(Checking):
    def test_prose(self):
        self.assertTrue(self.flagged(write("/p/a.md", "One thing " + DASH + " another")))
        self.assertTrue(self.flagged(write("/p/a.md", "Dear [Your Name],")))
        self.assertFalse(self.flagged(write("/p/a.md", "One thing, then another.")))
        self.assertFalse(self.flagged(write("/p/a.md", "Run `a " + DASH + " b` now.")))

    def test_html_is_read_as_html(self):
        self.assertTrue(self.flagged(write("/p/a.html", "<p>one &mdash; two</p>")))
        self.assertFalse(self.flagged(write("/p/a.html", "<script>s = '" + DASH + "'</script>")))

    def test_source_code_checks_comments_only(self):
        comments = {
            "a.py": ['def f():\n    """One %s two."""\n', "x = 1  # one %s two\n"],
            "a.ex": ['@doc """\nOne %s two.\n"""\n', "x = 1 # one %s two\n"],
            "a.rb": ["# one %s two\n"],
            "a.yml": ["a: 1 # one %s two\n"],
            "a.ts": ["const a = `b`; // one %s two\n", "/**\n * one %s two\n */\n"],
            "a.sql": ["select 1 -- one %s two\n", "/* one %s two */\n"],
            "a.lua": ["--[[\none %s two\n]]\n"],
            "a.hs": ["{- one %s two -}\n"],
            "Dockerfile": ["# one %s two\n"],
        }
        code = {
            "a.py": ['x = """one %s two"""\n', 'f(\n    """one %s two""")\n',
                     'def f(parts):\n    "%s".join(parts)\n',
                     'print("step 1 # of 3 %s done")\n', "q = \"'''\"\nS = '%s'\n"],
            "a.ex": ['x = """\none %s two\n"""\n', "x = ~s(Deployed #{app} %s done)\n"],
            "a.rb": ["<<~MSG\n  Deployed #{app} %s took #{secs}s\nMSG\n"],
            "a.yml": ["a: |\n  one\n\n  two # three %s\nb: 1\n",
                      'title: "Part # 2 %s intro"\n'],
            "a.ts": ['glob("src/*.js");\nconst S = " %s ";\n', 'const u = "https://a.b/%s";\n',
                     'const f = (h) => /^https?:\\/\\//.test(h) ? "a %s b" : "c";\n',
                     'p.split(/\\//).join(" %s ");\n', "const r = /[//%s]/u;\n",
                     'p.replace(/\\/*$/, "");\n\nconst S = " %s ";\n',
                     "/* a */ const S = '%s';\n", "const s = `\n// one %s two\n`;\n"],
            "a.css": ['a { background: url("img/*.png") }\nb { content: "%s" }\n',
                      '.a{background:url(//x.com/a.png)}.b{content:"%s"}\n'],
            "a.sql": ["select ' -- one %s two'\n"],
            "a.bin": ["one %s two"],
        }
        for samples, wanted in ((comments, True), (code, False)):
            for name, texts in samples.items():
                for text in texts:
                    data = write("/p/" + name, text % DASH)
                    self.assertEqual(self.flagged(data), wanted, (name, text))
        self.assertTrue(self.flagged(write("/p/a.py", "# Dear [Your Name]\n")))

    def test_templates_check_dashes_only(self):
        self.assertTrue(self.flagged(write("/p/a.tsx", "<p>a " + DASH + " b</p>")))
        self.assertFalse(self.flagged(write("/p/a.tsx", "<p>[Your Name]</p>")))

    def test_an_edit_checks_the_new_text(self):
        data = {"tool_name": "Edit", "tool_input": {
            "file_path": "/p/a.md", "old_string": "a " + DASH + " b", "new_string": "a, b"}}
        self.assertFalse(self.flagged(data))
        data["tool_input"]["new_string"] = "a " + DASH + " c"
        self.assertTrue(self.flagged(data))

    def test_an_edit_is_read_in_its_place(self):
        cases = [("a.py", "# one %s two\nx = 1\n", True), ("a.py", 'x = "one %s two"\n', False),
                 ("a.md", "one %s two\n", True), ("a.md", "```\none %s two\n```\n", False)]
        with tempfile.TemporaryDirectory() as folder:
            for name, text, wanted in cases:
                path = Path(folder) / name
                path.write_text(text % DASH, encoding="utf-8")
                edit = {"tool_name": "Edit", "tool_input": {
                    "file_path": str(path), "old_string": "x",
                    "new_string": "one " + DASH + " two"}}
                self.assertEqual(self.flagged(edit), wanted, text)
            path.write_text("old " + DASH + " words\nnew words\n", encoding="utf-8")
            edit["tool_input"]["new_string"] = "new words"
            self.assertFalse(self.flagged(edit))

            # The same words in the code Claude changed and in a comment it didn't.
            path = Path(folder) / "c.py"
            for old_line, new_line, wanted in (
                    ("x = 'old'  # a %s b", "x = 'a %s b'  # a %s b", False),
                    ("x = 'a %s b'  # old", "x = 'a %s b'  # a %s b", True)):
                old_line, new_line = (line.replace("%s", DASH) for line in (old_line, new_line))
                before = "import os\n\n" + old_line + "\n"
                path.write_text("import os\n\n" + new_line + "\n", encoding="utf-8")
                edit["tool_input"].update(
                    file_path=str(path), old_string="old", new_string="a " + DASH + " b")
                patch = [{"oldStart": 1, "newStart": 1, "lines": [
                    " import os", " ", "-" + old_line, "+" + new_line]}]
                for original in (before, None):
                    edit["tool_response"] = {"originalFile": original, "structuredPatch": patch}
                    self.assertEqual(self.flagged(edit), wanted, (new_line, original))

            # The patch shows tabs as spaces.
            path = Path(folder) / "a.go"
            text = "a " + DASH + " b"
            for old_line, wanted in (('s := "old" // ' + text, False),
                                     ('s := "' + text + '" // old', True)):
                line = 's := "' + text + '" // ' + text
                path.write_text("func f() {\n\t" + line + "\n}\n", encoding="utf-8")
                edit["tool_input"].update(file_path=str(path), old_string="old", new_string=text)
                edit["tool_response"] = {"originalFile": None, "structuredPatch": [
                    {"oldStart": 1, "newStart": 1, "lines": [
                        " func f() {", "-  " + old_line, "+  " + line, " }"]}]}
                self.assertEqual(self.flagged(edit), wanted, old_line)

            path = Path(folder) / "b.py"
            text = "one " + DASH + " two"
            path.write_text('x = "' + text + '"\n# ' + text + "\n", encoding="utf-8")
            edit["tool_input"].update(file_path=str(path), new_string=text)
            for original, wanted in (('x = "old"\n# %s\n' % text, False),
                                     ('x = "%s"\n# old\n' % text, True),
                                     ('x = "old"\n# old\n', True)):
                edit["tool_input"]["replace_all"] = original.count("old") > 1
                edit["tool_response"] = {"originalFile": original}
                self.assertEqual(self.flagged(edit), wanted, original)
            edit["tool_response"] = {"originalFile": None, "structuredPatch": [
                {"oldStart": 1, "newStart": 1, "lines": ["-x", "+x", "-# old", "+# " + text]}]}
            self.assertTrue(self.flagged(edit))
            edit["tool_input"]["replace_all"] = False

            path.write_text("# [Your Name]\n", encoding="utf-8")
            edit["tool_input"]["new_string"] = " Name"
            del edit["tool_response"]
            self.assertTrue(self.flagged(edit))

    def test_skips_code_someone_else_wrote_and_skills(self):
        for path in ("/p/node_modules/x/a.md", "/home/u/.claude/skills/x/SKILL.md",
                     "/p/longhand/plugin/skills/longhand/references/patterns.md"):
            self.assertFalse(self.flagged(write(path, "a " + DASH + " b")), path)

    def test_long_findings_are_cut(self):
        result = run("check", data=write("/p/a.md", "Dear [Your Name],\n" * 500))
        self.assertIn(b"and 480 more", result.stderr)
        self.assertLess(len(result.stderr), 10000)
        result = run("check", data=write("/p/a.md", "\u2015" * 200))
        self.assertEqual(result.returncode, 2)
        self.assertLess(len(result.stderr), 10000)
        result = run("check", data=write("/p/a.md", "Great question\n" * 30 + "[Your Name]"))
        self.assertIn(b"bracketed placeholder", result.stderr)

    def test_switches(self):
        dash = write("/p/a.md", "One " + DASH + " two")
        slot = write("/p/a.md", "Dear [Your Name],")
        self.assertFalse(self.flagged(dash, env={"LONGHAND_CHECK": "off"}))
        self.assertFalse(self.flagged(dash, env={"LONGHAND_DASHES": "allow"}))
        self.assertTrue(self.flagged(slot, env={"LONGHAND_DASHES": "allow"}))

    def test_a_locale_without_utf8_still_works(self):
        data = write("/p/a.md", "One " + DASH + " two")
        self.assertTrue(self.flagged(data, env={"LC_ALL": "C", "PYTHONUTF8": "0"}))


class CheckMessages(Checking):
    def test_messages(self):
        for command in ("git commit -m '%s'", "cd /p && git -C /p commit -m '%s'",
                        "git add a\ngit commit -m '%s'", "GIT_EDITOR=true git commit -m '%s'",
                        "git commit -am '%s'", "git commit --message='%s'", "git commit -m'%s'",
                        "git commit -m \"$(cat <<'EOF'\nfix \"it\", don't\n\n%s\nEOF\n)\"",
                        "git commit -F - <<EOF\n%s\nEOF", "git commit \\\n  -m '%s'",
                        "if true; then git commit -m '%s'; fi",
                        "gh pr create --title '%s'", "gh pr create -t a --body \"%s\"",
                        "gh pr comment 5 -b '%s'", "gh pr review 5 --comment -b '%s'",
                        "gh issue create -R a/b --title=a --body='%s'",
                        "gh release create v1 --notes '%s'",
                        "gh pr create --body-file - <<'EOF'\n%s\nEOF",
                        "gh pr revert 5 --body '%s'",
                        "gh -R a/b pr create --title '%s'",
                        "gh api repos/a/b/pulls/1/comments -f body='%s'",
                        "echo it#s; git commit -m 'fix #12: %s'"):
            self.assertTrue(self.flagged(bash(command % ("a " + DASH + " b"))), command)

    def test_only_the_message_is_checked(self):
        for command in ("echo '%s'", "git commit -m 'plain words' # %s",
                        "sed -i 's/%s/,/g' a.md && git commit -am 'Remove dashes'",
                        "grep -rn '%s' docs/ ; git commit -m 'Tidy docs'",
                        "git add 'a%sb.md' && git commit -m 'Add a file'",
                        "git commit -m 'Add notes' -- 'notes/2024%s25.md'",
                        "grep -rn 'git commit' . # %s",
                        "git commit -m 'plain' # not -m 'a %s b'",
                        "git commit -m 'plain' -- -m 'a%sb.md'",
                        "gh api graphql -f query='%s'",
                        "gh pr list --search '%s'", "gh pr view 12 | grep -c '%s'",
                        "cat > a.py <<'EOF'\nrun('x && git commit -m y')\nD = '%s'\nEOF\n"
                        "git commit -m 'Add a script'",
                        "git commit -m 'unfinished %s"):
            self.assertFalse(self.flagged(bash(command % DASH)), command)

    def test_code_in_a_message_is_left_alone(self):
        self.assertFalse(self.flagged(bash(
            "gh pr create -t 'Email' --body 'Adds `[Your Name]` and INSERT_BATCH_SIZE'")))

    def test_long_commands_finish(self):
        for command in ("a=1;" * 50000 + "git commit -m x",
                        "curl '?" + "&k=v" * 40000 + "'; git commit -m x",
                        "cat <<a\n" * 20000 + "git commit -m x"):
            start = time.time()
            self.assertFalse(self.flagged(bash(command)))
            self.assertLess(time.time() - start, 10)

    def test_connectors_check_every_string(self):
        data = {"tool_name": "mcp__claude_ai_Gmail__create_draft",
                "tool_input": {"to": ["a@example.com"], "parts": [{"body": "a " + DASH + " b"}]}}
        self.assertTrue(self.flagged(data))

    def test_the_readme_names_the_agents_it_skips(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for name in inject.SKIP_AGENTS:
            self.assertIn("`" + name + "`", readme)

    def test_files_without_an_ending(self):
        for name, wanted in (("README", True), ("CHANGELOG", True), ("LICENSE", False)):
            self.assertEqual(self.flagged(write("/p/" + name, "a " + DASH + " b\n")), wanted, name)

    def test_comment_markers_inside_data(self):
        nested = "const h = `<ul>${items.map((i) => { return `<li>${i} // a %s b</li>`; })} // %s</ul>`;\n"
        for name, text, wanted in (
                ("a.js", nested, False),
                ("a.js", nested + "// a %s b\n", True),
                ("a.ts", "const a = `${f({b: 1})} // %s`;\n", False),
                ("a.ts", "const a = `${f(1 /* a %s b */)}`;\n", True),
                ("a.sh", "cat <<EOF\n# Title %s x\nEOF\n", False),
                ("a.sh", "cat <<-'EOF' > a\n# Title\n\tEOF\n# Title %s x\n", True),
                ("a.sh", 'echo "\n# Title %s x\n"\n', False),
                ("a.sh", "# don't\necho 1 # it's a %s b\n", True),
                ("a.rb", "class << self\n  # a %s b\n  self.x = 1\nend\n", True),
                ("a.php", "<?php\n$a = <<<EOT\n// a %s b\nEOT;\n", False),
                ("a.go", "const a = `\\\\`\nconst b = `\n// a %s b`\n", False),
                ("a.go", "const a = `\\`\n// a %s b\nconst b = `x`\n", True),
                ("a.rs", 'let a = "\n// a %s b";\nlet b = r#"\n// "a" %s"#;\n', False),
                ("a.rs", "fn f<'a>(b: &'a str) {} // a %s b\nlet c = '\"'; // d\n", True),
                ("a.lua", "a = [[\n-- a %s b\n]]\nb = [==[ ]] -- %s ]==]\n", False),
                ("a.lua", "--[=[ a ]] %s b ]=]\n", True),
                ("a.cpp", 'auto s = R"(\n// "a" %s b\n)"; // c\n', False),
                ("a.cpp", 'auto s = R"x(a)" )x"; // a %s b\n', True),
                ("a.yml", 'm: "see\n  issue # 4 %s b"\n', False),
                ("a.yml", "m: 'it''s\n  issue # 4 %s b'\n", False),
                ("a.yml", "m: it's\nn: 1 # a %s b\no: it's\n", True),
                ("a.yml", "m: | # why\n  release #4\n  a # b %s c\n", False),
                ("a.yml", "m: |\n\n  a # b %s c\n", False),
                ("a.yml", "m: |\r\n  a # b %s c\r\n# d %s e\r\n", True),
                ("a.py", "b'a %s b'\n", False)):
            self.assertEqual(
                self.flagged(write("/p/" + name, text.replace("%s", DASH))), wanted, text)

    def test_connectors_skip_text_claude_is_not_writing(self):
        text = "a " + DASH + " b"
        for tool, args, wanted in (
                ("Claude_Docs__update", {"payload": {"target": {"text": text}, "with": "a, b"}}, False),
                ("Claude_Docs__update", {"payload": {"target": {"text": "a, b"}, "with": text}}, True),
                ("Google_Drive__create_file", {"title": "a.csv", "textContent": text}, False),
                ("Google_Drive__create_file", {"title": "a.py", "textContent": "x = '%s'" % text}, False),
                ("Google_Drive__create_file", {"title": "a.md", "textContent": text}, True),
                ("Google_Drive__create_file", {"title": "Notes", "textContent": text}, True),
                ("Google_Drive__create_file", {"title": "Notes v1.2", "textContent": text}, True),
                ("Google_Drive__create_file", {"title": "Review of app.py", "textContent": text}, True),
                ("Google_Drive__create_file", {"title": "Sales 2026.csv", "textContent": text}, False),
                ("Gmail__send_message", {"htmlBody": "<p>a &mdash; b</p>"}, True)):
            data = {"tool_name": "mcp__claude_ai_" + tool, "tool_input": args}
            self.assertEqual(self.flagged(data), wanted, (tool, args))

    def test_the_same_text_goes_through_on_the_second_try(self):
        with tempfile.TemporaryDirectory() as folder:
            session = Path(folder) / "abc.jsonl"
            session.write_text("{}\n", encoding="utf-8")
            data = dict(bash("git commit -m 'a " + DASH + " b'"), transcript_path=str(session))
            first = run("check", data=data)
            self.assertEqual(first.returncode, 2)
            session.write_bytes(first.stderr)
            self.assertFalse(self.flagged(data))
            other = dict(data, tool_input={"command": "git commit -m 'c " + DASH + " d'"})
            self.assertTrue(self.flagged(other))

            self.assertFalse(self.flagged(dict(other, transcript_path=folder + "/none.jsonl")))

            session.write_text("{}\n", encoding="utf-8")
            data["agent_id"] = "a1b2"
            self.assertTrue(self.flagged(data))
            agents = Path(folder) / "abc" / "subagents"
            agents.mkdir(parents=True)
            (agents / "agent-a1b2.jsonl").write_bytes(first.stderr)
            self.assertFalse(self.flagged(data))


class NeverInTheWay(unittest.TestCase):
    def quiet(self, result):
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, b"", b""))

    def test_bad_input(self):
        for raw in ("", "not json", "[]", '{"tool_name": "Write", "tool_input": null}',
                    '{"tool_input": {"a": "[Your Name]"}}',
                    '{"tool_name": "mcp__x__y", "tool_input": ["[Your Name]"]}'):
            self.quiet(run("check", raw=raw))
        self.quiet(run("inject", "1", raw="not json"))
        self.quiet(run("inject", "x"))
        self.quiet(run("nonsense"))

    def test_a_crash_in_the_scanner(self):
        with tempfile.TemporaryDirectory() as folder:
            copy = Path(folder) / "plugin"
            shutil.copytree(str(ROOT / "plugin"), str(copy))
            (copy / "skills/longhand/scripts/check.py").write_text("raise RuntimeError\n")
            self.quiet(run(
                "check", data=write("/p/a.md", DASH), wrapper=copy / "hooks/run-hook.sh"))

    def test_no_python(self):
        with tempfile.TemporaryDirectory() as empty:
            for args in (["inject", "1"], ["check"]):
                self.quiet(run(*args, data=write("/p/a.md", DASH), env={"PATH": empty}))

    def test_missing_scripts(self):
        with tempfile.TemporaryDirectory() as folder:
            lone = Path(folder) / "run-hook.sh"
            lone.write_bytes(WRAPPER.read_bytes())
            self.quiet(run("check", data=write("/p/a.md", DASH), wrapper=lone))
            self.quiet(run("inject", "1", wrapper=lone))


if __name__ == "__main__":
    unittest.main()
