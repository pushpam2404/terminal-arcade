"""Simon Memory Game.

A classic sequence memory challenge. The arcade flashes an expanding pattern
of colored signals. Watch the sequence, remember the order, and repeat it back.
Each round adds one more step to the pattern!
"""

from __future__ import annotations

import random
import time

from arcade import art
from arcade.input_utils import ask, pause

NAME = "Simon"
DESCRIPTION = "Remember and repeat an expanding sequence of colors"

SIGNALS: list[tuple[str, str, str]] = [
    ("1", "R", "RED"),
    ("2", "G", "GREEN"),
    ("3", "B", "BLUE"),
    ("4", "Y", "YELLOW"),
]

SIGNAL_MAP: dict[str, str] = {
    "1": "1",
    "r": "1",
    "red": "1",
    "2": "2",
    "g": "2",
    "green": "2",
    "3": "3",
    "b": "3",
    "blue": "3",
    "4": "4",
    "y": "4",
    "yellow": "4",
}


def format_signal(code: str) -> str:
    """Format a signal code into a colored terminal badge.

    Args:
        code: Signal code ("1", "2", "3", or "4").

    Returns:
        ANSI colored string badge representing the signal.
    """
    if code == "1":
        return art.red("[1] RED")
    if code == "2":
        return art.green("[2] GREEN")
    if code == "3":
        return art.blue("[3] BLUE")
    if code == "4":
        return art.yellow("[4] YELLOW")
    return f"[{code}]"


def format_sequence(seq: list[str]) -> str:
    """Format an entire sequence of signals into a readable string.

    Args:
        seq: List of signal codes.

    Returns:
        Formatted sequence separated by spaces and arrows.
    """
    return " -> ".join(format_signal(c) for c in seq)


def parse_player_sequence(raw: str) -> list[str]:
    """Parse player text input into a list of normalized signal codes.

    Accepts spaces, commas, letters (R, G, B, Y), or continuous numbers (e.g. '123' or 'R G B').

    Args:
        raw: Player raw input string.

    Returns:
        List of normalized string codes ('1', '2', '3', '4').
    """
    cleaned = raw.strip().lower().replace(",", " ")
    parts = cleaned.split()
    if len(parts) == 1 and len(parts[0]) > 1 and all(c in SIGNAL_MAP for c in parts[0]):
        # Single continuous string like "123" or "rgb"
        return [SIGNAL_MAP[c] for c in parts[0]]

    result: list[str] = []
    for p in parts:
        if p in SIGNAL_MAP:
            result.append(SIGNAL_MAP[p])
        else:
            return []  # Invalid token
    return result


def score_for(rounds_cleared: int) -> int:
    """Calculate the score based on how many rounds were successfully cleared.

    Args:
        rounds_cleared: Number of successful rounds completed.

    Returns:
        Total score earned.
    """
    if rounds_cleared <= 0:
        return 0
    return sum(r * 15 for r in range(1, rounds_cleared + 1))


def play() -> int:
    """Run one game of Simon.

    Returns:
        The player's score.
    """
    print(getattr(art, "SIMON_BANNER", art.banner(NAME)))
    print("  Watch the sequence of signals, remember the order, and type it back.")
    print("  Signals:")
    print("    1: RED (R)    2: GREEN (G)    3: BLUE (B)    4: YELLOW (Y)\n")
    print("  You can enter numbers (e.g. '1 2 4' or '124') or letters ('r g y').\n")

    pause("  Press Enter to begin...")

    sequence: list[str] = []
    rounds_cleared = 0

    while True:
        round_num = rounds_cleared + 1
        new_signal = random.choice(["1", "2", "3", "4"])
        sequence.append(new_signal)

        print(f"\n{art.bold(f'--- ROUND {round_num} (Length: {len(sequence)}) ---')}")
        print(f"  Pattern: {format_sequence(sequence)}")
        time.sleep(0.5)

        guess_raw = ask(f"  Repeat Round {round_num} pattern: ")
        guess = parse_player_sequence(guess_raw)

        if guess == sequence:
            rounds_cleared += 1
            print(art.green(f"  Correct! Round {rounds_cleared} cleared."))
        else:
            print(art.red("\n  Game Over! Pattern mismatch."))
            print(f"  Expected: {format_sequence(sequence)}")
            if guess:
                print(f"  Your input: {format_sequence(guess)}")
            else:
                print("  Your input was invalid.")
            break

    total_score = score_for(rounds_cleared)
    print(art.bold(f"\n  Final Score: {total_score} points ({rounds_cleared} rounds cleared)\n"))
    return total_score
