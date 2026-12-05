"""Tests for Towers of Hanoi game."""

from unittest.mock import patch

from arcade.games import hanoi
from arcade.games.hanoi import create_pegs, is_won, move_disk, parse_move


def test_create_and_move_rules():
    pegs = create_pegs(3)
    assert pegs == [[3, 2, 1], [], []]
    assert move_disk(pegs, 0, 2) is True
    assert move_disk(pegs, 0, 2) is False  # larger (2) onto smaller (1)
    assert move_disk(pegs, 0, 1) is True
    assert move_disk(pegs, 2, 1) is True
    assert pegs == [[3], [2, 1], []]


def test_parse_move():
    assert parse_move("A C") == (0, 2)
    assert parse_move("bc") == (1, 2)
    assert parse_move("A D") is None
    assert parse_move("A") is None


def test_is_won():
    assert is_won([[], [], [3, 2, 1]], 3) is True
    assert is_won([[1], [], [3, 2]], 3) is False


def test_play_instant_quit():
    with (
        patch("arcade.games.hanoi.ask_choice", return_value="easy"),
        patch("arcade.games.hanoi.ask", return_value="quit"),
    ):
        assert hanoi.play() == 0
