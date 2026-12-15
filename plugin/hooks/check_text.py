"""Check the text Claude wrote or is about to send against the skill's hard rules.

Reads the hook's JSON from stdin. Exits 10 with the findings on stdout when the
text breaks a rule, and 0 otherwise. run-hook.sh turns 10 into the exit code
that hands the findings back to Claude.
"""

import hashlib
import json
import os
import re
import sys
from pathlib import Path

from commands import sent_text
from comments import comments

sys.path.insert(0, str(
    Path(__file__).resolve().parent.parent / "skills" / "longhand" / "scripts"))
import check  # noqa: E402

FOUND = 10
# Claude Code cuts a hook's output to a preview at about 10KB.
MOST_FINDINGS = 20
MOST_BYTES = 9000

PROSE = {".md", ".mdx", ".markdown", ".txt", ".rst", ".html", ".htm"}
PROSE_NAMES = {"readme", "changelog", "changes", "contributing", "news", "notes", "todo"}
CODE_NAMED_TXT = {"cmakelists.txt", "requirements.txt", "robots.txt"}
DATA = {".csv", ".tsv", ".json", ".jsonl", ".ipynb", ".xml", ".svg", ".ics", ".log"}
# Templates mix markup with the copy a user reads, and nothing here can tell
# the two apart. Only dashes are checked: the other rules trip on markup.
TEMPLATES = {".heex", ".eex", ".leex", ".erb", ".vue", ".svelte", ".jsx", ".tsx", ".astro"}
# Code someone else wrote, and build output.
SKIP_DIRS = {"node_modules", "deps", "vendor", "_build", "dist"}
# Skills, this one above all, quote the text they ban.
SKIP_PATHS = ("/.claude/skills/", "/skills/longhand/")

FILE_HINT = (
    "Fix the flagged text in the file. A dash that is data in code, or part of a "
    "verbatim quote of someone else's words, can stay: say so and move on."
)
SEND_HINT = (
    "Nothing was sent. Rewrite the flagged text and try again. If every flagged "
    "item has to stay (someone else's words quoted verbatim, text that was "
    "already there, a name or data), repeat the same call unchanged and it will "
    "go through."
)


class Job:
    """One text to check."""

    def __init__(self, text, what, suffix="", kinds=check.KINDS, ranges=None, sent=False):
        self.text = text
        self.what = what
        self.suffix = suffix
        self.kinds = set(kinds)
        # Offsets Claude just wrote. None means all of it.
        self.ranges = ranges
        # True before a message goes out, False after a file was written.
        self.sent = sent


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for key, item in value.items():
            # What an edit looks for, or what a page holds now, isn't new text.
            if key not in ("target", "context"):
                yield from strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from strings(item)


def patched(text, old, new, hunks, every):
    """Where an edit wrote `new`, going by its patch.

    The patch shows tabs as spaces, so its columns don't fit the file. Putting
    the old words back at the right place gives the patch's old lines, though,
    and at a wrong place it doesn't.
    """
    added, removed = set(), []
    for hunk in hunks:
        number = hunk["newStart"]
        for line in hunk["lines"]:
            if line.startswith("+"):
                added.add(number)
            if line[:1] in ("+", " "):
                number += 1
        removed.append((hunk["oldStart"] - 1, [
            line[1:].strip() for line in hunk["lines"] if line[:1] in ("-", " ")]))

    ranges = []
    number, seen = 1, 0
    for match in re.finditer(re.escape(new), text):
        at = match.start()
        number += text.count("\n", seen, at)
        seen = at
        if not added & set(range(number, number + new.count("\n") + 1)):
            continue
        if not every:
            before = (text[:at] + old + text[match.end():]).split("\n")
            if any([line.strip() for line in before[start:start + len(lines)]] != lines
                   for start, lines in removed):
                continue
        ranges.append(match.span())
    return ranges


def written(text, args, response):
    """Return the (start, stop) offsets in `text`, the edited file, that an edit
    wrote. Empty when the hook's data doesn't show where that was.

    The new words can be elsewhere in the file too, even on the same line, so
    this works from where the old ones were.
    """
    response = response if isinstance(response, dict) else {}
    old = response.get("oldString") or args.get("old_string")
    new = response.get("newString") or args.get("new_string")
    original = response.get("originalFile")
    if not old:
        return []
    if not isinstance(original, str):
        # It is null in many results.
        return patched(text, old, new, response.get("structuredPatch") or [],
                       args.get("replace_all"))
    ranges = []
    shift, at = 0, original.find(old)
    while at != -1:
        if text.startswith(new, at + shift):
            ranges.append((at + shift, at + shift + len(new)))
        shift += len(new) - len(old)
        at = original.find(old, at + len(old))
        if not args.get("replace_all"):
            break
    return ranges


