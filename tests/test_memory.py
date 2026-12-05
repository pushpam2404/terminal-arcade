"""Tests for Memory Match game."""

from unittest.mock import patch

from arcade.games import memory
from arcade.games.memory import create_board, parse_pair, render_board


def test_create_board_has_8_pairs():
    board = create_board(seed=42)
    assert len(board) == 4
    flat = [cell for row in board for cell in row]
    assert len(flat) == 16
    for sym in memory.SYMBOLS:
        assert flat.count(sym) == 2


def test_parse_pair():
    assert parse_pair("A1 B2") == ((0, 0), (1, 1))
    assert parse_pair("d4 a1") == ((3, 3), (0, 0))
    assert parse_pair("A1 A1") is None
    assert parse_pair("E1 A1") is None
    assert parse_pair("A1") is None


def test_render_board():
    board = create_board(seed=1)
    lines = render_board(board, matched={(0, 0), (0, 1)})
    assert len(lines) == 10


def test_play_instant_quit():
    with patch("arcade.games.memory.ask", return_value="quit"):
        assert memory.play() == 0
