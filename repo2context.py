#!/usr/bin/env python3
"""
Repo2Context — Smart Codebase Context Packer & Secret Redactor for AI Coding.

Zero-dependency Python 3.9+ CLI that packs a project directory into a clean
Markdown or XML prompt bundle, estimates token budget, and automatically
redacts accidental secrets/API keys before you paste into an LLM.
"""

from __future__ import annotations

import argparse
import fnmatch
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Sequence, Tuple

DEFAULT_EXCLUDED_DIRS = {
    ".git",
    ".hg",
    ".svn",
    ".venv",
    "venv",
    "env",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "dist",
    "build",
    ".next",
    ".nuxt",
    "target",
    "vendor",
    ".idea",
    ".vscode",
}

DEFAULT_EXCLUDED_FILES = {
    ".env",
    ".env.*",
    "*.pyc",
    "*.pyo",
    "*.so",
    "*.dll",
    "*.exe",
    "*.bin",
    "*.png",
    "*.jpg",
    "*.jpeg",
    "*.gif",
    "*.webp",
    "*.ico",
    "*.pdf",
    "*.zip",
    "*.tar",
    "*.gz",
    "*.7z",
    "*.mp3",
    "*.mp4",
    "*.wav",
    "*.db",
    "*.sqlite",
    "*.sqlite3",
    "package-lock.json",
    "yarn.lock",
    "pnpm-lock.yaml",
    "poetry.lock",
    "Cargo.lock",
}

