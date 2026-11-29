"""Mastermind — crack the secret 4-digit code using logic and feedback."""

from __future__ import annotations

import random

from arcade import art
from arcade.input_utils import ask

NAME = "Mastermind"
DESCRIPTION = "Crack the 4-digit secret code using logic and clues"

CODE_LENGTH = 4
DIGITS = "123456"
MAX_ATTEMPTS = 10


def generate_code(length: int = CODE_LENGTH, digits: str = DIGITS) -> str:
    """Generate a random secret code of given length from allowed digits.

    Args:
        length: Number of digits in the code. Defaults to 4.
        digits: String of allowed digit characters. Defaults to '123456'.

    Returns:
        The generated secret code as a string.
    """
    return "".join(random.choice(digits) for _ in range(length))


def evaluate_guess(secret: str, guess: str) -> tuple[int, int]:
    """Calculate exact (bulls) and partial (cows) matches between guess and secret.

    Args:
        secret: The secret code string.
        guess: The player's guess string.

    Returns:
        A tuple of (exact_matches, partial_matches).
    """
    if len(secret) != len(guess):
        raise ValueError("Secret and guess must be of equal length")

    exact = 0
    unmatched_secret: list[str] = []
    unmatched_guess: list[str] = []

    for s, g in zip(secret, guess, strict=True):
        if s == g:
            exact += 1
        else:
            unmatched_secret.append(s)
            unmatched_guess.append(g)

    partial = 0
    for g in unmatched_guess:
        if g in unmatched_secret:
            partial += 1
            unmatched_secret.remove(g)

    return exact, partial


def is_valid_guess(guess: str, length: int = CODE_LENGTH, digits: str = DIGITS) -> bool:
    """Validate whether the guess has the expected length and allowed digits.

    Args:
        guess: The player's input string.
        length: Expected length of the guess.
        digits: Allowed characters.

    Returns:
        True if valid, False otherwise.
    """
    return len(guess) == length and all(c in digits for c in guess)


def score_for(solved: bool, attempts_used: int, max_attempts: int = MAX_ATTEMPTS) -> int:
    """Calculate the score based on whether the code was cracked and attempts left.

    Args:
        solved: Whether the player correctly cracked the code.
        attempts_used: Number of attempts made by the player.
        max_attempts: Maximum allowed attempts.

    Returns:
        Integer score points.
    """
    if not solved:
        return 0
    remaining_bonus = max(0, max_attempts - attempts_used) * 8
    return 20 + remaining_bonus


def play() -> int:
    """Play a round of Mastermind against the computer.

    Returns:
        Points earned for cracking the code.
    """
    print(art.fit(art.MASTERMIND_BANNER, fallback_title="Mastermind").strip("\r\n"))
    print(f"  Guess the {CODE_LENGTH}-digit secret code using digits 1–6.")
    print("  Clues: Exact = right digit & place  ·  Near = right digit, wrong place.\n")

    secret = generate_code()

    for attempt in range(1, MAX_ATTEMPTS + 1):
        while True:
            raw = ask(f"  Attempt {attempt}/{MAX_ATTEMPTS}: ")
            guess = raw.strip()
            if is_valid_guess(guess):
                break
            print(art.yellow(f"  Invalid guess! Enter exactly {CODE_LENGTH} digits from {DIGITS[0]}–{DIGITS[-1]}."))

        exact, partial = evaluate_guess(secret, guess)
        if exact == CODE_LENGTH:
            score = score_for(solved=True, attempts_used=attempt)
            print(art.green(f"\n  Correct! You cracked the code {secret} in {attempt} attempts!"))
            print(art.green(f"  Score: {score} points."))
            return score

        exact_label = art.green(f"{exact} exact")
        near_label = art.yellow(f"{partial} near")
        print(f"  Clues: {exact_label}, {near_label}")

    print(art.red(f"\n  Game over! The secret code was {secret}."))
    return 0
