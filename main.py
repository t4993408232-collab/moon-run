#!/usr/bin/env python3
"""
MOON RUN — Auto-Runner + QTE Game
Press random key combos to dodge obstacles on the Moon!
"""
import asyncio
from game import Game


async def main():
    game = Game()
    while True:
        game.run_frame()
        await asyncio.sleep(0)


if __name__ == "__main__":
    asyncio.run(main())
