# Project notes for Claude

## Game
- Pygame desktop game. Entry point: `game_script.py` (run from the repo root so `data/` paths resolve).
- Helper modules live in `scripts/`.

## Commit rules (always follow)
- Commit every change you make to git and push it to your working branch.
- Use a clear, short title that says what changed.
- In the commit description, explain:
  - what changed and why
  - which file(s) and which line numbers were edited or added (e.g. `game_script.py: lines 214-215 added, 220 changed`)
- Tell the user the same summary (files + line numbers) in chat after committing.
