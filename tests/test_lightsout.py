"""Tests for Lights Out puzzle game."""

from unittest.mock import patch

from arcade.games import lightsout
from arcade.games.lightsout import (
    calculate_score,
    create_empty_grid,
    generate_solvable_puzzle,
    is_cleared,
    parse_move,
    render_grid,
    toggle,
)


def test_create_empty_grid():
    grid = create_empty_grid(3)
    assert len(grid) == 3
    assert len(grid[0]) == 3
    assert is_cleared(grid)


def test_toggle_center():
    grid = create_empty_grid(3)
    toggle(grid, 1, 1)
    # Center and 4 neighbors toggled
    assert grid[1][1] is True
    assert grid[0][1] is True
    assert grid[2][1] is True
    assert grid[1][0] is True
    assert grid[1][2] is True
    # Corners stay off
    assert grid[0][0] is False
    assert grid[0][2] is False
    assert grid[2][0] is False
    assert grid[2][2] is False


def test_toggle_corner():
    grid = create_empty_grid(3)
    toggle(grid, 0, 0)
    assert grid[0][0] is True
    assert grid[0][1] is True
    assert grid[1][0] is True
    assert grid[2][2] is False


def test_generate_solvable_puzzle():
    grid, par = generate_solvable_puzzle(3, moves_count=3)
    assert not is_cleared(grid)
    assert par >= 1


def test_parse_move():
    assert parse_move("A1", 3) == (0, 0)
    assert parse_move("b2", 3) == (1, 1)
    assert parse_move("C3", 3) == (2, 2)
    assert parse_move("D1", 3) is None
    assert parse_move("A4", 3) is None
    assert parse_move("XYZ", 3) is None
    assert parse_move("", 3) is None


def test_render_grid():
    grid = create_empty_grid(2)
    lines = render_grid(grid)
    assert len(lines) == 6  # header + top + row0 + mid + row1 + bot
    assert "A" in lines[2]
    assert "B" in lines[4]


def test_calculate_score():
    assert calculate_score("easy", 4, 4) == 100
    assert calculate_score("easy", 10, 4) < 100
    assert calculate_score("hard", 8, 8) == 350


def test_play_instant_quit():
    with (
        patch("arcade.games.lightsout.ask_choice", return_value="easy"),
        patch("arcade.games.lightsout.ask", return_value="quit"),
    ):
        score = lightsout.play()
        assert score == 0


def test_play_solve_puzzle():
    with (
        patch("arcade.games.lightsout.ask_choice", return_value="easy"),
        patch("arcade.games.lightsout.generate_solvable_puzzle") as mock_puzzle,
        patch("arcade.games.lightsout.ask", side_effect=["A1"]),
    ):
        # Grid where toggling A1 solves it
        single_lit_grid = create_empty_grid(3)
        toggle(single_lit_grid, 0, 0)
        mock_puzzle.return_value = (single_lit_grid, 1)

        score = lightsout.play()
        assert score > 0
