#!/usr/bin/env python3
"""Check files against Longhand's hard rules.

Finds em dashes, en dashes and their look-alikes, leftover machine markup,
placeholder text and chatbot residue. It cannot judge voice. Run it as a last
look on a finished file. It is not a substitute for writing well.

Usage:
    python3 check.py FILE_OR_DIR [FILE_OR_DIR ...]
    python3 check.py --only dashes SKILL.md references/*.md
    cat draft.md | python3 check.py -

Exit status:
    0  nothing failed
    1  a dash, artifact or placeholder was found (or a warning, with --strict)
    2  usage or read error

With LONGHAND_DASHES=allow in the environment, dashes are skipped unless --only
asks for them.

Fenced code and inline code are ignored, and so are dashes inside URLs. The house rules
also allow dashes inside verbatim quotations of someone else's text. The
script cannot tell a quotation from your own prose, so check those by eye.
"""

import argparse
import html
import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

# Written as escapes so this file passes its own check.
DASHES = {
    "\u2014": "em dash",
    "\u2013": "en dash",
    "\u2012": "figure dash",
    "\u2015": "horizontal bar",
}

# HTML spellings of the same characters.
DASH_ENTITIES = re.compile(
    r"&(mdash|ndash|#8212|#8211|#x2014|#x2013);", re.IGNORECASE
)
ENTITY_NAMES = {
    "mdash": "em dash", "#8212": "em dash", "#x2014": "em dash",
    "ndash": "en dash", "#8211": "en dash", "#x2013": "en dash",
}

# " -- " between words, used as a stand-in for a dash. A warning, because
# command-line text such as "git checkout -- file" looks the same.
DOUBLE_HYPHEN = re.compile(r"(?<=\w)[ \t]--[ \t](?=\w)")

ARTIFACTS = [
    ("OpenAI citation markup", r"contentReference\[oaicite|oai_citation"),
    ("ChatGPT turn reference", r"(?:\b|cite)turn\d+(?:search|news|image|file|view)\d+"),
    ("attribution JSON", r"attributableIndex"),
    ("Gemini citation", r"\[cite:\s*\d[\d,\s]*\]"),
    ("Gemini span marker", r"\[span_\d+\]\((?:start|end)_span\)"),
    ("Grok markup", r"grok-card|grok_render_citation"),
    ("DeepSeek citation", "\u3010\\d+\u2020[^\u3011\n]*\u3011"),
    ("Perplexity tag", r"\[attached_file:\d+\]|\[web:\d+\]|ppl-ai-file-upload"),
    ("writing block", r":::writing\{|\bwriting\{variant\s*="),
    ("chatbot tracking parameter",
     r"utm_source=(?:chatgpt\.com|openai|copilot\.com)|referrer=grok\.com"),
]

PLACEHOLDERS = [
    ("bracketed placeholder",
     # Not a Markdown link, and not the "[Insert]" key.
     r"\[(?:Your\b|Recipient\b|Company Name\b|(?:Insert|Describe|[Ll]ink to) )"
     r"[^\]\n]{0,80}\](?!\(|\[|: ?http)"),
    # Not every INSERT_ name: INSERT_BATCH_SIZE is an ordinary constant.
    ("template token",
     r"\bINSERT_(?:[A-Z0-9]+_)*(?:URL|HERE|SOURCE)(?:_[A-Z0-9]+)*\b"
     r"|\bPASTE_[A-Z_]+_HERE\b|\bSOURCE_PUBLISHER\b"),
    ("placeholder date", r"\b20\d\d-(?:\d\d|[Xx]{2})-[Xx]{2}\b"),
]

RESIDUE = [
    r"I hope this helps",
    r"Let me know if you",
    r"Would you like me to",
    r"Is there anything else I can",
    r"As an AI language model",
    r"Great question",
    r"Certainly!",
    r"Here's a template for",
    r"Delete this section before",
]

KINDS = ("dashes", "artifacts", "placeholders", "residue")

TEXT_SUFFIXES = {
    ".md", ".markdown", ".mdx", ".txt", ".rst", ".html", ".htm", ".tex",
    ".py", ".js", ".jsx", ".ts", ".tsx", ".rb", ".ex", ".exs", ".go", ".rs",
    ".java", ".kt", ".swift", ".c", ".h", ".cpp", ".cs", ".sql", ".sh",
    ".yml", ".yaml", ".toml", ".csv",
}
MARKDOWN_SUFFIXES = {".md", ".markdown", ".mdx", ".txt", ".rst", ""}
# Indented text is code in these. In a .txt file or a commit message it isn't.
INDENTED_CODE_SUFFIXES = {".md", ".markdown"}
HTML_SUFFIXES = {".html", ".htm"}
OFFICE_SUFFIXES = {".docx", ".pptx", ".xlsx"}


def blank(match):
    """Replace a match with spaces, keeping newlines so positions hold."""
    return re.sub(r"[^\n]", " ", match.group(0))


