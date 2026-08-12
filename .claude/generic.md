## Project
My Tips — a desktop CRUD tool for managing personal development and productivity tips.

## Tech Stack
- Python 3.10
- Flet 0.86.5 (desktop GUI framework)
- JSON file storage (my_tips.json / my_settings.json, alongside EXE/script)
- Packaging: PyInstaller 6.21.0

## Directory Structure
- test.py — main entry point, contains all UI and CRUD logic
- my_tips.json — local data persistence file (auto-generated)
- my_settings.json — user settings: theme, font (auto-generated)
- acding.txt — about dialog content (version, instructions, shortcuts)
- quotes.txt — encouraging quotes library (one per line, editable by user)
- app.ico — application icon (16/32/48/256 px)
- test.spec — PyInstaller spec with icon and datas bundled
- .venv/ — virtual environment

## Features
- Tip CRUD with Markdown rendering (GitHub-flavored)
- Category filter + full-text search (title, content, tags)
- Dark/Light theme toggle
- Font switcher: 微软雅黑, 宋体, 黑体, 楷体, Noto Sans SC
- Sidebar labels: Chinese chars use selected font, English chars use Times New Roman
- Keyboard shortcuts (window focused): Ctrl+Shift+Z minimize, Ctrl+Shift+X restore+fullscreen
- About dialog (acding.txt rendered as Markdown)
- Cycle text under add button: 坦坦荡荡/颤颤巍巍/老老实实/畏畏缩缩 → 见自己
- Encouraging quote display in top-right with refresh button (quotes.txt)
- Window icon (app.ico) for both dev runtime and packaged EXE

## Commands
- Dev run: `.venv/Scripts/python.exe test.py`
- Install deps: `pip install flet pyinstaller pillow`
- Build EXE: `pyinstaller test.spec`
- Output: dist/test.exe

## Verification
No type checker / unit test / linter is configured yet. To add later:
1. Type check: `mypy test.py`
2. Tests: `pytest`
3. Lint: `ruff check test.py`

## Conventions
- **Only modify code when explicitly asked. Do not make unrequested changes.**
- When a background task completes with errors, proactively read the output and report them — do not wait for the user to ask.
- After any significant change, update or bump the version number. Never keep the same version when code has materially changed.
- All file and directory names must use English only — no Chinese characters in paths. File contents may use any language.
- Flet API notes: This project targets Flet 0.86.5. Icons/colors use `ft.Icons.XXX` / `ft.Colors.XXX` (PascalCase). Dropdown events use `on_select`. Entry point is `ft.run(main)`.
- Flet Text properties: font_family and size are direct attributes on ft.Text (not accessed via .style). For ft.TextSpan within Text.rich, use span.style.font_family.
- Packaged EXE reads data files from `os.path.dirname(sys.executable)` (frozen), same as dev mode reads from script directory.
