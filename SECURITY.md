# Security

Report a problem privately through GitHub: open the [Security tab](https://github.com/cwaku/longhand/security) of this repo and choose "Report a vulnerability". Please don't open a public issue for it.

Say what the problem is, how to reproduce it, and which version you saw it in (the `version` field in `plugin/.claude-plugin/plugin.json`). Fixes go into the latest version.

The hooks in `plugin/hooks/` matter most. They run on your machine with your permissions, print text into the model's context, and read what Claude is about to write or send. They also search the session's own transcript file, to see whether the skill is already loaded or a message was already held back once. They make no network calls and write no files.

Examples of a real problem: a way to make a hook run text it was only meant to check, or a change to the skill that slips instructions into the model's context that have nothing to do with writing.