QUOTE_MARKS = re.compile(r"(?: {0,3}>[ \t]?)*")
LIST_MARK = re.compile(r" *(?:[-*+]|\d{1,9}[.)])(?: +|$)")
HEADING = re.compile(r" {0,3}(?:#{1,6}(?: .*)?|=+|-+)")
FENCE = re.compile(r"\s*(`{3,}(?=[^`]*$)|~{3,})")


def code_lines(lines, indented):
    """Yield True for each line that is in a Markdown code block.

    Follows CommonMark: a closing fence can be longer than the opening one, and
    a fence that is never closed runs to the end of the quote or file it's in.
    """
    fence, quoted = "", False
    after_gap = True
    # The column the text of the current list item starts at.
    column = 0
    for line in lines:
        marks = QUOTE_MARKS.match(line).group(0)
        if fence and quoted and ">" not in marks:
            fence = ""
        if fence:
            rest = (line[len(marks):] if quoted else line).strip()
            if len(rest) >= len(fence) and not rest.strip(fence[0]):
                fence = ""
            after_gap = True
            yield True
            continue
        rest = line[len(marks):].expandtabs(4).rstrip()
        indent = len(rest) - len(rest.lstrip())
        if not rest:
            after_gap = True
            yield False
            continue
        if indented and after_gap and indent >= column + 4:
            yield True
            continue
        item = LIST_MARK.match(rest)
        if item:
            column = item.end()
        elif after_gap:
            column = min(column, indent)
        opening = FENCE.match(rest, item.end() if item else 0)
        if opening:
            fence, quoted = opening.group(1), ">" in marks
        after_gap = bool(HEADING.fullmatch(rest))
        yield bool(opening)


def mask_code(text, suffix):
    """Blank out code, which is not prose."""
    if suffix in MARKDOWN_SUFFIXES:
        lines = text.split("\n")
        text = "\n".join(
            " " * len(line) if code else line
            for line, code in zip(lines, code_lines(lines, suffix in INDENTED_CODE_SUFFIXES)))
        text = re.sub(r"`[^`\n]+`", blank, text)
    if suffix in HTML_SUFFIXES:
        text = re.sub(r"(?is)<(script|style|pre|code)\b.*?(?:</\1\s*>|\Z)", blank, text)
    return text


def mask_urls(text):
    return re.sub(r"https?://[^\s)>\]]+", blank, text)


def office_text(path):
    """Pull readable text out of a docx, pptx or xlsx, one paragraph a line."""
    wanted = {
        ".docx": (r"word/(document|footnotes|endnotes|header\d*|footer\d*)\.xml", "p"),
        ".pptx": (r"ppt/(slides/slide\d+|notesSlides/notesSlide\d+)\.xml", "p"),
        ".xlsx": (r"xl/(sharedStrings|worksheets/[^/]+)\.xml", "si|is|c"),
    }[path.suffix.lower()]
    part_pattern, para_tag = wanted
    # Any namespace prefix, since the writer of the file picks it.
    paragraph_end = re.compile(r"</(?:\w+:)?(?:%s)>" % para_tag)
    cell = re.compile(
        r"(?s)<((?:\w+:)?(?:si|is))(?:\s[^>]*)?(?<!/)>.*?</\1>"
        r"|<((?:\w+:)?c)\s[^>]*\bt=[\"']str[\"'][^>]*(?<!/)>.*?</\2>")
    formula = re.compile(r"(?s)<((?:\w+:)?f)(?:\s[^>]*)?(?<!/)>.*?</\1>")
    lines = []
    with zipfile.ZipFile(path) as archive:
        for name in sorted(archive.namelist()):
            if not re.fullmatch(part_pattern, name):
                continue
            xml = archive.read(name).decode("utf-8", errors="replace")
            if path.suffix.lower() == ".xlsx":
                # A cell's text is in the shared table ("si") or in the sheet:
                # typed in ("is"), or a formula's result (a "c" of type "str").
                # The rest of a sheet is numbers and formulas.
                xml = "".join(match.group(0) for match in cell.finditer(formula.sub("", xml)))
            for para in paragraph_end.split(xml):
                text = html.unescape(re.sub(r"<[^>]+>", "", para)).strip()
                if text:
                    lines.append(text)
    return "\n".join(lines)


def read(path_arg):
    """Return (text, suffix) for a path, or raise OSError / ValueError."""
    if path_arg == "-":
        return sys.stdin.buffer.read().decode("utf-8", "replace"), ""
    path = Path(path_arg)
    suffix = path.suffix.lower()
    if suffix in OFFICE_SUFFIXES:
        return office_text(path), ".office"
    if suffix == ".pdf":
        tool = shutil.which("pdftotext")
        if not tool:
            raise ValueError("cannot read PDF text here; convert it to text first")
        result = subprocess.run(
            [tool, "-layout", str(path), "-"], capture_output=True, text=True
        )
        if result.returncode != 0:
            raise ValueError("pdftotext failed: " + result.stderr.strip())
        return result.stdout, ".pdf"
    return path.read_text(encoding="utf-8", errors="replace"), suffix


