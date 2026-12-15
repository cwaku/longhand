"""Keep only the comments and docstrings of a source file.

Everything else is blanked with spaces, so a line and column in the result
point at the same place in the file. The house rules allow a dash inside code,
so the hook must not hand string literals and regexes to the checker.

The languages are matched with one pattern each, strings before comments, so a
comment marker inside a string is skipped. Where that guess is wrong it should
miss a comment and not flag code.
"""

import io
import re
import tokenize
from pathlib import Path

HASH = {
    ".rb", ".sh", ".bash", ".zsh", ".fish", ".yml", ".yaml", ".toml",
    ".tf", ".hcl", ".nix", ".conf", ".r", ".pl", ".ps1",
}
SHELL = {".sh", ".bash", ".zsh"}
HASH_NAMES = {"dockerfile", "makefile", "justfile", ".gitignore", ".env.example"}
ELIXIR = {".ex", ".exs"}
SLASH = {
    ".js", ".mjs", ".cjs", ".ts", ".go", ".rs", ".java", ".kt", ".kts",
    ".swift", ".c", ".h", ".cc", ".cpp", ".hpp", ".cs", ".php", ".css",
    ".scss", ".less", ".dart", ".scala", ".qml", ".zig", ".proto",
}
SCRIPT = {".js", ".mjs", ".cjs", ".ts"}
STYLE = {".css", ".scss", ".less"}

TRIPLE = r'"""(?:\\[\s\S]|[^\\])*?"""|' + r"'''(?:\\[\s\S]|[^\\])*?'''|"
# One line at most, so a lone apostrophe can't swallow the rest of the file.
QUOTED = r'"(?:\\.|[^"\\\n])*"|' + r"'(?:\\.|[^'\\\n])*'|"
SHELL_QUOTED = r"""\\.|"(?:\\[\s\S]|[^"\\])*"|'[^']*'|"""
# A heredoc, if its closing word is there. Only a shell allows a space before the
# word: in Ruby, "class << self" is not one. PHP writes three "<", which in a
# shell is something else, and can have code after the closing word.
HEREDOC = (r"""%s(?P<q>["']?)(?P<word>[A-Za-z_]\w*)(?P=q)[^\n]*\n"""
           r"""(?:[^\n]*\n)*?[ \t]*(?P=word)%s|""")
SHELL_HEREDOC = HEREDOC % (r"(?<!<)<<-?[ \t]*", r"[ \t\r]*$")
HASH_HEREDOC = HEREDOC % (r"(?<!<)<<[-~]?", r"[ \t\r]*$")
PHP_HEREDOC = HEREDOC % (r"<<<[ \t]*", r"\b")
# No escapes in these: a backslash is a backslash.
GO_RAW = r"`[^`]*`|"
LUA_LONG = r"(?<!--)\[(?P<level>=*)\[[\s\S]*?\](?P=level)\]|"
RUST_RAW = r"""\br(?P<hashes>\#*)"[\s\S]*?"(?P=hashes)|"""
# Rust strings can span lines, and a lone apostrophe is a lifetime.
RUST_QUOTED = r""""(?:\\[\s\S]|[^"\\])*"|'(?:\\[^'\n]+|[^'\\\n])'|'\\''|"""
# "#{" is Ruby and Elixir interpolation.
HASH_COMMENT = r"(?P<comment>(?:(?<=\s)|(?<![\s\S]))\#(?![!{])[^\n]*)"
# A regex literal can hold "//" or "/*". One can start where a value can.
REGEX = (r"(?:(?<=[(,=:\[!&|?{};>])[ \t]*|\breturn[ \t]+|^[ \t]*)"
         r"/(?![*/])(?:\\.|\[(?:\\.|[^\]\\\n])*\]|[^/\\\[\n])+/[a-z]*|")
CSS_URL = r"\burl\([^)\n]*\)|"
# A YAML "key: |" or "key: >" and the indented text under it.
YAML_BLOCK = (r"(?<=[ \t])[|>][-+\d]*(?:[ \t]+\#[^\n]*)?[ \t\r]*\n(?:[ \t\r]*\n)*"
              r"(?P<indent>[ \t]+)\S[^\n]*"
              r"(?:\n(?P=indent)[^\n]*|\n[ \t\r]*(?=\n|\Z))*|")
# These can span lines. An apostrophe inside a word doesn't open one.
YAML_QUOTED = (r"(?:(?<=[:,?\-\[{])[ \t]*|^[ \t]*)"
               r"""(?:"(?:\\[\s\S]|[^"\\])*"|'(?:''|[^'])*')|""")
CPP_RAW = r'''R"(?P<raw>[^()\\\s]{0,16})\([\s\S]*?\)(?P=raw)"|'''
# Not after a colon: that is a URL.
SLASH_COMMENT = r"(?P<comment>/\*[\s\S]*?(?:\*/|\Z)|(?<!:)//[^\n]*)"
# Template strings nest, so these only mark where one can open or close.
SCRIPT_BRACES = r"(?P<tick>`)|(?P<open>\{)|(?P<close>\})|"
TEMPLATE_TEXT = re.compile(r"(?:[^`\\$]+|\\[\s\S]|\$(?!\{)|\\\Z)*")
ELIXIR_DOC = r'@\w*doc\s+(?:~[sS])?"""(?P<doc>[\s\S]*?)(?:"""|\Z)|'


