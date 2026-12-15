# Changelog

## 4.2.0

First public release. The skill was private before this, under another name, and keeps its version number.

- The plugin loads the skill into every session and subagent, and checks what Claude writes. Three environment variables switch those off or allow dashes.
- The skill no longer lists `allowed-tools`, so it grants no tool permissions of its own.
- Voice samples now live in your own file, outside the plugin.

Changes to the writing rules since 4.1.0:

- From Wikipedia: a mid-2026 form of the disclaimer (a caution about how to read a claim), sources narrated where the fact should be, "has shaped discussions about", a vocabulary entry for mid-2026 models (recorded with the guide's own warning that it is unreliably sourced), more markup artifacts (Gemini `<mark>` tags, more forms of the writing block, more placeholder shapes), and a dated list of signs the guide now treats as historical. Dash overuse, brochure tone, section summaries and elegant variation are on that list.
- From upstream 4.0.0 to 5.0.0: a list of what an edit must not change, a check of the rewrite itself for new staging, a lighter hand on informal text, "the part" as a stand-in, the stretched event, the staged scene, paragraphs that repeat the same moves, and Keep examples for a real correction and a real request.
- `scripts/check.py` now finds the writing block without its colons, numbered `INSERT_` tokens and partial placeholder dates. It does not look for `<mark>` tags, which are ordinary in HTML. It skips code in Markdown and HTML for every check, reads text typed straight into spreadsheet cells, and no longer flags ordinary names like `INSERT_BATCH_SIZE`.
- No house rule changed, and `always-on.md` did not change, so the block pasted into profile preferences or CLAUDE.md needs no update.

## 4.1.0

Not published.

- Two more questions before writing: what are the facts, and what shape does this piece need.
- New habits and catalog entries: stock sections, lessons in place of events, balance in place of a position, teaching the expert, the drumroll, promised payoffs, coined labels.
- Every habit in SKILL.md now names what to do in its place, and the long word lists moved to the catalog. Studies of "do not mention X" instructions found they can raise the odds of X. Those studies tested topics and single tokens, not style words, so this is a precaution and not a proven fix.
- The editing procedure now separates machine-sounding drafts (rewrite from the point) from the person's own drafts (lightest touch).
- "Repeat the right word" and the short-sentence rule gained evidence. The punctuation rule gained a limit.
