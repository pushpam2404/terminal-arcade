"""Lights Out puzzle game.

A grid of lights starts with some cells illuminated.
Pressing a light toggles it and its orthogonal neighbors (up, down, left, right).
The goal is to turn off all the lights in as few moves as possible.
"""

from __future__ import annotations

import random

from arcade import art
from arcade.input_utils import ask, ask_choice

NAME = "Lights Out"
DESCRIPTION = "Toggle tiles and their neighbors to switch off all lights"

GRID_SIZES = {
    "easy": 3,
    "normal": 4,
    "hard": 5,
}

BASE_SCORES = {
    "easy": 100,
    "normal": 200,
    "hard": 350,
}


def create_empty_grid(size: int) -> list[list[bool]]:
    """Create a grid where all lights are off (False)."""
    return [[False for _ in range(size)] for _ in range(size)]


def toggle(grid: list[list[bool]], row: int, col: int) -> None:
    """Toggle the cell at (row, col) and its adjacent neighbors."""
    size = len(grid)
    offsets = [(0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)]
    for dr, dc in offsets:
        r, c = row + dr, col + dc
        if 0 <= r < size and 0 <= c < size:
            grid[r][c] = not grid[r][c]


def generate_solvable_puzzle(size: int, moves_count: int = 5) -> tuple[list[list[bool]], int]:
    """Generate a solvable puzzle by starting from all-off and applying random moves."""
    grid = create_empty_grid(size)
    applied_moves = set()

    # Apply random unique toggles
    attempts = 0
    while len(applied_moves) < moves_count and attempts < 100:
        attempts += 1
        r = random.randint(0, size - 1)
        c = random.randint(0, size - 1)
        if (r, c) not in applied_moves:
            applied_moves.add((r, c))
            toggle(grid, r, c)

    # Ensure at least one light is on
    if is_cleared(grid):
        r, c = 0, 0
        toggle(grid, r, c)
        applied_moves.add((r, c))

    return grid, len(applied_moves)


def is_cleared(grid: list[list[bool]]) -> bool:
    """Check if all lights in the grid are off."""
    return all(not cell for row in grid for cell in row)


def render_grid(grid: list[list[bool]]) -> list[str]:
    """Format the grid with coordinates and color-coded bulbs."""
    size = len(grid)
    lines = []

    # Column numbers header
    col_header = "    " + "   ".join(str(c + 1) for c in range(size))
    lines.append(col_header)
    lines.append("  +" + "---+" * size)

    for r in range(size):
        row_letter = chr(ord("A") + r)
        cells = []
        for c in range(size):
            if grid[r][c]:
                # Light is ON
                cells.append(art.colour(" # ", art.YELLOW + art.BOLD))
            else:
                # Light is OFF
                cells.append(art.colour(" . ", art.BLUE + art.DIM))
        lines.append(f"{row_letter} |" + "|".join(cells) + "|")
        lines.append("  +" + "---+" * size)

    return lines


def parse_move(move_str: str, size: int) -> tuple[int, int] | None:
    """Parse coordinate input like 'B2' or 'a1' into (row, col) indices."""
    s = move_str.strip().upper()
    if len(s) < 2 or len(s) > 3:
        return None
    row_char = s[0]
    col_str = s[1:]
    if not ("A" <= row_char <= chr(ord("A") + size - 1)):
        return None
    if not col_str.isdigit():
        return None
    col_num = int(col_str)
    if not (1 <= col_num <= size):
        return None
    return ord(row_char) - ord("A"), col_num - 1


def calculate_score(difficulty: str, moves_taken: int, par_moves: int) -> int:
    """Calculate score based on difficulty and move economy."""
    base = BASE_SCORES.get(difficulty, 150)
    # Extra moves beyond par slightly reduce score
    delta = moves_taken - par_moves
    penalty = max(0, delta * 10)
    return max(20, base - penalty)


def play() -> int:
    """Play a game of Lights Out."""
    if hasattr(art, "LIGHTSOUT_BANNER"):
        print(art.fit(art.LIGHTSOUT_BANNER, fallback_title="Lights Out"))
    else:
        print(art.banner("Lights Out"))

    print("\nObjective: Turn off all lights (switch '#' to '.')")
    print("Pressing any cell toggles itself and its orthogonal neighbors.\n")

    diff_choice = ask_choice("Choose difficulty:", ["easy", "normal", "hard"]).lower()
    size = GRID_SIZES.get(diff_choice, 3)
    par_moves = {"easy": 4, "normal": 6, "hard": 8}[diff_choice]

    grid, actual_par = generate_solvable_puzzle(size, par_moves)
    moves = 0

    while not is_cleared(grid):
        print(f"\n--- Moves: {moves} (Target: ~{actual_par}) ---")
        for line in render_grid(grid):
            print(line)

        raw_in = ask("\nEnter tile coordinate to toggle (e.g., A1) or 'quit': ").strip()
        if raw_in.lower() in ("quit", "q", "exit"):
            print("Game abandoned.")
            return 0

        parsed = parse_move(raw_in, size)
        if parsed is None:
            print(art.colour("Invalid coordinate. Format: Letter + Number (e.g. A1, B3).", art.RED))
            continue

        r, c = parsed
        toggle(grid, r, c)
        moves += 1

    print("\n" + "=" * 32)
    print(art.colour(f"CONGRATULATIONS! ALL LIGHTS OUT IN {moves} MOVES!", art.GREEN + art.BOLD))
    for line in render_grid(grid):
        print(line)

    score = calculate_score(diff_choice, moves, actual_par)
    print(f"Final Score: {score}")
    return score