def excerpt(line, start, end, label):
    """A short window around a hit, with the hit replaced by its name."""
    left = line[max(0, start - 35):start]
    right = line[end:end + 35]
    for char, name in DASHES.items():
        left = left.replace(char, "[" + name + "]")
        right = right.replace(char, "[" + name + "]")
    return (left + "[" + label.upper() + "]" + right).strip()


def scan(text, suffix, kinds):
    """Yield (line, col, severity, kind, detail, length) for every hit."""
    prose = mask_code(text, suffix)
    raw_lines = text.split("\n")
    # URLs stay in `prose`, because chatbot tracking parameters live in them.
    for number, (unlinked, line) in enumerate(
            zip(mask_urls(prose).split("\n"), prose.split("\n")), start=1):
        raw = raw_lines[number - 1]
        if "dashes" in kinds:
            for col, char in enumerate(unlinked, start=1):
                if char in DASHES:
                    name = DASHES[char]
                    yield number, col, "FAIL", name, excerpt(raw, col - 1, col, name), 1
            # Not only in .html: Markdown, templates and email hold HTML too.
            for m in DASH_ENTITIES.finditer(unlinked):
                name = ENTITY_NAMES[m.group(1).lower()] + " entity"
                yield (number, m.start() + 1, "FAIL", name,
                       excerpt(raw, m.start(), m.end(), name), len(m.group(0)))
            for m in DOUBLE_HYPHEN.finditer(unlinked):
                yield (number, m.start() + 1, "warn", "double hyphen used as a dash",
                       excerpt(raw, m.start(), m.end(), "--"), len(m.group(0)))
        if "artifacts" in kinds:
            for name, pattern in ARTIFACTS:
                for m in re.finditer(pattern, line):
                    yield number, m.start() + 1, "FAIL", name, m.group(0)[:60], len(m.group(0))
        if "placeholders" in kinds:
            for name, pattern in PLACEHOLDERS:
                for m in re.finditer(pattern, line):
                    yield number, m.start() + 1, "FAIL", name, m.group(0)[:60], len(m.group(0))
        if "residue" in kinds:
            for pattern in RESIDUE:
                for m in re.finditer(pattern, line, re.IGNORECASE):
                    yield number, m.start() + 1, "warn", "chat residue", m.group(0), len(m.group(0))


def expand(paths):
    """Turn directories into the text and office files inside them."""
    for path_arg in paths:
        path = Path(path_arg)
        if path_arg != "-" and path.is_dir():
            for child in sorted(path.rglob("*")):
                hidden = any(part.startswith(".") for part in child.relative_to(path).parts)
                known = child.suffix.lower() in TEXT_SUFFIXES | OFFICE_SUFFIXES
                if child.is_file() and known and not hidden:
                    yield str(child)
        else:
            yield path_arg


def main():
    parser = argparse.ArgumentParser(
        description="Check files for dashes, machine markup, placeholders and chat residue."
    )
    parser.add_argument("paths", nargs="+", help="files or folders, or - for stdin")
    parser.add_argument(
        "--only", action="append", metavar="KIND",
        help="limit the check to: " + ", ".join(KINDS) + " (repeat or comma-separate)",
    )
    parser.add_argument("--strict", action="store_true", help="treat warnings as failures")
    parser.add_argument("--quiet", action="store_true", help="print only the summary line")
    args = parser.parse_args()

    # A terminal that isn't UTF-8 must not turn a finding into a crash.
    sys.stdout.reconfigure(errors="backslashreplace")

    kinds = set(KINDS)
    if os.environ.get("LONGHAND_DASHES") == "allow":
        kinds.discard("dashes")
    if args.only:
        kinds = {k.strip() for item in args.only for k in item.split(",") if k.strip()}
        unknown = kinds - set(KINDS)
        if unknown:
            parser.error("unknown kind: " + ", ".join(sorted(unknown)))

    failures = warnings = files = 0
    read_errors = 0
    for path_arg in expand(args.paths):
        try:
            text, suffix = read(path_arg)
        except (OSError, ValueError, zipfile.BadZipFile) as error:
            print("%s: cannot read: %s" % (path_arg, error), file=sys.stderr)
            read_errors += 1
            continue
        files += 1
        where = "paragraph" if suffix == ".office" else "line"
        for number, col, severity, kind, detail, _ in scan(text, suffix, kinds):
            if severity == "FAIL":
                failures += 1
            else:
                warnings += 1
            if not args.quiet:
                print("%s:%s %d:%d: %s %s: %s" % (
                    path_arg, where, number, col, severity, kind, detail))

    print("%d failure(s), %d warning(s) in %d file(s)" % (failures, warnings, files))
    if read_errors:
        return 2
    if failures or (args.strict and warnings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
