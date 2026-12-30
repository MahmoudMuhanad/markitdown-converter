---
name: markitdown-converter
description: Convert local documents and other supported files into Markdown using Microsoft's MarkItDown Python package. Use when asked to extract, prepare, or batch-convert files such as PDF, DOCX, PPTX, XLSX, HTML, CSV, JSON, XML, images, audio, EPUB, and ZIP into .md files.
---

# MarkItDown file-to-Markdown conversion

Use Microsoft's **MarkItDown** package as the conversion engine. Do not attempt to recreate document parsing manually.

## When to use

Use this skill when the user asks to:
- Convert one or more files to Markdown (`.md`).
- Convert a folder of documents in batch.
- Prepare source documents for an LLM, retrieval pipeline, or text analysis workflow.

Do not use it to create a visually faithful Word/PDF replacement. MarkItDown is intended primarily for extracting useful content and structure for text/LLM workflows.

## Mandatory dependency check — do this before conversion

Before attempting any conversion, check whether the MarkItDown CLI is available in the current environment.

- Windows PowerShell: run `markitdown --help` (or first check with `Get-Command markitdown -ErrorAction SilentlyContinue`).
- Linux/macOS: run `markitdown --help` (or first check with `command -v markitdown`).

If the CLI is not found, check whether the package is installed in the active Python environment with `python -c "import markitdown; print('MarkItDown is installed')"`. On Windows, use `py -3 -c "import markitdown; print('MarkItDown is installed')"` if `python` is unavailable.

- If the CLI works, proceed; no additional import check is needed.
- If the CLI is missing but the Python import succeeds, tell the user the package appears installed but its command is not available in `PATH`. Ask them to activate the environment where it is installed or fix that environment's scripts `PATH`, then retry.
- If both the CLI and Python import are unavailable, **stop and tell the user MarkItDown must be installed before conversion can proceed**. Give the appropriate installation command below and wait for the user to install it or explicitly ask you to install it. Do not silently install packages or attempt conversion without the dependency.

Recommended installation for broad format support:

Windows PowerShell:

```powershell
py -3 -m pip install "markitdown[all]"
```

Linux/macOS (prefer a virtual environment):

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install 'markitdown[all]'
```

After installation, check that `markitdown --help` works. If the package imports successfully but the CLI is not found, the active environment may not be activated or its scripts directory may not be on `PATH`. Ask the user to activate the environment or use its executable directly; do not immediately reinstall the package.

## Workflow

1. **Check the MarkItDown dependency first.** Follow the mandatory dependency check above. If MarkItDown is missing, stop, explain what is missing, provide the install command, and wait. Do not install it without the user's explicit request.
2. **Identify the input and destination.** Resolve the exact local file(s) or folder. If the user specifies an output location or naming scheme, follow it.
3. **Convert without changing the source files.** Use the CLI for a single file and the bundled helper for folders or batches.
4. **Verify the outputs.** Confirm that each expected `.md` file exists and is non-empty. Inspect a sample of the Markdown for headings, tables, and readable text when practical.
5. **Report results.** State the output location, number converted, and any files that failed or produced empty output. Do not claim a file was converted unless the output was verified.

## Single-file conversion

The basic CLI command is:

```bash
markitdown "input.pdf" -o "output.md"
```

You can also redirect standard output:

```bash
markitdown "input.pdf" > "output.md"
```

Prefer `-o` because it makes the destination explicit. Quote paths containing spaces.

### Windows PowerShell installation (only after the user agrees to install)

The simplest installation is:

```powershell
py -3 -m pip install "markitdown[all]"
```

For an isolated project environment instead:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install "markitdown[all]"
```

Then convert:

```powershell
markitdown "C:\path\to\input.pdf" -o "C:\path\to\output.md"
```

If PowerShell cannot find `markitdown` after installation, activate the environment again or invoke the environment's executable directly:

```powershell
.\.venv\Scripts\markitdown.exe "C:\path\to\input.pdf" -o "C:\path\to\output.md"
```

### Linux/macOS installation (only after the user agrees to install)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install 'markitdown[all]'
```

## Folder and batch conversion

Use the helper included with this skill:

```bash
python scripts/convert_to_markdown.py INPUT_FOLDER --output-dir OUTPUT_FOLDER
```

Example in PowerShell:

```powershell
python "$HOME\.agents\skills\markitdown-converter\scripts\convert_to_markdown.py" `
  "C:\Users\user\Documents\Research Papers" `
  --output-dir "C:\Users\user\Documents\Research Papers Markdown"
```

The helper:
- Recursively finds common MarkItDown input formats.
- Preserves the input folder's subfolder structure under the output directory.
- Writes `.md` files and does not modify the originals.
- Skips existing outputs unless `--overwrite` is supplied.
- Reports successes, skips, and conversion failures.

For a single file, the helper writes a sibling `.md` file by default:

```bash
python scripts/convert_to_markdown.py "report.pdf"
```

Useful options:

```text
--output-dir PATH    Destination directory (required for directory input)
--overwrite          Replace existing Markdown outputs
--extensions EXT,... Comma-separated extension allowlist, e.g. pdf,docx,pptx
--timeout SECONDS    Per-file conversion timeout (default: 300)
```

## Optional capabilities

- **Scanned PDFs or text embedded in images:** ordinary conversion may not recover the image text. Use an OCR-enabled workflow only when needed. The MarkItDown OCR plugin uses an LLM vision client; alternatively, Azure Document Intelligence can provide cloud OCR/layout extraction.
- **Image descriptions and audio transcription:** these capabilities may require web-hosted services and credentials. Basic image/audio handling is not equivalent to full OCR or transcription.
- **Audio/video and structured field extraction:** Azure Content Understanding offers additional cloud-based capabilities; it is optional and may incur API charges. Built-in MarkItDown does not provide general video conversion.
- **Third-party plugins:** plugins are disabled by default. Enable them only when required and trusted, using `markitdown --list-plugins` to inspect installed plugins and `--use-plugins` to opt in.

Never enable a plugin, connect an API, upload a document, or incur cloud charges without the user's authorization.

## Accuracy and quality checks

- MarkItDown targets useful Markdown extraction, not pixel-perfect layout reproduction.
- Complex page layouts, merged spreadsheet cells, charts, equations, embedded images, footnotes, and scanned pages may be simplified, omitted, or represented imperfectly.
- Check important tables, numerical values, references, and page order against the original before relying on them for research or decisions.
- Do not invent missing text or silently summarize the output. The task is conversion unless the user separately asks for cleanup or summarization.
- Preserve tables as Markdown tables when the converter provides them; do not flatten them without a reason.

## Security and privacy

MarkItDown performs file and resource I/O with the privileges of the process running it. Treat input files as untrusted:
- Convert only files and folders the user has asked you to process.
- Prefer local file paths. Do not pass arbitrary remote URLs to the converter unless the user explicitly requested remote conversion and the destination is appropriate.
- Do not enable third-party plugins or cloud services by default.
- For untrusted or externally supplied files, use a restricted/sandboxed environment where available; apply file-size and resource limits for large batches.
- Do not overwrite originals. Do not place output files inside the input tree if that would cause them to be reprocessed on a later recursive run.

## Reference

See [format and dependency notes](references/format-notes.md) and Microsoft's upstream documentation:

- https://github.com/microsoft/markitdown
- https://pypi.org/project/markitdown/
