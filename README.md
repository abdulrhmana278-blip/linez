# linez

A fast line counter for projects: code, comment, and blank lines, broken down
by language, folder, or file.

Works on Linux, macOS, and Android through [Termux](https://termux.dev). Pure
Python, standard library only, no dependencies.

## Install

```sh
pip install linez
```

On Linux you can also use `pipx install linez`. On Termux:

```sh
pkg install python
pip install linez
```

Requires Python 3.9 or newer.

## Quick start

```sh
linez              # summary by language for the current folder
linez -d           # add a per-subfolder breakdown
linez -f           # add a per-file breakdown
linez src/ -e py   # only .py files under src/
```

Example output:

```text
Language    Files       Code    Comment      Blank      Total
-------------------------------------------------------------
Python          4        169          2         25        196
-------------------------------------------------------------
Total           4        169          2         25        196
```

## Options

| Option                | Description                              |
|-----------------------|------------------------------------------|
| `path`                | Project folder (default: `.`)            |
| `-f`, `--files`       | Per-file breakdown                       |
| `-d`, `--dirs`        | Per-subfolder breakdown                  |
| `-e`, `--ext EXT`     | Count only these extensions (repeatable) |
| `-x`, `--exclude DIR` | Skip a folder name (repeatable)          |
| `-a`, `--all`         | Also count unknown text files as `Other` |
| `--no-ignore`         | Do not skip the default ignored folders  |
| `-V`, `--version`     | Print the version                        |

## Languages

Python, Rust, C, C++, Java, Kotlin, Go, JavaScript, TypeScript, PHP, Swift, C#,
Dart, Ruby, Shell, Lua, SQL, HTML, CSS, Markdown, TOML, YAML, JSON.

To add another language, extend the `LANGS` table at the top of `linez.py`: each
entry maps a name to its extensions, its line-comment prefixes, and an optional
block-comment `(start, end)` pair.

## Notes

- `.git`, `venv`, `node_modules`, `__pycache__`, `build`, `dist`,
  `site-packages`, `*.egg-info` and similar are skipped by default; `--no-ignore`
  turns that off.
- Binary files are skipped automatically (a NUL byte in the first 8 KB).
- Comment detection is line-based and simple. Python docstrings count as code,
  and a code line with a trailing comment counts as code.
- A file whose type is not in `LANGS` is skipped unless you pass `--all` or
  `--ext`, in which case it is counted as `Other` with no comment detection.

## License

MIT
