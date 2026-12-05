"""Tests for 15-Puzzle game."""

from unittest.mock import patch

from arcade.games import sliding15
from arcade.games.sliding15 import GOAL, create_board, is_solvable, move_tile


def test_goal_is_solvable():
    assert is_solvable(GOAL) is True


def test_create_board_is_solvable_and_not_goal():
    board = create_board(seed=7)
    assert board != GOAL
    assert is_solvable(board) is True


def test_move_tile():
    board = GOAL[:]
    assert move_tile(board, 15) is True
    assert board[-2:] == [0, 15]
    assert move_tile(board, 1) is False


def test_play_instant_quit():
    with patch("arcade.games.sliding15.ask", return_value="quit"):
        assert sliding15.play() == 0
