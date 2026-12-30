#!/usr/bin/env python3
"""Convert local files to Markdown by invoking Microsoft's MarkItDown CLI."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

DEFAULT_EXTENSIONS = {
    ".pdf",
    ".docx", ".doc",
    ".pptx", ".ppt",
    ".xlsx", ".xls",
    ".html", ".htm",
    ".txt", ".csv", ".json", ".xml",
    ".zip", ".epub",
    ".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tif", ".tiff", ".webp",
    ".mp3", ".wav",
    ".msg", ".eml",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Convert a local file or folder to Markdown using the MarkItDown CLI."
    )
    parser.add_argument("input", type=Path, help="Input file or directory")
    parser.add_argument(
        "--output-dir",
        type=Path,
        help="Output directory. Required for directory input; optional for a single file.",
    )
    parser.add_argument(
        "--overwrite", action="store_true", help="Replace existing .md outputs"
    )
    parser.add_argument(
        "--extensions",
        default=",".join(sorted(ext.lstrip(".") for ext in DEFAULT_EXTENSIONS)),
        help="Comma-separated input extensions to include (default: common supported formats)",
    )
    parser.add_argument(
        "--timeout", type=int, default=300, help="Per-file timeout in seconds (default: 300)"
    )
    args = parser.parse_args()
    if args.timeout < 1:
        parser.error("--timeout must be at least 1 second")
    return args


def normalized_extensions(value: str) -> set[str]:
    result = set()
    for item in value.split(","):
        item = item.strip().lower()
        if item:
            result.add(item if item.startswith(".") else f".{item}")
    return result


def collect_inputs(source: Path, extensions: set[str], output_dir: Path | None) -> list[Path]:
    if source.is_file():
        return [source]

    output_resolved = output_dir.resolve() if output_dir else None
    candidates: list[Path] = []
    for path in source.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in extensions:
            continue
        # Avoid reprocessing output from a previous run when it is beneath the input folder.
        if output_resolved is not None:
            try:
                path.resolve().relative_to(output_resolved)
                continue
            except ValueError:
                pass
        candidates.append(path)
    return sorted(candidates)


def main() -> int:
    args = parse_args()
    source = args.input.expanduser()
    if not source.exists():
        print(f"ERROR: Input does not exist: {source}", file=sys.stderr)
        return 2
    if source.is_dir() and args.output_dir is None:
        print("ERROR: --output-dir is required when INPUT is a directory.", file=sys.stderr)
        return 2
    if not source.is_file() and not source.is_dir():
        print(f"ERROR: Input is not a regular file or directory: {source}", file=sys.stderr)
        return 2

    executable = shutil.which("markitdown")
    if executable is None:
        print(
            "ERROR: MarkItDown CLI was not found. The MarkItDown package must be installed\n"
            "in the active Python environment before conversion can continue.\n"
            "Windows PowerShell: py -3 -m pip install \"markitdown[all]\"\n"
            "Linux/macOS (inside your virtual environment): python -m pip install 'markitdown[all]'\n"
            "After installation, activate that environment and retry. The helper does not\n"
            "install dependencies automatically.",
            file=sys.stderr,
        )
        return 2

    extensions = normalized_extensions(args.extensions)
    output_dir = args.output_dir.expanduser() if args.output_dir else None
    files = collect_inputs(source, extensions, output_dir)
    if not files:
        print("No matching input files found.")
        return 0

    converted = 0
    skipped = 0
    failed = 0

    for input_path in files:
        if source.is_dir():
            assert output_dir is not None
            relative = input_path.relative_to(source)
            output_path = (output_dir / relative).with_suffix(".md")
        elif output_dir is not None:
            output_path = output_dir / f"{input_path.stem}.md"
        else:
            output_path = input_path.with_suffix(".md")

        if output_path.exists() and not args.overwrite:
            print(f"SKIP (already exists): {output_path}")
            skipped += 1
            continue

        temporary_output = output_path.with_name(f".{output_path.name}.markitdown.tmp")
        try:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            if temporary_output.exists():
                temporary_output.unlink()
            completed = subprocess.run(
                [executable, str(input_path), "-o", str(temporary_output)],
                capture_output=True,
                text=True,
                timeout=args.timeout,
                check=False,
            )
            if completed.returncode != 0:
                detail = (completed.stderr or completed.stdout).strip()
                print(f"FAIL: {input_path}\n  {detail or f'exit code {completed.returncode}'}")
                failed += 1
                continue

            if not temporary_output.is_file() or temporary_output.stat().st_size == 0:
                print(f"FAIL (missing or empty output): {input_path} -> {output_path}")
                failed += 1
                continue

            # Publish only a verified result, preserving an old output on conversion failure.
            temporary_output.replace(output_path)
            print(f"OK: {input_path} -> {output_path}")
            converted += 1
        except subprocess.TimeoutExpired:
            print(f"FAIL (timed out after {args.timeout}s): {input_path}")
            failed += 1
        except OSError as exc:
            print(f"FAIL: {input_path}\n  {exc}")
            failed += 1
        finally:
            if temporary_output.exists():
                temporary_output.unlink()

    print("\nSummary")
    print(f"  Converted: {converted}")
    print(f"  Skipped:   {skipped}")
    print(f"  Failed:    {failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