def compiled(*parts):
    return re.compile("".join(parts), re.M)


def pattern_for(path):
    suffix = path.suffix.lower()
    if suffix in ELIXIR:
        return compiled(ELIXIR_DOC, TRIPLE, QUOTED, HASH_COMMENT)
    if suffix in (".yml", ".yaml"):
        return compiled(YAML_BLOCK, YAML_QUOTED, QUOTED, HASH_COMMENT)
    if suffix in SHELL:
        return compiled(SHELL_HEREDOC, SHELL_QUOTED, HASH_COMMENT)
    if suffix in HASH or path.name.lower() in HASH_NAMES:
        return compiled(HASH_HEREDOC, TRIPLE, QUOTED, HASH_COMMENT)
    if suffix in SCRIPT:
        return compiled(QUOTED, REGEX, SCRIPT_BRACES, SLASH_COMMENT)
    if suffix in (".h", ".cc", ".cpp", ".hpp"):
        return compiled(CPP_RAW, QUOTED, SLASH_COMMENT)
    if suffix == ".rs":
        return compiled(RUST_RAW, RUST_QUOTED, SLASH_COMMENT)
    if suffix == ".php":
        return compiled(PHP_HEREDOC, QUOTED, SLASH_COMMENT)
    if suffix in STYLE:
        return compiled(QUOTED, CSS_URL, SLASH_COMMENT)
    if suffix in SLASH:
        return compiled(TRIPLE, GO_RAW if suffix == ".go" else "", QUOTED, SLASH_COMMENT)
    if suffix == ".sql":
        return compiled(QUOTED, r"(?P<comment>/\*[\s\S]*?(?:\*/|\Z)|--[^\n]*)")
    if suffix == ".lua":
        return compiled(
            QUOTED, LUA_LONG,
            r"(?P<comment>--\[(?P<equals>=*)\[[\s\S]*?(?:\](?P=equals)\]|\Z)|--[^\n]*)")
    if suffix in (".hs", ".elm"):
        return compiled(QUOTED, r"(?P<comment>\{-[\s\S]*?(?:-\}|\Z)|--[^\n]*)")
    return None


def python_spans(text):
    """Offsets of the comments and docstrings in Python source."""
    starts = [0]
    for line in text.split("\n"):
        starts.append(starts[-1] + len(line) + 1)

    def offset(position):
        return starts[position[0] - 1] + position[1]

    # A docstring is a string that is a whole statement. One that is assigned,
    # passed, returned or has a method called on it is data.
    starts_statement = True
    docstring = None
    try:
        for token in tokenize.generate_tokens(io.StringIO(text).readline):
            if token.type == tokenize.COMMENT:
                if not token.string.startswith("#!"):
                    yield offset(token.start), offset(token.end)
            elif (token.type == tokenize.STRING and starts_statement
                  and token.string[0] not in "bB"):
                docstring = offset(token.start), offset(token.end)
                starts_statement = False
            elif token.type != tokenize.NL:
                if docstring and token.type == tokenize.NEWLINE:
                    yield docstring
                docstring = None
                starts_statement = token.type in (
                    tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT)
    except (tokenize.TokenError, SyntaxError):
        # Half-written or fragment. What was found before the error still counts.
        return


def script_spans(text, pattern):
    """Offsets of the comments in JavaScript or TypeScript."""
    # One entry for each "${" that is open, counting the braces inside it.
    depths = []
    at = 0
    while True:
        match = pattern.search(text, at)
        if match is None:
            return
        at = match.end()
        kind = match.lastgroup
        if kind == "comment":
            yield match.span()
        elif kind == "open" and depths:
            depths[-1] += 1
        elif kind == "close" and depths and depths[-1]:
            depths[-1] -= 1
        elif kind == "tick" or (kind == "close" and depths):
            if kind == "close":
                depths.pop()
            at = TEMPLATE_TEXT.match(text, at).end()
            if text.startswith("${", at):
                depths.append(0)
                at += 1
            at += 1


def comments(text, name):
    """Return `text` with all but its comments blanked, or None for a file type
    this doesn't know."""
    path = Path(name)
    if path.suffix.lower() == ".py":
        # A docstring is yielded after a comment that trails it.
        spans = sorted(python_spans(text))
    else:
        pattern = pattern_for(path)
        if pattern is None:
            return None
        if path.suffix.lower() in SCRIPT:
            spans = list(script_spans(text, pattern))
        else:
            spans = [match.span(group) for match in pattern.finditer(text)
                     for group in ("comment", "doc")
                     if group in pattern.groupindex and match.group(group) is not None]

    out, end = [], 0
    for start, stop in spans:
        out.append(re.sub(r"[^\n]", " ", text[end:start]))
        # The "--" that opens a comment would read as a double hyphen.
        out.append(re.sub(r"\A-+", lambda m: " " * len(m.group(0)), text[start:stop]))
        end = stop
    out.append(re.sub(r"[^\n]", " ", text[end:]))
    return "".join(out)
