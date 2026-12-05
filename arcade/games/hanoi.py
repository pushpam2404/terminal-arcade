"""Towers of Hanoi.

Move all disks from peg A to peg C following the classic rules:
move one disk at a time, and never place a larger disk on top of a smaller one.
"""

from __future__ import annotations

from arcade import art
from arcade.input_utils import ask, ask_choice

NAME = "Towers of Hanoi"
DESCRIPTION = "Move all disks from peg A to peg C without stacking larger on smaller"

PEG_INDEX = {"A": 0, "B": 1, "C": 2}
DIFFICULTY_DISKS = {"easy": 3, "normal": 4, "hard": 5}


def create_pegs(num_disks: int = 3) -> list[list[int]]:
    """Create initial 3-peg state with `num_disks` stacked on peg A."""
    return [list(range(num_disks, 0, -1)), [], []]


def move_disk(pegs: list[list[int]], src: int, dst: int) -> bool:
    """Move top disk from `src` to `dst` if legal. Returns True on success."""
    if src == dst or not pegs[src]:
        return False
    disk = pegs[src][-1]
    if pegs[dst] and pegs[dst][-1] < disk:
        return False
    pegs[src].pop()
    pegs[dst].append(disk)
    return True


def is_won(pegs: list[list[int]], num_disks: int) -> bool:
    """Return True if all disks are stacked on peg C."""
    return len(pegs[2]) == num_disks


def parse_move(raw: str) -> tuple[int, int] | None:
    """Parse 'A C' or 'AC' into (src_idx, dst_idx)."""
    cleaned = raw.strip().upper().replace(" ", "")
    if len(cleaned) != 2:
        return None
    s, d = cleaned[0], cleaned[1]
    if s not in PEG_INDEX or d not in PEG_INDEX:
        return None
    return PEG_INDEX[s], PEG_INDEX[d]


def render_pegs(pegs: list[list[int]], num_disks: int) -> list[str]:
    """Render the 3 pegs as ASCII art."""
    width = num_disks * 2 + 1
    lines: list[str] = []
    for level in range(num_disks - 1, -1, -1):
        row_parts = []
        for p in range(3):
            if level < len(pegs[p]):
                d = pegs[p][level]
                bar = "=" * (d * 2 - 1)
                row_parts.append(art.colour(bar.center(width), art.CYAN + art.BOLD))
            else:
                row_parts.append("|".center(width))
        lines.append("  " + "   ".join(row_parts))
    base = "-" * width
    lines.append("  " + "   ".join([base, base, base]))
    lines.append("  " + "   ".join(["A".center(width), "B".center(width), "C".center(width)]))
    return lines


def play() -> int:
    """Play a game of Towers of Hanoi."""
    print(art.banner("Towers of Hanoi"))
    print("\nMove all disks from peg A to peg C. Enter moves like 'A C' or 'AC', or 'quit'.\n")

    diff = ask_choice("Choose difficulty:", ["easy", "normal", "hard"]).lower()
    num_disks = DIFFICULTY_DISKS.get(diff, 3)
    optimal = (1 << num_disks) - 1
    pegs = create_pegs(num_disks)
    moves = 0

    while not is_won(pegs, num_disks):
        print(f"\n--- Moves: {moves} (Optimal: {optimal}) ---")
        for line in render_pegs(pegs, num_disks):
            print(line)

        raw = ask("\nEnter move (e.g. A C): ").strip()
        if raw.lower() in ("quit", "q", "exit"):
            print("Game abandoned.")
            return 0

        parsed = parse_move(raw)
        if parsed is None:
            print(art.colour("Invalid move. Use two peg letters like 'A C'.", art.RED))
            continue

        if not move_disk(pegs, parsed[0], parsed[1]):
            print(art.colour("Illegal move! Cannot place larger disk on smaller.", art.RED))
            continue
        moves += 1

    print()
    for line in render_pegs(pegs, num_disks):
        print(line)
    score = max(50, num_disks * 60 - max(0, moves - optimal) * 5)
    print(art.colour(f"\nSolved in {moves} moves (optimal {optimal})! Score: {score}", art.GREEN + art.BOLD))
    return score
