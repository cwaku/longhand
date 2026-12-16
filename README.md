<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/banner-dark.png">
  <img alt="Longhand: a Claude Code plugin that makes Claude write like a person, from the first word" src="docs/banner-light.png" width="100%">
</picture>
</p>

<p align="center">
  <a href="https://github.com/cwaku/longhand/actions/workflows/tests.yml"><img alt="tests" src="https://img.shields.io/github/actions/workflow/status/cwaku/longhand/tests.yml?branch=main&label=tests&labelColor=1d2f5c"></a>
  <a href="https://github.com/cwaku/longhand/releases/latest"><img alt="latest release" src="https://img.shields.io/github/v/release/cwaku/longhand?label=release&labelColor=1d2f5c&color=c8372b"></a>
  <a href="plugin/skills/longhand/references/patterns.md"><img alt="more than 30 patterns" src="https://img.shields.io/badge/patterns-30%2B-c8372b?labelColor=1d2f5c"></a>
  <a href="#changing-the-rules"><img alt="0 em dashes" src="https://img.shields.io/badge/em_dashes-0-c8372b?labelColor=1d2f5c"></a>
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-c8372b?labelColor=1d2f5c"></a>
</p>

<p align="center">
  <a href="#install"><img alt="Install in Claude Code" src="https://img.shields.io/badge/install_in-Claude_Code-c8372b?style=for-the-badge&logo=claude&logoColor=white&labelColor=1d2f5c"></a>
  <a href="https://github.com/cwaku/longhand/releases/latest"><img alt="Download for claude.ai" src="https://img.shields.io/badge/download_for-claude.ai-c8372b?style=for-the-badge&logo=claude&logoColor=white&labelColor=1d2f5c"></a>
</p>

<p align="center">
  <b><a href="#what-changes">What changes</a></b> ·
  <b><a href="#what-the-hooks-do">Hooks</a></b> ·
  <b><a href="#changing-the-rules">Change the rules</a></b> ·
  <b><a href="#the-checker-on-its-own">Checker</a></b> ·
  <b><a href="#limits">Limits</a></b> ·
  <b><a href="#where-the-rules-come-from">Sources</a></b>
</p>

---

Longhand is a writing skill for Claude. It's for people who read a lot of what Claude writes, or send it to others, and are tired of it sounding like AI. It does three jobs:

- It sets how Claude writes everything: replies, docs, commit messages, email, code comments.
- It fixes a draft that reads as AI-written, and leaves a draft you wrote yourself mostly alone.
- It judges whether a text was written by a model, and says how sure it is.

Longhand works before the first sentence. The signs of AI writing are in the order of the points and the shape of the paragraphs, and swapping words in a finished draft doesn't remove those.

## What changes

| Claude's default | With the rule applied |
|---|---|
| We turned on the cache. The result? Latency dropped by a third. | We turned on the cache and latency dropped by a third. |
| Additionally, the refactor plays a pivotal role in enhancing the robustness of the billing landscape. | The refactor also makes billing harder to break. |
| The team added integration tests, ensuring reliability and highlighting their commitment to quality. | The team added integration tests. |
| Great question! The deploy failed because the migration timed out. I hope this helps! | The deploy failed because the migration timed out. |

These come from the [pattern catalog](plugin/skills/longhand/references/patterns.md), which has more than 30 patterns, most with a before and an after.

## Install

In Claude Code:

```
/plugin marketplace add cwaku/longhand
/plugin install longhand@longhand
```

Start a new session and it's on. The hooks need bash and python3 (3.8 or newer). Without python3 they do nothing, and you still have the skill.

