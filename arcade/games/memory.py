"""Memory Match (Concentration).

Flip pairs of hidden cards on a 4x4 grid to find all matching symbols
in as few turns as possible.
"""

from __future__ import annotations

import random

from arcade import art
from arcade.input_utils import ask

NAME = "Memory Match"
DESCRIPTION = "Flip pairs of cards on a 4x4 grid to match all symbols"

SIZE = 4
SYMBOLS = ["A", "B", "C", "D", "E", "F", "G", "H"]


def create_board(seed: int | None = None) -> list[list[str]]:
    """Create a shuffled 4x4 grid containing 8 pairs of symbols."""
    deck = SYMBOLS * 2
    rng = random.Random(seed)
    rng.shuffle(deck)
    return [deck[r * SIZE : (r + 1) * SIZE] for r in range(SIZE)]


def parse_pair(raw: str) -> tuple[tuple[int, int], tuple[int, int]] | None:
    """Parse 'A1 B2' into two distinct (row, col) coordinates."""
    parts = raw.strip().upper().split()
    if len(parts) != 2:
        return None
    coords: list[tuple[int, int]] = []
    for p in parts:
        if len(p) != 2 or not ("A" <= p[0] <= "D") or p[1] not in "1234":
            return None
        coords.append((ord(p[0]) - ord("A"), int(p[1]) - 1))
    if coords[0] == coords[1]:
        return None
    return coords[0], coords[1]


def render_board(
    board: list[list[str]],
    matched: set[tuple[int, int]],
    revealed: set[tuple[int, int]] | None = None,
) -> list[str]:
    """Render the 4x4 card grid."""
    shown = matched | (revealed or set())
    lines = ["    1   2   3   4", "  +---+---+---+---+"]
    for r in range(SIZE):
        row_letter = chr(ord("A") + r)
        cells = []
        for c in range(SIZE):
            if (r, c) in matched:
                cells.append(art.colour(f" {board[r][c]} ", art.GREEN + art.BOLD))
            elif (r, c) in shown:
                cells.append(art.colour(f" {board[r][c]} ", art.YELLOW + art.BOLD))
            else:
                cells.append(" ? ")
        lines.append(f"{row_letter} |" + "|".join(cells) + "|")
        lines.append("  +---+---+---+---+")
    return lines


def play() -> int:
    """Play a game of Memory Match."""
    print(art.banner("Memory Match"))
    print("\nEnter two coordinates to flip (e.g. 'A1 B2'), or 'quit' to exit.\n")

    board = create_board()
    matched: set[tuple[int, int]] = set()
    turns = 0

    while len(matched) < SIZE * SIZE:
        print(f"\n--- Turns: {turns} | Pairs found: {len(matched) // 2}/8 ---")
        for line in render_board(board, matched):
            print(line)

        raw = ask("\nFlip two cards (e.g. A1 C3): ").strip()
        if raw.lower() in ("quit", "q", "exit"):
            print("Game abandoned.")
            return 0

        pair = parse_pair(raw)
        if pair is None:
            print(art.colour("Invalid input. Enter two distinct cells like 'A1 B2'.", art.RED))
            continue

        c1, c2 = pair
        if c1 in matched or c2 in matched:
            print(art.colour("One of those cards is already matched!", art.YELLOW))
            continue

        turns += 1
        for line in render_board(board, matched, revealed={c1, c2}):
            print(line)

        if board[c1[0]][c1[1]] == board[c2[0]][c2[1]]:
            matched.add(c1)
            matched.add(c2)
            print(art.colour("Match found!", art.GREEN + art.BOLD))
        else:
            print(art.colour("No match.", art.WHITE + art.DIM))

    score = max(40, 200 - max(0, turns - 8) * 10)
    print(art.colour(f"\nAll 8 pairs matched in {turns} turns! Score: {score}", art.GREEN + art.BOLD))
    return score
