"""Yahtzee (Dice Poker).

Roll five dice, hold the best combinations, and re-roll up to two times.
Score poker hands like Three of a Kind, Full House, Straights, and Yahtzee!
"""

from __future__ import annotations

import collections
import random

from arcade import art
from arcade.input_utils import ask, ask_choice

NAME = "Yahtzee"
DESCRIPTION = "Roll 5 dice, hold combinations, and score poker hands"

DICE_FACES: dict[int, str] = {
    1: "[ . ]",
    2: "[ : ]",
    3: "[ :.]",
    4: "[: :]",
    5: "[:.:]",
    6: "[:::]",
}

CATEGORIES: list[tuple[str, str]] = [
    ("three_of_a_kind", "Three of a Kind (Sum of all dice)"),
    ("four_of_a_kind", "Four of a Kind (Sum of all dice)"),
    ("full_house", "Full House (25 points)"),
    ("small_straight", "Small Straight (30 points)"),
    ("large_straight", "Large Straight (40 points)"),
    ("yahtzee", "Yahtzee (50 points)"),
    ("chance", "Chance (Sum of all dice)"),
]


def format_dice(dice: list[int]) -> str:
    """Format dice into visual ASCII boxes with index labels."""
    lines = []
    for idx, d in enumerate(dice, start=1):
        lines.append(f"{idx}:{DICE_FACES.get(d, '[?]')}")
    return "  " + "  ".join(lines)


def score_hand(dice: list[int], category: str) -> int:
    """Calculate the score for a five-dice roll under a specific category.

    Args:
        dice: List of 5 integer die values (1-6).
        category: The category identifier.

    Returns:
        Score earned.
    """
    counts = collections.Counter(dice)
    dice_sum = sum(dice)
    unique = sorted(set(dice))

    if category == "three_of_a_kind":
        return dice_sum if any(c >= 3 for c in counts.values()) else 0

    if category == "four_of_a_kind":
        return dice_sum if any(c >= 4 for c in counts.values()) else 0

    if category == "full_house":
        vals = sorted(counts.values())
        return 25 if vals in ([2, 3], [5]) else 0

    if category == "small_straight":
        # 4 consecutive values
        straights = [{1, 2, 3, 4}, {2, 3, 4, 5}, {3, 4, 5, 6}]
        return 30 if any(s.issubset(unique) for s in straights) else 0

    if category == "large_straight":
        # 5 consecutive values
        return 40 if unique in ([1, 2, 3, 4, 5], [2, 3, 4, 5, 6]) else 0

    if category == "yahtzee":
        return 50 if len(counts) == 1 else 0

    if category == "chance":
        return dice_sum

    return 0


def roll_dice(count: int = 5) -> list[int]:
    """Roll a specified number of 6-sided dice."""
    return [random.randint(1, 6) for _ in range(count)]


def play() -> int:
    """Run a 3-round game of Yahtzee.

    Returns:
        Total cumulative score.
    """
    print(getattr(art, "YAHTZEE_BANNER", art.banner(NAME)))
    print("  Roll 5 dice, re-roll chosen dice up to twice, and pick your category.")
    print("  Play 3 rounds to achieve the highest combined poker score!\n")

    available_cats = [c[0] for c in CATEGORIES]
    cat_names = dict(CATEGORIES)
    total_score = 0

    for round_num in range(1, 4):
        print(f"\n{art.bold(f'=== ROUND {round_num} OF 3 ===')}")
        dice = roll_dice(5)

        # Up to 2 re-rolls
        for roll_idx in range(1, 3):
            print(f"\n  Roll {roll_idx}: {format_dice(dice)}")
            ans = ask("  Enter die numbers to re-roll (e.g. '1 3 5', or press Enter to keep): ").strip()
            if not ans:
                break
            indices_to_reroll = []
            for token in ans.replace(",", " ").split():
                if token.isdigit() and 1 <= int(token) <= 5:
                    indices_to_reroll.append(int(token) - 1)
            if not indices_to_reroll:
                break
            for idx in set(indices_to_reroll):
                dice[idx] = random.randint(1, 6)

        print(f"\n  Final Roll: {format_dice(dice)}")

        print("\n  Available Categories:")
        for idx, cat_id in enumerate(available_cats, start=1):
            potential = score_hand(dice, cat_id)
            print(f"    {idx}. {cat_names[cat_id]:<36} (scores {potential} pts)")

        choice_idx = ask_choice(
            "  Select category number",
            [str(i) for i in range(1, len(available_cats) + 1)],
        )
        selected_cat = available_cats.pop(int(choice_idx) - 1)
        round_pts = score_hand(dice, selected_cat)
        total_score += round_pts
        print(art.green(f"  Scored {round_pts} points in {cat_names[selected_cat]}!"))
        print(f"  Current Total: {total_score} points.")

    print(art.bold(f"\n  Game Complete! Final Score: {total_score} points.\n"))
    return total_score
