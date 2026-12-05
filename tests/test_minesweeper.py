"""Tests for Minesweeper game."""

from unittest.mock import patch

from arcade.games import minesweeper
from arcade.games.minesweeper import MinesweeperBoard, parse_command


def test_parse_command_valid():
    assert parse_command("A1", 6) == ("reveal", (0, 0))
    assert parse_command("f b3", 6) == ("flag", (1, 2))
    assert parse_command("FLAG F6", 6) == ("flag", (5, 5))


def test_parse_command_invalid():
    assert parse_command("", 6) is None
    assert parse_command("Z1", 6) is None
    assert parse_command("A0", 6) is None
    assert parse_command("A7", 6) is None
    assert parse_command("X A1", 6) is None


def test_flood_fill_and_win():
    board = MinesweeperBoard(size=4, num_mines=1)
    board.mines = {(3, 3)}
    board._placed = True

    assert board.reveal((0, 0)) is True
    assert board.is_won is True


def test_hit_mine_loses():
    board = MinesweeperBoard(size=4, num_mines=1)
    board.mines = {(1, 1)}
    board._placed = True

    assert board.reveal((1, 1)) is False
    assert board.exploded is True
    assert board.is_won is False


def test_toggle_flag():
    board = MinesweeperBoard(size=4, num_mines=1)
    assert board.toggle_flag((0, 0)) is True
    assert (0, 0) in board.flagged
    assert board.toggle_flag((0, 0)) is True
    assert (0, 0) not in board.flagged


def test_play_instant_quit():
    with (
        patch("arcade.games.minesweeper.ask_choice", return_value="easy"),
        patch("arcade.games.minesweeper.ask", return_value="quit"),
    ):
        assert minesweeper.play() == 0
