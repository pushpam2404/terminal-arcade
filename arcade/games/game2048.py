"""2048 puzzle game.

Slide matching numbered tiles across a 4x4 grid. When two tiles of the
same number collide, they merge into one with double the value!
Can you reach the 2048 tile?
"""

from __future__ import annotations

import random

from arcade import art
from arcade.input_utils import ask

NAME = "2048"
DESCRIPTION = "Slide and merge matching tiles on a 4x4 grid to reach 2048"

BOARD_SIZE = 4


def create_board() -> list[list[int]]:
    """Create an empty 4x4 grid."""
    return [[0] * BOARD_SIZE for _ in range(BOARD_SIZE)]


def empty_cells(board: list[list[int]]) -> list[tuple[int, int]]:
    """Return coordinates of all empty (0) cells on the board."""
    cells = []
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            if board[r][c] == 0:
                cells.append((r, c))
    return cells


def spawn_tile(board: list[list[int]]) -> tuple[int, int] | None:
    """Spawn a new tile (2 or 4) in a randomly chosen empty cell.

    Args:
        board: 4x4 game grid.

    Returns:
        (row, col) of the placed tile, or None if board is full.
    """
    empty = empty_cells(board)
    if not empty:
        return None
    r, c = random.choice(empty)
    board[r][c] = 4 if random.random() < 0.1 else 2
    return r, c


def slide_row_left(row: list[int]) -> tuple[list[int], int]:
    """Slide and merge a single row of tiles to the left.

    Args:
        row: List of integers representing a board row.

    Returns:
        Tuple of (new_row, score_gained).
    """
    non_zero = [x for x in row if x != 0]
    merged: list[int] = []
    score_gained = 0
    skip = False

    for i in range(len(non_zero)):
        if skip:
            skip = False
            continue
        if i + 1 < len(non_zero) and non_zero[i] == non_zero[i + 1]:
            combined = non_zero[i] * 2
            merged.append(combined)
            score_gained += combined
            skip = True
        else:
            merged.append(non_zero[i])

    while len(merged) < len(row):
        merged.append(0)

    return merged, score_gained


def rotate_clockwise(board: list[list[int]]) -> list[list[int]]:
    """Rotate a square 2D board 90 degrees clockwise."""
    return [list(row) for row in zip(*board[::-1], strict=True)]


def move(board: list[list[int]], direction: str) -> tuple[list[list[int]], int, bool]:
    """Execute a slide move in the specified direction.

    Args:
        board: 4x4 grid.
        direction: 'w' (up), 'a' (left), 's' (down), or 'd' (right).

    Returns:
        Tuple of (new_board, score_gained, changed_flag).
    """
    dir_norm = direction.lower().strip()
    # Number of 90-degree clockwise rotations needed so sliding left applies:
    # 'a' (left)  -> 0 rotations
    # 'w' (up)    -> 3 rotations (or 270 deg)
    # 'd' (right) -> 2 rotations
    # 's' (down)  -> 1 rotation
    rotations = {
        "a": 0,
        "left": 0,
        "s": 1,
        "down": 1,
        "d": 2,
        "right": 2,
        "w": 3,
        "up": 3,
    }

    if dir_norm not in rotations:
        return [row[:] for row in board], 0, False

    k = rotations[dir_norm]
    temp = [row[:] for row in board]
    for _ in range(k):
        temp = rotate_clockwise(temp)

    total_score = 0
    new_rows = []
    for row in temp:
        slid, pts = slide_row_left(row)
        new_rows.append(slid)
        total_score += pts

    # Rotate back to original orientation: (4 - k) % 4 rotations
    back_k = (4 - k) % 4
    for _ in range(back_k):
        new_rows = rotate_clockwise(new_rows)

    changed = any(new_rows[r][c] != board[r][c] for r in range(BOARD_SIZE) for c in range(BOARD_SIZE))
    return new_rows, total_score, changed


def can_move(board: list[list[int]]) -> bool:
    """Return True if any legal move remains on the board."""
    if empty_cells(board):
        return True
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            val = board[r][c]
            if r + 1 < BOARD_SIZE and board[r + 1][c] == val:
                return True
            if c + 1 < BOARD_SIZE and board[r][c + 1] == val:
                return True
    return False


def get_max_tile(board: list[list[int]]) -> int:
    """Return the largest tile value currently on the board."""
    return max(max(row) for row in board)


def format_cell(value: int) -> str:
    """Format a single tile value into a centered 5-char cell with ANSI coloring."""
    if value == 0:
        return "     "
    s = str(value)
    if value <= 4:
        return art.dim(f"{s:^5}")
    if value <= 16:
        return art.yellow(f"{s:^5}")
    if value <= 64:
        return art.blue(f"{s:^5}")
    if value <= 256:
        return art.green(f"{s:^5}")
    return art.bold(f"{s:^5}")


def format_board(board: list[list[int]]) -> str:
    """Format the 4x4 grid into a pure ASCII box."""
    sep = "  +-----+-----+-----+-----+"
    lines = [sep]
    for row in board:
        cells = " ".join(f"|{format_cell(v)}" for v in row) + "|"
        lines.append(f"  {cells}")
        lines.append(sep)
    return "\n".join(lines)


def play() -> int:
    """Run one interactive game of 2048.

    Returns:
        The total score achieved.
    """
    print(getattr(art, "GAME2048_BANNER", art.banner(NAME)))
    print("  Controls: [W] Up, [A] Left, [S] Down, [D] Right, [Q] Quit\n")

    board = create_board()
    spawn_tile(board)
    spawn_tile(board)

    score = 0

    while True:
        max_val = get_max_tile(board)
        print(f"\n  Score: {art.bold(str(score))}    Highest Tile: {art.bold(str(max_val))}\n")
        print(format_board(board))

        if max_val >= 2048:
            print(art.green("\n  Congratulations! You reached the 2048 tile!"))

        if not can_move(board):
            print(art.red("\n  Game Over! No more moves possible.\n"))
            break

        cmd = ask("\n  Move (W/A/S/D or Q to quit): ").strip().lower()
        if cmd in ("q", "quit", "exit"):
            print("  Game ended by player.")
            break

        board, pts, changed = move(board, cmd)
        if changed:
            score += pts
            spawn_tile(board)
        else:
            print(art.yellow("  Move had no effect. Try another direction."))

    print(art.bold(f"\n  Final Score: {score} points (Max tile: {get_max_tile(board)})\n"))
    return score
