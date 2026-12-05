"""Mini Sudoku (4x4).

A 4x4 logic number-placement puzzle. Fill every row, column, and 2x2 box
with the digits 1 through 4 without repeating any digit.
"""

from __future__ import annotations

import random

from arcade import art
from arcade.input_utils import ask, ask_choice

NAME = "Mini Sudoku"
DESCRIPTION = "Fill a 4x4 grid with digits 1-4 in every row, column, and 2x2 box"

SIZE = 4
BOX = 2
DIFFICULTY_HOLES = {"easy": 4, "normal": 6, "hard": 8}
DIFFICULTY_SCORES = {"easy": 80, "normal": 140, "hard": 220}


def is_valid_move(board: list[list[int]], row: int, col: int, num: int) -> bool:
    """Return True if placing `num` at (row, col) obeys Sudoku rules."""
    if num in board[row]:
        return False
    if any(board[r][col] == num for r in range(SIZE)):
        return False
    br, bc = (row // BOX) * BOX, (col // BOX) * BOX
    for r in range(br, br + BOX):
        for c in range(bc, bc + BOX):
            if board[r][c] == num:
                return False
    return True


def solve_board(board: list[list[int]]) -> bool:
    """Solve the 4x4 Sudoku board in-place using randomized backtracking."""
    for r in range(SIZE):
        for c in range(SIZE):
            if board[r][c] == 0:
                nums = [1, 2, 3, 4]
                random.shuffle(nums)
                for num in nums:
                    if is_valid_move(board, r, c, num):
                        board[r][c] = num
                        if solve_board(board):
                            return True
                        board[r][c] = 0
                return False
    return True


def generate_puzzle(holes: int = 6) -> tuple[list[list[int]], list[list[int]]]:
    """Generate a (puzzle, solution) pair with `holes` empty cells."""
    solution = [[0] * SIZE for _ in range(SIZE)]
    solve_board(solution)
    puzzle = [row[:] for row in solution]
    cells = [(r, c) for r in range(SIZE) for c in range(SIZE)]
    random.shuffle(cells)
    for r, c in cells[: min(holes, SIZE * SIZE)]:
        puzzle[r][c] = 0
    return puzzle, solution


def render_board(board: list[list[int]], fixed: set[tuple[int, int]]) -> list[str]:
    """Render the 4x4 Sudoku grid with 2x2 box dividers."""
    lines = ["    1 2   3 4", "  +-----+-----+"]
    for r in range(SIZE):
        row_letter = chr(ord("A") + r)
        cells = []
        for c in range(SIZE):
            val = board[r][c]
            if val == 0:
                cells.append(".")
            elif (r, c) in fixed:
                cells.append(art.colour(str(val), art.CYAN + art.BOLD))
            else:
                cells.append(art.colour(str(val), art.GREEN))
        lines.append(f"{row_letter} | {cells[0]} {cells[1]} | {cells[2]} {cells[3]} |")
        if r == 1:
            lines.append("  +-----+-----+")
    lines.append("  +-----+-----+")
    return lines


def parse_entry(raw: str) -> tuple[int, int, int] | None:
    """Parse 'A1 3' into (row, col, num)."""
    parts = raw.strip().upper().split()
    if len(parts) != 2:
        return None
    coord, val_str = parts
    if len(coord) != 2 or not ("A" <= coord[0] <= "D") or coord[1] not in "1234":
        return None
    if val_str not in "1234":
        return None
    return ord(coord[0]) - ord("A"), int(coord[1]) - 1, int(val_str)


def is_solved(board: list[list[int]]) -> bool:
    """Return True if the board is completely and validly filled."""
    expected = {1, 2, 3, 4}
    for r in range(SIZE):
        if set(board[r]) != expected:
            return False
    for c in range(SIZE):
        if {board[r][c] for r in range(SIZE)} != expected:
            return False
    for br in (0, 2):
        for bc in (0, 2):
            if {board[r][c] for r in range(br, br + 2) for c in range(bc, bc + 2)} != expected:
                return False
    return True


def play() -> int:
    """Play a game of Mini Sudoku."""
    print(art.banner("Mini Sudoku"))
    print("\nEnter moves as '<Cell> <Digit>' (e.g. 'A2 4'), or 'quit' to exit.\n")

    diff = ask_choice("Choose difficulty:", ["easy", "normal", "hard"]).lower()
    puzzle, _ = generate_puzzle(DIFFICULTY_HOLES.get(diff, 6))
    fixed = {(r, c) for r in range(SIZE) for c in range(SIZE) if puzzle[r][c] != 0}
    moves = 0

    while not is_solved(puzzle):
        print()
        for line in render_board(puzzle, fixed):
            print(line)

        raw = ask("\nEnter move (e.g. A1 3): ").strip()
        if raw.lower() in ("quit", "q", "exit"):
            print("Game abandoned.")
            return 0

        parsed = parse_entry(raw)
        if parsed is None:
            print(art.colour("Invalid format. Use '<Row><Col> <1-4>', e.g. 'B3 2'.", art.RED))
            continue

        r, c, num = parsed
        if (r, c) in fixed:
            print(art.colour("That cell is fixed!", art.YELLOW))
            continue

        prev = puzzle[r][c]
        puzzle[r][c] = 0
        if not is_valid_move(puzzle, r, c, num):
            puzzle[r][c] = prev
            print(art.colour("Conflict! Digit already exists in row, column, or 2x2 box.", art.RED))
            continue

        puzzle[r][c] = num
        moves += 1

    print()
    for line in render_board(puzzle, fixed):
        print(line)
    score = max(40, DIFFICULTY_SCORES.get(diff, 100) - max(0, moves - 8) * 5)
    print(art.colour(f"\nSolved in {moves} moves! Score: {score}", art.GREEN + art.BOLD))
    return score
