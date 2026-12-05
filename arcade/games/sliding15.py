"""15-Puzzle (Sliding Tiles).

Slide numbered tiles on a 4x4 grid into ascending order (1-15) with the
blank space at the bottom-right corner.
"""

from __future__ import annotations

import random

from arcade import art
from arcade.input_utils import ask

NAME = "15-Puzzle"
DESCRIPTION = "Slide numbered tiles into order 1-15 on a 4x4 grid"

SIZE = 4
GOAL = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 0]


def is_solvable(flat: list[int]) -> bool:
    """Return True if a 4x4 15-puzzle state is mathematically solvable."""
    inversions = 0
    tiles = [x for x in flat if x != 0]
    for i in range(len(tiles)):
        for j in range(i + 1, len(tiles)):
            if tiles[i] > tiles[j]:
                inversions += 1
    blank_row_from_bottom = SIZE - (flat.index(0) // SIZE)
    return (inversions + blank_row_from_bottom) % 2 == 1


def create_board(seed: int | None = None) -> list[int]:
    """Create a shuffled, guaranteed-solvable 15-puzzle board."""
    rng = random.Random(seed)
    board = GOAL[:]
    while True:
        rng.shuffle(board)
        if board != GOAL and is_solvable(board):
            return board


def move_tile(board: list[int], tile: int) -> bool:
    """Slide `tile` into the adjacent blank space (0). Returns True if moved."""
    if tile < 1 or tile >= SIZE * SIZE:
        return False
    ti = board.index(tile)
    bi = board.index(0)
    tr, tc = divmod(ti, SIZE)
    br, bc = divmod(bi, SIZE)
    if abs(tr - br) + abs(tc - bc) != 1:
        return False
    board[bi], board[ti] = board[ti], board[bi]
    return True


def render_board(board: list[int]) -> list[str]:
    """Render the 4x4 sliding puzzle."""
    lines = ["+----+----+----+----+"]
    for r in range(SIZE):
        cells = []
        for c in range(SIZE):
            val = board[r * SIZE + c]
            if val == 0:
                cells.append("    ")
            else:
                color = art.GREEN if val == r * SIZE + c + 1 else art.CYAN
                cells.append(art.colour(f" {val:2d} ", color))
        lines.append("|" + "|".join(cells) + "|")
        lines.append("+----+----+----+----+")
    return lines


def play() -> int:
    """Play a game of 15-Puzzle."""
    print(art.banner("15-Puzzle"))
    print("\nEnter the tile number (1-15) adjacent to the blank space to slide it, or 'quit'.\n")

    board = create_board()
    moves = 0

    while board != GOAL:
        print(f"\n--- Moves: {moves} ---")
        for line in render_board(board):
            print(line)

        raw = ask("\nTile to slide (1-15): ").strip()
        if raw.lower() in ("quit", "q", "exit"):
            print("Game abandoned.")
            return 0

        if not raw.isdigit() or not move_tile(board, int(raw)):
            print(art.colour("Invalid move. Pick a tile adjacent to the blank space.", art.RED))
            continue
        moves += 1

    print()
    for line in render_board(board):
        print(line)
    score = max(50, 300 - moves * 2)
    print(art.colour(f"\nPuzzle solved in {moves} moves! Score: {score}", art.GREEN + art.BOLD))
    return score
