# Entry point for the browser build (pygbag looks for main.py).
# On desktop you can still run game_script.py directly.
import asyncio
from game_script import main

asyncio.run(main())
