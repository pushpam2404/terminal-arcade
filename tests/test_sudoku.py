"""Tests for Mini Sudoku game."""

from unittest.mock import patch

from arcade.games import sudoku
from arcade.games.sudoku import generate_puzzle, is_solved, is_valid_move, parse_entry, solve_board


def test_solve_and_validate_board():
    board = [[0] * 4 for _ in range(4)]
    assert solve_board(board) is True
    assert is_solved(board) is True


def test_generate_puzzle_has_holes():
    puzzle, solution = generate_puzzle(holes=6)
    assert is_solved(solution) is True
    zeros = sum(1 for r in puzzle for v in r if v == 0)
    assert zeros == 6


def test_is_valid_move_detects_conflicts():
    board = [
        [1, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ]
    assert is_valid_move(board, 0, 1, 1) is False
    assert is_valid_move(board, 1, 0, 1) is False
    assert is_valid_move(board, 1, 1, 1) is False
    assert is_valid_move(board, 1, 1, 2) is True


def test_parse_entry():
    assert parse_entry("A1 3") == (0, 0, 3)
    assert parse_entry("d4 1") == (3, 3, 1)
    assert parse_entry("E1 2") is None
    assert parse_entry("A1 5") is None
    assert parse_entry("bad") is None


def test_play_instant_quit():
    with (
        patch("arcade.games.sudoku.ask_choice", return_value="easy"),
        patch("arcade.games.sudoku.ask", return_value="quit"),
    ):
        assert sudoku.play() == 0