SECRET_PATTERNS: Sequence[Tuple[re.Pattern[str], str]] = (
    (re.compile(r"sk-[A-Za-z0-9_-]{20,}"), "[REDACTED_API_KEY]"),
    (re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"), "[REDACTED_GITHUB_TOKEN]"),
    (re.compile(r"AKIA[0-9A-Z]{16}"), "[REDACTED_AWS_KEY]"),
    (re.compile(r"AIza[0-9A-Za-z_-]{35}"), "[REDACTED_GOOGLE_API_KEY]"),
    (re.compile(r"(?i)(bearer\s+)[A-Za-z0-9._-]{20,}"), r"\1[REDACTED_TOKEN]"),
    (
        re.compile(
            r"""(?i)\b(api[_-]?key|secret[_-]?key|access[_-]?token|password|passwd)\b(\s*[:=]\s*["']?)([^\s"']{8,})(["']?)"""
        ),
        r"\1\2[REDACTED]\4",
    ),
)

EXT_LANG_MAP = {
    ".py": "python",
    ".js": "javascript",
    ".ts": "typescript",
    ".tsx": "tsx",
    ".jsx": "jsx",
    ".json": "json",
    ".md": "markdown",
    ".yml": "yaml",
    ".yaml": "yaml",
    ".toml": "toml",
    ".sh": "bash",
    ".ps1": "powershell",
    ".go": "go",
    ".rs": "rust",
    ".java": "java",
    ".kt": "kotlin",
    ".c": "c",
    ".cpp": "cpp",
    ".h": "c",
    ".html": "html",
    ".css": "css",
    ".sql": "sql",
}


@dataclass
class PackedFile:
    rel_path: str
    content: str
    tokens: int
    redactions: int


def estimate_tokens(text: str) -> int:
    """Fast heuristic (~4 chars per token for English + code)."""
    if not text:
        return 0
    return max(1, (len(text) + 3) // 4)


def redact_secrets(text: str) -> Tuple[str, int]:
    """Redact common API keys, tokens, and inline passwords."""
    total_hits = 0
    result = text
    for pattern, replacement in SECRET_PATTERNS:
        result, count = pattern.subn(replacement, result)
        total_hits += count
    return result, total_hits


def is_binary_bytes(sample: bytes) -> bool:
    return b"\x00" in sample


def matches_any(name: str, patterns: Iterable[str]) -> bool:
    return any(fnmatch.fnmatch(name, pat) for pat in patterns)


def collect_files(
    root: Path,
    include_exts: Sequence[str] | None = None,
    extra_excludes: Sequence[str] | None = None,
    max_file_bytes: int = 200_000,
    redact: bool = True,
) -> List[PackedFile]:
    root = root.resolve()
    norm_exts = {
        ext.lower() if ext.startswith(".") else f".{ext.lower()}"
        for ext in (include_exts or [])
    }
    exclude_patterns = set(DEFAULT_EXCLUDED_FILES) | set(extra_excludes or [])
    packed: List[PackedFile] = []

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(
            d
            for d in dirnames
            if d not in DEFAULT_EXCLUDED_DIRS and not matches_any(d, exclude_patterns)
        )
        for fname in sorted(filenames):
            if matches_any(fname, exclude_patterns):
                continue
            fpath = Path(dirpath) / fname
            rel = fpath.relative_to(root).as_posix()
            if matches_any(rel, exclude_patterns):
                continue
            if norm_exts and fpath.suffix.lower() not in norm_exts:
                continue
            try:
                size = fpath.stat().st_size
                if size > max_file_bytes:
                    continue
                raw = fpath.read_bytes()
            except OSError:
                continue
            if is_binary_bytes(raw[:4096]):
                continue
            try:
                text = raw.decode("utf-8")
            except UnicodeDecodeError:
                continue

            redactions = 0
            if redact:
                text, redactions = redact_secrets(text)

            packed.append(
                PackedFile(
                    rel_path=rel,
                    content=text,
                    tokens=estimate_tokens(text),
                    redactions=redactions,
                )
            )
    return packed


def render_markdown(root_name: str, files: Sequence[PackedFile]) -> str:
    total_tokens = sum(f.tokens for f in files)
    total_redactions = sum(f.redactions for f in files)
    lines = [
        f"# Codebase Context: `{root_name}`",
        "",
        f"- **Files packed:** {len(files)}",
        f"- **Estimated tokens:** ~{total_tokens:,}",
        f"- **Secrets redacted:** {total_redactions}",
        "",
        "## File Index",
    ]
    for f in files:
        lines.append(f"- `{f.rel_path}` (~{f.tokens:,} tokens)")
    lines.append("")

    for f in files:
        lang = EXT_LANG_MAP.get(Path(f.rel_path).suffix.lower(), "")
        lines.append(f"## File: `{f.rel_path}`")
        lines.append(f"```{lang}")
        lines.append(f.content.rstrip("\n"))
        lines.append("```")
        lines.append("")
    return "\n".join(lines)


def render_xml(root_name: str, files: Sequence[PackedFile]) -> str:
    total_tokens = sum(f.tokens for f in files)
    total_redactions = sum(f.redactions for f in files)
    lines = [
        f'<codebase name="{root_name}" files="{len(files)}" est_tokens="{total_tokens}" secrets_redacted="{total_redactions}">'
    ]
    for f in files:
        lines.append(f'  <file path="{f.rel_path}" est_tokens="{f.tokens}">')
        lines.append(f.content.rstrip("\n"))
        lines.append("  </file>")
    lines.append("</codebase>")
    return "\n".join(lines) + "\n"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="repo2context",
        description="Pack a codebase into a clean, secret-redacted LLM context file.",
    )
    parser.add_argument("path", nargs="?", default=".", help="Target directory (default: .)")
    parser.add_argument("-o", "--output", help="Write bundle to file instead of stdout")
    parser.add_argument(
        "-f", "--format", choices=("md", "xml"), default="md", help="Output format (default: md)"
    )
    parser.add_argument(
        "-e", "--ext", action="append", help="Only include extension (repeatable, e.g. -e .py -e .md)"
    )
    parser.add_argument(
        "-x", "--exclude", action="append", help="Additional glob pattern to exclude (repeatable)"
    )
    parser.add_argument(
        "--max-file-bytes", type=int, default=200_000, help="Skip files larger than N bytes"
    )
    parser.add_argument(
        "--max-tokens", type=int, default=0, help="Fail with exit code 2 if bundle exceeds N tokens"
    )
    parser.add_argument(
        "--no-redact", action="store_true", help="Disable automatic secret redaction (not recommended)"
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = build_parser().parse_args(argv)
    target = Path(args.path).resolve()
    if not target.is_dir():
        print(f"Error: directory not found: {target}", file=sys.stderr)
        return 1

    files = collect_files(
        root=target,
        include_exts=args.ext,
        extra_excludes=args.exclude,
        max_file_bytes=args.max_file_bytes,
        redact=not args.no_redact,
    )
    total_tokens = sum(f.tokens for f in files)
    if args.max_tokens > 0 and total_tokens > args.max_tokens:
        print(
            f"Error: estimated tokens ({total_tokens}) exceed --max-tokens ({args.max_tokens}).",
            file=sys.stderr,
        )
        return 2

    bundle = (
        render_xml(target.name, files)
        if args.format == "xml"
        else render_markdown(target.name, files)
    )
    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(bundle, encoding="utf-8")
        print(
            f"Packed {len(files)} files (~{total_tokens:,} tokens) -> {out_path}"
        )
    else:
        print(bundle)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
