"""Wordle.

Guess the secret five-letter word in six tries. After each guess, colored
clues indicate whether each letter is in the correct position, elsewhere in
the word, or not in the word at all.
"""

from __future__ import annotations

import random
from collections import Counter

from arcade import art
from arcade.input_utils import ask

NAME = "Wordle"
DESCRIPTION = "Guess the secret 5-letter word in six tries with color clues"

WORD_LENGTH = 5
MAX_ATTEMPTS = 6

STATUS_CORRECT = "correct"
STATUS_PRESENT = "present"
STATUS_ABSENT = "absent"

WORDS = [
    "array",
    "async",
    "block",
    "break",
    "build",
    "cache",
    "class",
    "clean",
    "clone",
    "cloud",
    "codec",
    "const",
    "crash",
    "debug",
    "entry",
    "error",
    "event",
    "fetch",
    "field",
    "float",
    "graph",
    "index",
    "input",
    "logic",
    "macro",
    "merge",
    "model",
    "parse",
    "patch",
    "pixel",
    "print",
    "proxy",
    "query",
    "queue",
    "react",
    "regex",
    "route",
    "scale",
    "scope",
    "space",
    "shard",
    "shell",
    "shift",
    "slice",
    "stack",
    "state",
    "table",
    "token",
    "trace",
    "yield",
]


def evaluate_guess(guess: str, secret: str) -> list[str]:
    """Compare a 5-letter guess against the secret word with duplicate tracking.

    Uses standard two-pass matching:
    - Pass 1: exact matches are marked 'correct'.
    - Pass 2: remaining letters are marked 'present' if available in secret,
      otherwise 'absent'.

    Args:
        guess: A 5-letter guess (lowercase).
        secret: The secret 5-letter word (lowercase).

    Returns:
        List of 5 status strings ('correct', 'present', or 'absent').
    """
    guess = guess.lower()
    secret = secret.lower()
    result = [STATUS_ABSENT] * len(guess)

    secret_counts = Counter(secret)

    # Pass 1: Exact matches
    for i, (g, s) in enumerate(zip(guess, secret, strict=True)):
        if g == s:
            result[i] = STATUS_CORRECT
            secret_counts[g] -= 1

    # Pass 2: Present but misplaced
    for i, g in enumerate(guess):
        if result[i] != STATUS_CORRECT and secret_counts.get(g, 0) > 0:
            result[i] = STATUS_PRESENT
            secret_counts[g] -= 1

    return result


def format_cell(letter: str, status: str) -> str:
    """Format a single letter according to its feedback status.

    Args:
        letter: Single letter string.
        status: Feedback status ('correct', 'present', or 'absent').

    Returns:
        ANSI-styled letter representation.
    """
    char = letter.upper()
    if status == STATUS_CORRECT:
        return art.green(art.bold(f"[{char}]"))
    if status == STATUS_PRESENT:
        return art.yellow(art.bold(f"[{char}]"))
    return art.dim(f"[{char}]")


def format_guess(guess: str, feedback: list[str]) -> str:
    """Format an entire 5-letter guess with colored cells.

    Args:
        guess: The 5-letter word guessed.
        feedback: Status list from evaluate_guess.

    Returns:
        A space-separated row of styled letter cells.
    """
    return " ".join(format_cell(char, st) for char, st in zip(guess, feedback, strict=True))


def update_alphabet_status(
    alphabet_status: dict[str, str], guess: str, feedback: list[str]
) -> None:
    """Update keyboard letter statuses based on the latest guess.

    Priority order: correct > present > absent.

    Args:
        alphabet_status: Dict mapping lowercase letter to highest known status.
        guess: The 5-letter guess.
        feedback: Corresponding feedback statuses.
    """
    priority = {STATUS_CORRECT: 3, STATUS_PRESENT: 2, STATUS_ABSENT: 1}
    for char, st in zip(guess.lower(), feedback, strict=True):
        current_st = alphabet_status.get(char)
        if current_st is None or priority[st] > priority.get(current_st, 0):
            alphabet_status[char] = st


def format_keyboard(alphabet_status: dict[str, str]) -> str:
    """Render the 26-letter alphabet showing discovered clues.

    Args:
        alphabet_status: Dict mapping letter to status.

    Returns:
        Multi-line string rendering available and tested letters.
    """
    rows = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]
    formatted_rows: list[str] = []
    for row in rows:
        styled_row = []
        for char in row:
            st = alphabet_status.get(char.lower())
            if st == STATUS_CORRECT:
                styled_row.append(art.green(art.bold(char)))
            elif st == STATUS_PRESENT:
                styled_row.append(art.yellow(art.bold(char)))
            elif st == STATUS_ABSENT:
                styled_row.append(art.dim("."))
            else:
                styled_row.append(char)
        formatted_rows.append(" ".join(styled_row))
    return "\n".join(f"    {r}" for r in formatted_rows)


def score_for(solved: bool, attempts_used: int) -> int:
    """Calculate the player's score for a completed round.

    Args:
        solved: Whether the player correctly solved the secret word.
        attempts_used: Number of attempts used (1 to MAX_ATTEMPTS).

    Returns:
        Points awarded (120 for 1st attempt down to 20 for 6th), or 0 on failure.
    """
    if not solved:
        return 0
    return max(20, (MAX_ATTEMPTS - attempts_used + 1) * 20)


def play() -> int:
    """Run one round of Wordle.

    Returns:
        The score achieved by the player.
    """
    print(art.WORDLE_BANNER)
    print("  Guess the 5-letter secret word in 6 tries!")
    print(
        f"  Clues: {art.green('[A]')} = right spot, "
        f"{art.yellow('[A]')} = wrong spot, "
        f"{art.dim('[A]')} = not in word.\n"
    )

    secret = random.choice(WORDS)
    history: list[tuple[str, list[str]]] = []
    alphabet_status: dict[str, str] = {}

    for attempt in range(1, MAX_ATTEMPTS + 1):
        if history:
            print("  Guesses:")
            for prev_guess, prev_feedback in history:
                print(f"    {format_guess(prev_guess, prev_feedback)}")
            print()
            print("  Letters:")
            print(format_keyboard(alphabet_status))
            print()

        while True:
            raw = ask(f"  Attempt {attempt}/{MAX_ATTEMPTS}:").strip().lower()
            if len(raw) != WORD_LENGTH or not raw.isalpha():
                print(art.red(f"  Please enter a valid {WORD_LENGTH}-letter word (letters only)."))
                continue
            break

        feedback = evaluate_guess(raw, secret)
        history.append((raw, feedback))
        update_alphabet_status(alphabet_status, raw, feedback)

        if raw == secret:
            print(f"\n    {format_guess(raw, feedback)}")
            points = score_for(True, attempt)
            print(art.green(art.bold(f"\n  Splendid! You guessed '{secret}' in {attempt} tries!")))
            print(art.green(f"  Score: {points} points.\n"))
            return points

    print(f"\n    {format_guess(history[-1][0], history[-1][1])}")
    print(art.red(art.bold(f"\n  Out of attempts! The secret word was '{secret}'.\n")))
    return 0
