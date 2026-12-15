# Contributing to Longhand

Bug reports, new patterns and fixes are welcome.

## Suggesting a pattern

Open an issue or a pull request with:

- the pattern, and two or three real examples of it in model output, with the model's name if you know it
- why a careful human writer wouldn't do the same thing on purpose
- a source, if someone has measured it. If nobody has, say so. The catalog marks those entries as weak

A new entry in `references/patterns.md` needs a before and an after. The after uses only facts that are in the before. Don't copy text from Wikipedia or another project without saying where it came from.

The house rules in `SKILL.md` are the maintainer's choices. A pull request that changes one will likely be declined. Fork the repo if you want different ones.

## Reporting a bug

Say what you expected, what happened, and the exact steps. Include your Claude Code version (`claude --version`), your OS, and `python3 --version`. If the check flagged something it shouldn't have, include the smallest text that shows it, and leave out anything private.

For a security problem, see [SECURITY.md](SECURITY.md).

## Setting up

There's nothing to install. The tests use only the Python standard library.

```bash
git clone https://github.com/cwaku/longhand.git
cd longhand
python3 -m unittest discover -s tests
```

To try a change in a real session without installing it:

```bash
claude --plugin-dir ./plugin
```

## Rules for the code

- A hook must never block a tool by breaking. `run-hook.sh` returns 2 only when a finished check found something, and 0 for everything else.
- Python is standard library only and runs on 3.8. `run-hook.sh` runs on bash 3.2, which is what macOS ships.
- One hook's output stays under 10,000 bytes, because Claude Code cuts longer output to a preview. If `SKILL.md` outgrows its three parts, a test fails until you add another `inject` entry to both events in `hooks.json`.
- `SKILL.md` is loaded into every session, so every line costs everyone tokens. Put detail in `references/`.
- `SKILL.md` and `references/` follow the skill's own dash rule. A test checks it.

## Pull requests

1. Branch from `main`. One change per pull request.
2. Add or update tests and run them.
3. If the change alters the skill or the hooks, bump the version and add a `CHANGELOG.md` entry. The version is in `plugin/.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, the front matter of `SKILL.md` and the sync record in `references/maintenance.md`. A test checks that they agree.
4. Say what changed and why, how you tested it, and what you didn't test.

CI runs the tests on Linux and macOS and has to pass before a merge.

## Releasing

For the maintainer, after the version bump is on `main`:

```bash
python3 scripts/package.py
gh release create v4.2.0 dist/longhand.skill --title 4.2.0 --notes "..."
```

`docs/banner/render.sh` rebuilds the banner images and the plugin icon.

## License

Longhand is under the [MIT license](LICENSE). By sending a pull request you agree that your contribution is released under it.
