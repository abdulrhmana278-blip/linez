#!/usr/bin/env python3
"""linez - count lines of code in a project (Linux / Termux / Android)."""

import argparse
import os
import sys
from dataclasses import dataclass

__version__ = "0.1.0"

# name: (extensions, line-comment prefixes, block-comment (start, end) or None)
_C = (("//",), ("/*", "*/"))
LANGS = {
    "Python": ((".py", ".pyw", ".pyi"), ("#",), None),
    "Rust": ((".rs",), ("//",), ("/*", "*/")),
    "C": ((".c", ".h"), *_C),
    "C++": ((".cpp", ".cc", ".cxx", ".hpp", ".hh"), *_C),
    "Java": ((".java",), *_C),
    "Kotlin": ((".kt", ".kts"), *_C),
    "Go": ((".go",), *_C),
    "JavaScript": ((".js", ".mjs", ".cjs", ".jsx"), *_C),
    "TypeScript": ((".ts", ".tsx"), *_C),
    "PHP": ((".php",), ("//", "#"), ("/*", "*/")),
    "Swift": ((".swift",), *_C),
    "C#": ((".cs",), *_C),
    "Dart": ((".dart",), *_C),
    "Ruby": ((".rb",), ("#",), None),
    "Shell": ((".sh", ".bash", ".zsh"), ("#",), None),
    "Lua": ((".lua",), ("--",), ("--[[", "]]")),
    "SQL": ((".sql",), ("--",), ("/*", "*/")),
    "HTML": ((".html", ".htm"), (), ("<!--", "-->")),
    "CSS": ((".css", ".scss"), (), ("/*", "*/")),
    "Markdown": ((".md",), (), None),
    "TOML": ((".toml",), ("#",), None),
    "YAML": ((".yml", ".yaml"), ("#",), None),
    "JSON": ((".json",), (), None),
}
EXT_MAP = {ext: name for name, (exts, _, _) in LANGS.items() for ext in exts}

IGNORE_DIRS = {
    ".git", ".hg", ".svn", "node_modules", "venv", ".venv", "env",
    "__pycache__", ".mypy_cache", ".pytest_cache", ".ruff_cache", ".tox",
    "target", "build", "dist", ".idea", ".vscode", ".eggs", "site-packages",
}


@dataclass
class Stats:
    files: int = 0
    code: int = 0
    comment: int = 0
    blank: int = 0

    @property
    def total(self):
        return self.code + self.comment + self.blank

    def add(self, other):
        self.files += other.files
        self.code += other.code
        self.comment += other.comment
        self.blank += other.blank


def is_ignored_dir(name, skip):
    return name in skip or name.endswith(".egg-info")


def count_file(path, line_comments, block):
    """Return Stats for a text file, or None if unreadable / binary."""
    try:
        with open(path, "rb") as f:
            data = f.read()
    except OSError:
        return None
    if b"\0" in data[:8192]:
        return None

    s = Stats(files=1)
    in_block = False
    for raw in data.decode("utf-8", errors="replace").splitlines():
        line = raw.strip()
        if in_block:
            s.comment += 1
            if block and block[1] in line:
                in_block = False
        elif not line:
            s.blank += 1
        elif block and line.startswith(block[0]):
            s.comment += 1
            if block[1] not in line[len(block[0]):]:
                in_block = True
        elif line_comments and line.startswith(line_comments):
            s.comment += 1
        else:
            s.code += 1
    return s


def scan(root, args):
    """Yield (relative_path, language, Stats) for each counted file."""
    ignore = set() if args.no_ignore else set(IGNORE_DIRS)
    ignore.update(args.exclude)
    only = {e if e.startswith(".") else "." + e for e in args.ext} if args.ext else None

    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        dirnames[:] = sorted(d for d in dirnames if not is_ignored_dir(d, ignore))
        for name in sorted(filenames):
            ext = os.path.splitext(name)[1].lower()
            if only is not None and ext not in only:
                continue
            lang = EXT_MAP.get(ext)
            if lang is None and not (args.all or only):
                continue
            _, lc, block = LANGS.get(lang, ((), ("#",), None)) if lang else ((), (), None)
            path = os.path.join(dirpath, name)
            st = count_file(path, lc, block)
            if st is not None:
                yield os.path.relpath(path, root), lang or "Other", st


def print_table(title, rows, show_files=True):
    """rows: list of (label, Stats). Prints a table with a total line."""
    rows = sorted(rows, key=lambda r: r[1].total, reverse=True)
    total = Stats()
    for _, st in rows:
        total.add(st)
    rows = rows + [("Total", total)]

    w = max(len(title), *(len(r[0]) for r in rows))
    head = f"{title:<{w}}"
    if show_files:
        head += f"  {'Files':>7}"
    head += f"  {'Code':>9}  {'Comment':>9}  {'Blank':>9}  {'Total':>9}"
    line = "-" * len(head)
    print(head)
    print(line)
    for i, (label, st) in enumerate(rows):
        if i == len(rows) - 1:
            print(line)
        out = f"{label:<{w}}"
        if show_files:
            out += f"  {st.files:>7,}"
        out += f"  {st.code:>9,}  {st.comment:>9,}  {st.blank:>9,}  {st.total:>9,}"
        print(out)


def build_parser():
    p = argparse.ArgumentParser(
        prog="linez", description="Count lines of code in a project."
    )
    p.add_argument("path", nargs="?", default=".", help="project folder (default: .)")
    p.add_argument("-f", "--files", action="store_true", help="show per-file breakdown")
    p.add_argument("-d", "--dirs", action="store_true",
                   help="show per-subfolder breakdown")
    p.add_argument("-e", "--ext", action="append", default=[], metavar="EXT",
                   help="count only these extensions (repeatable), e.g. -e py -e rs")
    p.add_argument("-x", "--exclude", action="append", default=[], metavar="DIR",
                   help="extra folder name to skip (repeatable)")
    p.add_argument("-a", "--all", action="store_true",
                   help="also count unknown text file types as 'Other'")
    p.add_argument("--no-ignore", action="store_true",
                   help="do not skip .git, venv, node_modules, ...")
    p.add_argument("-V", "--version", action="version", version=f"linez {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)

    root = os.path.abspath(args.path)
    if not os.path.isdir(root):
        print(f"linez: '{args.path}' is not a directory", file=sys.stderr)
        return 2

    results = list(scan(root, args))
    if not results:
        print("linez: no source files found")
        return 0

    by_lang, by_dir = {}, {}
    for rel, lang, st in results:
        by_lang.setdefault(lang, Stats()).add(st)
        parts = rel.split(os.sep)
        d = parts[0] + os.sep if len(parts) > 1 else "."
        by_dir.setdefault(d, Stats()).add(st)

    print_table("Language", list(by_lang.items()))
    if args.dirs:
        print()
        print_table("Folder", list(by_dir.items()))
    if args.files:
        print()
        print_table("File", [(rel, st) for rel, _, st in results], show_files=False)
    return 0


def cli(argv=None):
    """Console-script entry point: same as main(), but quiet on Ctrl+C and pipes."""
    try:
        return main(argv)
    except BrokenPipeError:
        try:
            os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        except OSError:
            pass
        return 0
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(cli())
