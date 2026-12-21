# Project notes for Claude

## Game
- Pygame desktop game (user is on Windows). Entry point: `game_script.py` (run from the repo root so `data/` paths resolve).
- Helper modules live in `scripts/`.
- Desktop only: the user does not want a web/browser version. The web build (pygbag, asyncio)
  was removed on purpose; `main()` is a normal function, not async.
- The user plays on Windows with `play.bat`: it runs `git pull`, makes sure pygame is
  installed and opens the game in its own window (`game_script.py`). Keep it working.
- There is no GitHub Pages deploy any more (removed on purpose).

## Commit rules (always follow)
- Commit every change you make to git and push it straight to `main`
  (the user wants all work on `main`, not on separate branches).
- Use a clear, short title that says what changed.
- In the commit description, explain:
  - what changed and why
  - which file(s) and which line numbers were edited or added (e.g. `game_script.py: lines 214-215 added, 220 changed`)
- Tell the user the same summary (files + line numbers) in chat after committing.