def edited(path, args, response):
    """Return (text, ranges) for an edit.

    The edit has already happened, so the file on disk shows what the new words
    are part of: a comment, a string, a code fence.
    """
    new = args["new_string"]
    try:
        text = Path(path).read_text(encoding="utf-8")
    except (OSError, ValueError):
        return new, None
    ranges = written(text, args, response)
    if not ranges:
        ranges = [(m.start(), m.end()) for m in re.finditer(re.escape(new), text)]
    return (text, ranges) if ranges else (new, None)


def file_job(tool, args, response):
    path = args.get("file_path") or ""
    posix = Path(path).as_posix()
    if SKIP_DIRS & set(Path(path).parts) or any(part in posix for part in SKIP_PATHS):
        return None
    ranges = None
    if tool == "Write":
        text = args.get("content") or ""
    else:
        text = args.get("new_string") or ""
        if text:
            text, ranges = edited(path, args, response)
    return typed_job(path, text, ranges)


def typed_job(path, text, ranges=None):
    """The job for a file's text, by the kind of file it is."""
    suffix = Path(path).suffix.lower()
    name = Path(path).name.lower()
    if name in PROSE_NAMES or (suffix in PROSE and name not in CODE_NAMED_TXT):
        return Job(text, path, suffix, ranges=ranges)
    if suffix in TEMPLATES:
        return Job(text, path, suffix, {"dashes"}, ranges)
    text = comments(text, path)
    return Job(text, "the comments in " + path, ranges=ranges) if text else None


def job_for(tool, args, response):
    if tool in ("Write", "Edit"):
        return file_job(tool, args, response)
    if tool == "Bash":
        # hooks.json filters with `if`, but Claude Code runs the hook anyway
        # when it can't parse a command, such as one with a long heredoc.
        text = sent_text(args.get("command") or "")
        return Job(text, "the commit message or GitHub text in this command", sent=True)
    if tool.startswith("mcp__"):
        if tool.endswith("Google_Drive__create_file"):
            # The title can be a file name. It can also be "Design notes v1.2" or
            # "Review of app.py", so an ending that isn't known, or one that
            # means code after a title with spaces, means a document.
            title = str(args.get("title") or "")
            suffix = Path(title).suffix.lower()
            if suffix in DATA or title.lower() in CODE_NAMED_TXT:
                return None
            job = None
            if suffix in PROSE or not re.search(r"\s", title.strip()):
                job = typed_job(title, str(args.get("textContent") or ""))
            if job:
                job.sent = True
                return job
        return Job("\n".join(strings(args)), "the text in this %s call" % tool, sent=True)
    return None


def findings(job):
    starts = [0]
    for line in job.text.split("\n"):
        starts.append(starts[-1] + len(line) + 1)
    for number, col, severity, kind, detail, size in check.scan(job.text, job.suffix, job.kinds):
        at = starts[number - 1] + col - 1
        if job.ranges is None or any(
                at < stop and start < at + size for start, stop in job.ranges):
            yield severity, "line %d:%d: %s %s: %s" % (number, col, severity, kind, detail)


def may_pass(data, mark):
    """True when this session's transcript shows the same text was held back
    once. The second try is Claude saying the text has to stay as it is.

    Also true with no transcript (sessions can be told not to save one). A
    second try would look like a first, and the text could never get through.
    """
    path = data.get("transcript_path")
    if not path or not Path(path).expanduser().exists():
        return True
    paths = [Path(path).expanduser()]
    if data.get("agent_id"):
        # A subagent's calls are in its own transcript, next to the session's.
        name = "agent-%s.jsonl" % str(data["agent_id"]).replace("agent-", "", 1)
        paths.append(paths[0].with_suffix("") / "subagents" / name)
    for path in paths:
        try:
            with open(str(path), "rb") as lines:
                if any(mark.encode("ascii") in line for line in lines):
                    return True
        except OSError:
            continue
    return False


def main():
    data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    args = data.get("tool_input")
    if not isinstance(args, dict):
        return 0
    job = job_for(data.get("tool_name") or "", args, data.get("tool_response"))
    if job is None or not job.text:
        return 0
    if os.environ.get("LONGHAND_DASHES") == "allow":
        job.kinds.discard("dashes")
    found = list(findings(job))
    if not any(severity == "FAIL" for severity, _ in found):
        return 0
    found.sort(key=lambda item: item[0] != "FAIL")
    lines = ["Longhand's check failed for %s." % job.what, FILE_HINT]
    if job.sent:
        mark = "longhand-check-" + hashlib.sha256(job.text.encode("utf-8")).hexdigest()[:12]
        if may_pass(data, mark):
            return 0
        lines = [lines[0] + " (%s)" % mark, SEND_HINT]
    lines += [line for _, line in found[:MOST_FINDINGS]]
    if len(found) > MOST_FINDINGS:
        lines.append("and %d more" % (len(found) - MOST_FINDINGS))
    output = "\n".join(lines).encode("utf-8", "replace")
    sys.stdout.buffer.write(output[:MOST_BYTES].decode("utf-8", "ignore").encode("utf-8"))
    sys.stdout.flush()
    return FOUND


if __name__ == "__main__":
    sys.exit(main())