For claude.ai, download `longhand.skill` from the [latest release](https://github.com/cwaku/longhand/releases/latest) and upload it as a skill. You get the skill without the hooks. To apply the voice to every reply there, paste the block from [always-on.md](plugin/skills/longhand/references/always-on.md) into your profile preferences.

## Using it

Mostly you don't. The plugin loads the rules into each session, and Claude writes by them. You can also ask:

> Humanize this cover letter.

> Does this look AI-written?

> Is the longhand skill current?

## What the hooks do

A skill's text loads only when Claude decides to open it, and in the author's sessions subagents mostly didn't. So the plugin has two hooks.

**Load.** At the start of a session, after `/clear`, after a compaction and when a subagent starts, it puts the skill's text in the context. That's about 19KB each time. A resumed session gets it only if it doesn't have it yet. Four kinds of agent are skipped, because they only search, fetch pages or change one setting: `Explore`, `web-fetch`, `claude-code-guide` and `statusline-setup`.

**Check.** It looks at what Claude writes to files, commit messages, `gh` pull requests, issues and releases, and some claude.ai connectors (Gmail, Google Drive, Claude Docs, Jira and Confluence). If it finds a dash, leftover chatbot markup or a placeholder like `[Your Name]`, it tells Claude what and where.

- A commit or message is held back before it goes out. Some text has to stay as it is, like a quote from a customer, so the same call goes through if Claude repeats it unchanged. The hook finds the first try in the session's transcript. With transcripts turned off it holds nothing back.
- A file is already written by then, so Claude goes back and fixes it.
- In source code it reads only comments and docstrings. In templates (JSX, Vue, ERB and the like) it looks for dashes in the whole file, strings included, because it can't tell the copy from the code.
- It doesn't see text that a commit takes from a file (`git commit -F notes.txt`).

The check runs on your machine and sends nothing anywhere. If it breaks, it gets out of the way and the tool call goes ahead.

## Changing the rules

The strictest rule is no em dashes and no en dashes, anywhere. You may not want that one. These environment variables change what the plugin does:

| Variable | Effect |
|---|---|
| `LONGHAND_DASHES=allow` | Dashes are fine. Everything else stays. |
| `LONGHAND_CHECK=off` | The hook checks nothing. Claude can still run `check.py` on a file itself. |
| `LONGHAND_INJECT=off` | The skill isn't loaded into sessions. Claude can still open it. If you also allow dashes, say so in your `CLAUDE.md`, because this is how Claude hears about it. |

Set them in `~/.claude/settings.json`:

```json
{
  "env": { "LONGHAND_DASHES": "allow" }
}
```

To change the rules themselves, fork the repo, edit the House rules section of [SKILL.md](plugin/skills/longhand/SKILL.md), and install from your fork.

Samples of your own writing steer the voice better than any rule. Put four or five in a file and name it in your `CLAUDE.md` as your writing samples.

## The checker on its own

`check.py` is a plain script with no dependencies. It reads text, Markdown, HTML, source code and Office files, and PDFs if you have `pdftotext`.

```bash
python3 plugin/skills/longhand/scripts/check.py draft.md
```

It exits 1 when it finds a dash, leftover markup or a placeholder, so it works in CI or a pre-commit hook. Softer signs like "Great question" are warnings, and fail only with `--strict`.

## Limits

- It was built from English text. The word lists don't carry over to other languages.
- The checker finds characters, markup and set phrases. It can't judge voice.
- Style is never proof of who wrote something. When you ask, Longhand gives you the signs and a confidence level. Only leftover machine markup comes close to proof. Please don't accuse anyone on style alone.
- It isn't built to beat AI detectors, and it hasn't been tested against them.
- The hooks are tested on Linux and macOS. They haven't been tried on Windows.

## Where the rules come from

Longhand started from [blader/humanizer](https://github.com/blader/humanizer) by Siqi Chen (MIT), and still takes ideas from it. The other main source is Wikipedia's [Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing), kept by WikiProject AI Cleanup. Three examples in the catalog are adapted from that page and stay under its license, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The catalog names them.

The advice on sentence length, word choice and structure comes from studies that compared human and model writing. [maintenance.md](plugin/skills/longhand/references/maintenance.md) lists them, says which ones are preprints, and records when each source was last checked.

## Contributing

Bug reports, new patterns and fixes are welcome. [CONTRIBUTING.md](CONTRIBUTING.md) says what a pattern needs. [CHANGELOG.md](CHANGELOG.md) lists what each version changed.

## License

[MIT](LICENSE). The three examples adapted from Wikipedia stay under CC BY-SA 4.0.

---

<p align="center">
  <b><a href="#install">Install</a></b> ·
  <b><a href="plugin/skills/longhand/references/patterns.md">Pattern catalog</a></b> ·
  <b><a href="CHANGELOG.md">Changelog</a></b> ·
  <b><a href="CONTRIBUTING.md">Contributing</a></b> ·
  <b><a href="SECURITY.md">Security</a></b>
</p>

<p align="center">
  <a href="https://github.com/cwaku/longhand"><img alt="Star Longhand on GitHub" src="https://img.shields.io/badge/star-Longhand-c8372b?logo=github&logoColor=white&labelColor=1d2f5c"></a>
  <a href="https://github.com/cwaku"><img alt="Follow @cwaku on GitHub" src="https://img.shields.io/badge/follow-%40cwaku-c8372b?logo=github&logoColor=white&labelColor=1d2f5c"></a>
  <a href="https://www.linkedin.com/in/rickymormor/"><img alt="Connect with Ricky Mormor on LinkedIn" src="https://img.shields.io/badge/connect-LinkedIn-c8372b?logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCI%2BPHBhdGggZmlsbD0iI2ZmZiIgZmlsbC1ydWxlPSJldmVub2RkIiBkPSJNMiAwaDIwYTIgMiAwIDAgMSAyIDJ2MjBhMiAyIDAgMCAxLTIgMkgyYTIgMiAwIDAgMS0yLTJWMmEyIDIgMCAwIDEgMi0yek00IDl2MTFoMy41Vjl6TTUuNzUgMy42YTIgMiAwIDEgMCAwIDQuMSAyIDIgMCAwIDAgMC00LjF6TTkuNSA5djExSDEzdi01LjVjMC0zIDMuNS0zIDMuNSAwVjIwSDIwdi02LjVjMC01LTUtNS41LTctM1Y5eiIvPjwvc3ZnPg%3D%3D&labelColor=1d2f5c"></a>
</p>

<p align="center">
  <sub>Made by <a href="https://github.com/cwaku">@cwaku</a>, who also makes <a href="https://github.com/cwaku/belay">Belay</a>, a Claude Code plugin for long sessions and subagents.</sub>
</p>

<p align="center">
  <sub>Unofficial. Not affiliated with or endorsed by Anthropic.</sub>
</p>
