"""Print one part of the Longhand skill as context for a session or subagent.

A skill's text loads only when the model decides to open it, and subagents
mostly don't. This puts the rules in front of them from the start.

Usage: inject.py PART < hook_input.json
"""

import json
import os
import re
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent / "skills" / "longhand" / "SKILL.md"

# Claude Code cuts one hook's output to a short preview once it passes about
# 10KB, and the skill is longer than that. So hooks.json runs this once per
# part. The limit leaves room for the note that leads each part.
LIMIT = 8500

# These search, fetch a page or change one setting. What they write goes back
# to the main session and no further.
SKIP_AGENTS = {"Explore", "web-fetch", "statusline-setup", "claude-code-guide"}


def split(text, limit=LIMIT):
    """Cut the skill at its "## " headings into parts of at most `limit`."""
    text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S).strip()
    parts = [""]
    for section in re.split(r"(?m)^(?=## )", text):
        if parts[-1] and len((parts[-1] + section).encode("utf-8")) > limit:
            parts.append("")
        parts[-1] += section
    return [part.strip() for part in parts]


LOADED = "The longhand skill is loaded here by a hook"
ALLOWED = "This user allows dashes (LONGHAND_DASHES=allow)."
NOT_ALLOWED = "This user no longer allows dashes (LONGHAND_DASHES is not set)."


def allows_dashes():
    return os.environ.get("LONGHAND_DASHES") == "allow"


def note(part, total):
    if part > 1:
        return "The longhand skill, part %d of %d, loaded by a hook:\n\n" % (part, total)
    lead = (
        LOADED + ", in %d parts. It applies to "
        "everything you write: replies, reports, code comments, docs, commit "
        "messages, PR text, tickets and email. It is already loaded, so you do "
        "not need to invoke it again. Its folder is %s, which holds the "
        "reference files and scripts/check.py that it names.\n\n"
        % (total, SKILL.parent)
    )
    if allows_dashes():
        lead += (
            ALLOWED + " Ignore the rule against em and en dashes wherever it "
            "appears below. The other rules stand.\n\n"
        )
    return lead + "Part 1 of %d:\n\n" % total


def loaded_before(data):
    """What a resumed or forked session was told before: None when it never got
    the skill, else whether dashes were allowed.

    A compaction loads the skill again, so once it is in the transcript it
    stays in the context.
    """
    if data.get("source") not in ("resume", "fork"):
        return None
    allowed = None
    try:
        with open(os.path.expanduser(data["transcript_path"]), encoding="utf-8",
                  errors="replace") as lines:
            for line in lines:
                if LOADED in line or ALLOWED in line or NOT_ALLOWED in line:
                    allowed = ALLOWED in line
    except (KeyError, OSError):
        return None
    return allowed


def context(part, data):
    before = loaded_before(data)
    if before is None:
        parts = split(SKILL.read_text(encoding="utf-8"))
        if 1 <= part <= len(parts):
            return note(part, len(parts)) + parts[part - 1]
    elif part == 1 and before != allows_dashes():
        return (ALLOWED + " Ignore the longhand skill's rule against them."
                if allows_dashes() else
                NOT_ALLOWED + " The longhand skill's rule against them applies again.")
    return ""


def main():
    part = int(sys.argv[1])
    data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    if data.get("agent_type") in SKIP_AGENTS:
        return
    text = context(part, data)
    if text:
        print(json.dumps({
            "hookSpecificOutput": {
                "hookEventName": data.get("hook_event_name", "SessionStart"),
                "additionalContext": text,
            }
        }))


if __name__ == "__main__":
    main()
