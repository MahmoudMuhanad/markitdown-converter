# MarkItDown Converter skill

An agent skill for converting local files to Markdown with [Microsoft MarkItDown](https://github.com/microsoft/markitdown).

## Contents

- `SKILL.md` — skill metadata, operating instructions, safety guidance, and usage examples.
- `scripts/convert_to_markdown.py` — optional batch-conversion helper for folders.
- `references/format-notes.md` — formats, optional dependencies, and caveats.

## Install in a shared Agent Skills directory

Extract this folder as:

```text
~/.agents/skills/markitdown-converter/
```

On Windows, the corresponding path is usually:

```text
%USERPROFILE%\.agents\skills\markitdown-converter\
```

This layout is intended for agents that discover skills from the shared `.agents/skills` directory, such as supported Pi/OpenCode configurations. If your agent uses a different skills directory, place the complete folder there.

## Dependency

MarkItDown is a separate Python package. **The skill checks for the CLI before converting anything.** If MarkItDown is missing, the agent must stop, tell you to install it, and provide the command below. It must not silently install packages unless you explicitly ask it to do so.

Windows PowerShell:

```powershell
py -3 -m pip install "markitdown[all]"
```

Linux/macOS: use a virtual environment and install with `python -m pip install 'markitdown[all]'`. See `SKILL.md` for the complete instructions.
