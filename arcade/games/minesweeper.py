"""Minesweeper.

A classic grid deduction game. Uncover all safe cells without detonating
any hidden mines. Supports flagging suspected mines and flood-fill clearing
of empty regions.
"""

from __future__ import annotations

import random

from arcade import art
from arcade.input_utils import ask, ask_choice

NAME = "Minesweeper"
DESCRIPTION = "Uncover safe cells and flag hidden mines on a grid"

DIFFICULTIES: dict[str, tuple[int, int, int]] = {
    "easy": (6, 5, 100),
    "normal": (8, 10, 200),
    "hard": (10, 18, 350),
}


class MinesweeperBoard:
    """Represents a Minesweeper grid with mines, reveals, and flags."""

    def __init__(self, size: int = 6, num_mines: int = 5) -> None:
        self.size = size
        self.num_mines = min(num_mines, size * size - 1)
        self.mines: set[tuple[int, int]] = set()
        self.revealed: set[tuple[int, int]] = set()
        self.flagged: set[tuple[int, int]] = set()
        self.exploded = False
        self._placed = False

    def place_mines(self, safe_coord: tuple[int, int] | None = None) -> None:
        """Randomly place mines, avoiding `safe_coord` if provided."""
        candidates = [
            (r, c)
            for r in range(self.size)
            for c in range(self.size)
            if (r, c) != safe_coord
        ]
        self.mines = set(random.sample(candidates, self.num_mines))
        self._placed = True

    def adjacent_mines(self, row: int, col: int) -> int:
        """Count mines in the 8 neighboring cells."""
        count = 0
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                nr, nc = row + dr, col + dc
                if 0 <= nr < self.size and 0 <= nc < self.size and (nr, nc) in self.mines:
                    count += 1
        return count

    def toggle_flag(self, coord: tuple[int, int]) -> bool:
        """Toggle a flag on an unrevealed cell. Returns True if state changed."""
        if coord in self.revealed:
            return False
        if coord in self.flagged:
            self.flagged.remove(coord)
        else:
            self.flagged.add(coord)
        return True

    def reveal(self, coord: tuple[int, int]) -> bool:
        """Reveal a cell (and flood-fill if 0 adjacent mines).

        Returns:
            False if a mine was hit, True otherwise.
        """
        if not self._placed:
            self.place_mines(safe_coord=coord)

        if coord in self.flagged or coord in self.revealed:
            return True

        if coord in self.mines:
            self.exploded = True
            self.revealed.add(coord)
            return False

        stack = [coord]
        while stack:
            r, c = stack.pop()
            if (r, c) in self.revealed or (r, c) in self.flagged:
                continue
            self.revealed.add((r, c))
            if self.adjacent_mines(r, c) == 0:
                for dr in (-1, 0, 1):
                    for dc in (-1, 0, 1):
                        if dr == 0 and dc == 0:
                            continue
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < self.size and 0 <= nc < self.size:
                            if (nr, nc) not in self.revealed and (nr, nc) not in self.mines:
                                stack.append((nr, nc))
        return True

    @property
    def is_won(self) -> bool:
        """Return True if all non-mine cells have been revealed."""
        return not self.exploded and len(self.revealed) == self.size * self.size - len(self.mines)

    def render(self, reveal_all: bool = False) -> list[str]:
        """Render the board as ASCII rows."""
        lines = []
        header = "    " + " ".join(f"{c + 1:2d}" for c in range(self.size))
        lines.append(header)
        lines.append("   +" + "--" * self.size + "-+")

        for r in range(self.size):
            row_label = chr(ord("A") + r)
            cells = []
            for c in range(self.size):
                coord = (r, c)
                if coord in self.mines and (reveal_all or coord in self.revealed):
                    cells.append(art.colour(" *", art.RED + art.BOLD))
                elif coord in self.revealed:
                    adj = self.adjacent_mines(r, c)
                    if adj == 0:
                        cells.append(art.colour(" .", art.WHITE + art.DIM))
                    else:
                        cells.append(art.colour(f" {adj}", art.CYAN))
                elif coord in self.flagged:
                    cells.append(art.colour(" F", art.YELLOW + art.BOLD))
                else:
                    cells.append(" #")
            lines.append(f" {row_label} |{''.join(cells)} |")

        lines.append("   +" + "--" * self.size + "-+")
        return lines


def parse_command(raw: str, size: int) -> tuple[str, tuple[int, int]] | None:
    """Parse 'A1' (reveal) or 'F A1' (flag) into (action, (row, col))."""
    parts = raw.strip().upper().split()
    if not parts:
        return None
    if len(parts) == 2 and parts[0] in ("F", "FLAG"):
        action = "flag"
        coord_str = parts[1]
    elif len(parts) == 1:
        action = "reveal"
        coord_str = parts[0]
    else:
        return None

    if len(coord_str) < 2 or len(coord_str) > 3:
        return None
    row_char, col_str = coord_str[0], coord_str[1:]
    if not ("A" <= row_char <= chr(ord("A") + size - 1)) or not col_str.isdigit():
        return None
    col_num = int(col_str)
    if not (1 <= col_num <= size):
        return None
    return action, (ord(row_char) - ord("A"), col_num - 1)


def play() -> int:
    """Play a game of Minesweeper."""
    print(art.banner("Minesweeper"))
    print("\nCommands: 'A1' to reveal a cell, 'F A1' to toggle a flag, 'quit' to exit.\n")

    diff = ask_choice("Choose difficulty:", ["easy", "normal", "hard"]).lower()
    size, num_mines, base_score = DIFFICULTIES.get(diff, DIFFICULTIES["easy"])
    board = MinesweeperBoard(size=size, num_mines=num_mines)
    moves = 0

    while not board.is_won and not board.exploded:
        print(f"\n--- Mines: {num_mines} | Flags: {len(board.flagged)} | Moves: {moves} ---")
        for line in board.render():
            print(line)

        raw = ask("\nEnter command: ").strip()
        if raw.lower() in ("quit", "q", "exit"):
            print("Game abandoned.")
            return 0

        parsed = parse_command(raw, size)
        if parsed is None:
            print(art.colour("Invalid input. Use 'A1' or 'F A1'.", art.RED))
            continue

        action, coord = parsed
        moves += 1
        if action == "flag":
            board.toggle_flag(coord)
        else:
            board.reveal(coord)

    print("\n--- Final Board ---")
    for line in board.render(reveal_all=True):
        print(line)

    if board.is_won:
        score = max(50, base_score - max(0, moves - size) * 2)
        print(art.colour(f"\nVictory! Cleared all mines in {moves} moves! Score: {score}", art.GREEN + art.BOLD))
        return score

    print(art.colour("\nBOOM! You hit a mine.", art.RED + art.BOLD))
    return 0
