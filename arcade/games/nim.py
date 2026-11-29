"""Nim (21 Matches).

A classic mathematical strategy game. Twenty-one matches lie on the table.
The player and the computer take turns drawing 1, 2, or 3 matches.
Whoever is forced to take the final remaining match loses (misère play).
"""

from __future__ import annotations

import random

from arcade import art
from arcade.input_utils import ask_choice, ask_int

NAME = "Nim"
DESCRIPTION = "Take turns drawing matches — whoever takes the last one loses"

TOTAL_MATCHES = 21
MAX_TAKE = 3

SCORES: dict[str, int] = {
    "easy": 30,
    "normal": 60,
    "hard": 100,
}


def format_matches(count: int) -> str:
    """Format the remaining matches as ASCII bundles of five.

    Args:
        count: The number of remaining matches.

    Returns:
        Formatted string of matchsticks with remaining count.
    """
    if count <= 0:
        return "  (no matches left)"
    bundles = []
    remaining = count
    while remaining > 0:
        take = min(5, remaining)
        bundles.append("|" * take)
        remaining -= take
    sticks = "  ".join(bundles)
    return f"  {sticks}  ({count} remaining)"


def optimal_move(remaining: int, max_take: int = MAX_TAKE) -> int:
    """Calculate the mathematically optimal move under misère Nim rules.

    The winning position leaves the opponent with 4k + 1 matches (1, 5, 9, 13, 17...).

    Args:
        remaining: Current number of matches on the table.
        max_take: Maximum matches allowed per turn. Defaults to 3.

    Returns:
        Number of matches to draw (1 to min(max_take, remaining)).
    """
    if remaining <= 1:
        return 1
    cycle = max_take + 1
    target = (remaining - 1) % cycle
    if target == 0:
        return 1
    return min(target, remaining)


def ai_move(remaining: int, difficulty: str = "normal", max_take: int = MAX_TAKE) -> int:
    """Choose the computer's move based on the selected difficulty.

    Args:
        remaining: Current number of matches.
        difficulty: One of 'easy', 'normal', or 'hard'.
        max_take: Maximum matches allowed per turn.

    Returns:
        Number of matches to draw.
    """
    upper = min(max_take, remaining)
    if difficulty == "easy":
        return random.randint(1, upper)
    if difficulty == "normal":
        if random.random() < 0.5:
            return optimal_move(remaining, max_take=upper)
        return random.randint(1, upper)
    # hard: optimal play
    return optimal_move(remaining, max_take=upper)


def score_for(won: bool, difficulty: str = "normal") -> int:
    """Calculate score for the outcome.

    Args:
        won: Whether the player won the game.
        difficulty: The difficulty level played.

    Returns:
        Points scored, 0 if lost.
    """
    if not won:
        return 0
    return SCORES.get(difficulty.lower(), 60)


def play() -> int:
    """Run one round of Nim.

    Returns:
        Score earned by the player.
    """
    print(getattr(art, "NIM_BANNER", art.banner(NAME)))
    print("  Twenty-one matches on the table. Draw 1, 2, or 3 matches each turn.")
    print("  Whoever takes the LAST match loses!\n")

    diff = ask_choice("  Select difficulty", ["easy", "normal", "hard"]).lower()
    first = ask_choice("  Who goes first?", ["player", "computer"]).lower()

    remaining = TOTAL_MATCHES
    turn = "player" if first == "player" else "computer"

    while remaining > 0:
        print(f"\n{format_matches(remaining)}")
        limit = min(MAX_TAKE, remaining)

        if turn == "player":
            take = ask_int(f"  How many matches to draw (1-{limit})? ", minimum=1, maximum=limit)
            print(f"  You drew {take} match(es).")
            remaining -= take
            if remaining == 0:
                print(art.red("\n  You took the last match. You lose!"))
                return score_for(False, diff)
            turn = "computer"
        else:
            take = ai_move(remaining, difficulty=diff, max_take=MAX_TAKE)
            print(f"  Computer draws {take} match(es).")
            remaining -= take
            if remaining == 0:
                points = score_for(True, diff)
                print(art.green("\n  Computer took the last match! You win!"))
                print(f"  Victory on {diff.capitalize()} difficulty: {points} points.\n")
                return points
            turn = "player"

    return 0
