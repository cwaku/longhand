"""Pull the commit message or GitHub text out of a shell command.

Only that text is checked. The rest of the command can hold a dash for good
reasons: a file name, a search pattern, the sed call that removes dashes.

This is not a full shell parser. A command it can't follow raises ValueError or
gives no text, and either way the command goes ahead.
"""

import re
import shlex

HEREDOC = re.compile(r"(?<!<)<<-?[ \t]*(['\"]?)(\w+)\1")
# Private-use characters stand in for a heredoc's body while the line is split.
SLOT = re.compile("(\\d+)")
# Quoted text is matched first, so a "#" inside it is kept.
SHELL_COMMENT = re.compile(
    r"""('[^']*'|"(?:\\[\s\S]|[^"\\])*"|\\[\s\S])|(?:(?<=[\s;&|(])|(?<![\s\S]))\#[^\n]*""")
OPERATORS = ";&|()\n"
LEADS = {"!", "{", "then", "do", "else", "time", "command", "env", "sudo"}

GIT_VALUE_OPTIONS = {"-C", "-c", "--git-dir", "--work-tree", "--namespace"}
GH_REPO = {"-R", "--repo"}
GH_FIELDS = {"-f", "-F", "--field", "--raw-field"}
GH_WRITES = {"create", "new", "edit", "comment", "review", "close", "reopen", "merge",
             "revert"}
GH_TEXT = {"-t", "--title", "-b", "--body", "-n", "--notes", "--subject"}
# In `gh pr review` these two take no value.
GH_COMMENT = {"-c", "--comment"}


def pull_heredocs(command):
    """Return (command with each heredoc replaced by a slot, the bodies)."""
    lines = command.split("\n")
    last_seen = {line.strip(): number for number, line in enumerate(lines)}
    out, bodies = [], []
    number = 0
    while number < len(lines):
        line = lines[number]
        number += 1
        for match in list(HEREDOC.finditer(line)):
            word = match.group(2)
            if last_seen.get(word, -1) < number:
                continue
            start = number
            while lines[number].strip() != word:
                number += 1
            line = line.replace(match.group(0), " %d " % len(bodies), 1)
            bodies.append("\n".join(lines[start:number]))
            number += 1
        out.append(line)
    return "\n".join(out), bodies


def simple_commands(command):
    """Yield the words of each simple command in a command line."""
    command = SHELL_COMMENT.sub(lambda m: m.group(1) or "", command.replace("\\\n", " "))
    lexer = shlex.shlex(command, posix=True, punctuation_chars=OPERATORS)
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    lexer.commenters = ""
    words = []
    for word in lexer:
        if word and not word.strip(OPERATORS):
            yield words
            words = []
        else:
            words.append(word)
    yield words


def skip_options(words, with_value):
    while words and words[0].startswith("-"):
        words = words[2:] if words[0] in with_value else words[1:]
    return words


def option_texts(words, names, attached):
    """Yield the values given to the options in `names`."""
    words = iter(words)
    for word in words:
        if word == "--":
            return
        if word in names or re.match(attached + r"$", word):
            yield next(words, "")
        elif word.startswith("--") and "=" in word and word.split("=", 1)[0] in names:
            yield word.split("=", 1)[1]
        elif re.match(attached, word):
            yield re.sub(attached, "", word, count=1)
        elif SLOT.fullmatch(word):
            # A heredoc fed to the command itself, as in `git commit -F - <<EOF`.
            yield word


def texts(words):
    while words and (words[0] in LEADS or re.match(r"\w+=", words[0])):
        words = words[1:]
    if not words:
        return
    if words[0] == "git":
        words = skip_options(words[1:], GIT_VALUE_OPTIONS)
        if words and words[0] == "commit":
            yield from option_texts(words[1:], {"-m", "--message"}, r"-[aesqvnS]*m")
    elif words[0] == "gh":
        words = skip_options(words[1:], GH_REPO)
        if words and words[0] == "api":
            for field in option_texts(words[1:], GH_FIELDS, r"-[fF](?=[^-])"):
                if field.startswith(("body=", "title=")):
                    yield field.split("=", 1)[1]
            return
        if not words or words[0] not in ("pr", "issue", "release"):
            return
        words = skip_options(words[1:], GH_REPO)
        if words and words[0] in GH_WRITES:
            names = GH_TEXT if words[0] == "review" else GH_TEXT | GH_COMMENT
            yield from option_texts(words[1:], names, r"-[tbn](?=[^-])")


def sent_text(command):
    """The text a command commits or posts to GitHub, or ""."""
    if not re.search(r"\b(?:git|gh)\b", command):
        return ""
    command, bodies = pull_heredocs(command)
    found = [text for words in simple_commands(command) for text in texts(words)]
    return SLOT.sub(lambda m: "\n" + bodies[int(m.group(1))] + "\n", "\n".join(found))
