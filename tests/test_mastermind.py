"""Tests for the Mastermind code-breaking game."""

from __future__ import annotations

from unittest.mock import patch

import pytest

from arcade.games import mastermind


def test_game_has_name_and_description() -> None:
    """Verify standard game metadata exports."""
    assert mastermind.NAME == "Mastermind"
    assert len(mastermind.DESCRIPTION) > 5


def test_generate_code_length_and_digits() -> None:
    """Generated codes must match expected length and character set."""
    code = mastermind.generate_code()
    assert len(code) == 4
    assert all(c in "123456" for c in code)

    custom = mastermind.generate_code(length=6, digits="0123456789")
    assert len(custom) == 6
    assert all(c in "0123456789" for c in custom)


def test_is_valid_guess() -> None:
    """Validate 4-digit strings from 1 to 6."""
    assert mastermind.is_valid_guess("1234") is True
    assert mastermind.is_valid_guess("6666") is True
    assert mastermind.is_valid_guess("123") is False
    assert mastermind.is_valid_guess("12345") is False
    assert mastermind.is_valid_guess("1237") is False
    assert mastermind.is_valid_guess("abcd") is False


def test_evaluate_guess_all_exact() -> None:
    """A completely matching guess yields 4 exact and 0 partial."""
    assert mastermind.evaluate_guess("1234", "1234") == (4, 0)


def test_evaluate_guess_no_matches() -> None:
    """A guess with none of the secret digits yields (0, 0)."""
    assert mastermind.evaluate_guess("1234", "5656") == (0, 0)


def test_evaluate_guess_all_partial() -> None:
    """All digits correct but all in wrong positions yields (0, 4)."""
    assert mastermind.evaluate_guess("1234", "4321") == (0, 4)


def test_evaluate_guess_mixed() -> None:
    """Position 1 is exact (1), positions 2 and 3 are transposed (3 and 2), position 4 is wrong (5)."""
    assert mastermind.evaluate_guess("1234", "1325") == (1, 2)


def test_evaluate_guess_duplicates_handled_correctly() -> None:
    """Duplicate digits must not be credited multiple times."""
    # Secret has two 1s, guess has four 1s -> exactly 2 matches
    assert mastermind.evaluate_guess("1122", "1111") == (2, 0)

    # Secret has two 1s, guess has one 1 in wrong spot -> 0 exact, 1 partial
    assert mastermind.evaluate_guess("1122", "3415") == (0, 1)

    # 1122 vs 2211 -> 0 exact, 4 partial
    assert mastermind.evaluate_guess("1122", "2211") == (0, 4)


def test_evaluate_guess_length_mismatch_raises() -> None:
    """Mismatched string lengths must raise ValueError."""
    with pytest.raises(ValueError, match="equal length"):
        mastermind.evaluate_guess("1234", "123")


def test_score_calculation() -> None:
    """Scoring grants bonuses for fewer attempts used."""
    assert mastermind.score_for(solved=False, attempts_used=5) == 0
    # Attempt 1: 20 + (9 * 8) = 92
    assert mastermind.score_for(solved=True, attempts_used=1) == 92
    # Attempt 5: 20 + (5 * 8) = 60
    assert mastermind.score_for(solved=True, attempts_used=5) == 60
    # Attempt 10: 20 + (0 * 8) = 20
    assert mastermind.score_for(solved=True, attempts_used=10) == 20


def test_play_successful_crack(capsys) -> None:
    """Simulate user cracking the code on attempt 2."""
    with (
        patch("arcade.games.mastermind.generate_code", return_value="1234"),
        patch("arcade.games.mastermind.ask", side_effect=["1111", "1234"]),
    ):
        score = mastermind.play()
        assert score == 84
        out = capsys.readouterr().out
        assert "Correct! You cracked the code 1234 in 2 attempts!" in out


def test_play_retries_invalid_guess(capsys) -> None:
    """Invalid input is warned and reprompted."""
    with (
        patch("arcade.games.mastermind.generate_code", return_value="1234"),
        patch("arcade.games.mastermind.ask", side_effect=["invalid", "9999", "1234"]),
    ):
        score = mastermind.play()
        assert score == 92
        out = capsys.readouterr().out
        assert "Invalid guess!" in out


def test_play_exhausts_attempts(capsys) -> None:
    """Game over after 10 failed attempts awards 0 points."""
    with (
        patch("arcade.games.mastermind.generate_code", return_value="1234"),
        patch("arcade.games.mastermind.ask", side_effect=["5555"] * 10),
    ):
        score = mastermind.play()
        assert score == 0
        out = capsys.readouterr().out
        assert "Game over! The secret code was 1234." in out
