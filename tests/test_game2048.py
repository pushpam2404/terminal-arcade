"""Tests for 2048 puzzle game."""

from unittest.mock import patch

from arcade.games import game2048


def test_game_has_name_and_description():
    assert game2048.NAME == "2048"
    assert "2048" in game2048.DESCRIPTION


def test_create_board():
    b = game2048.create_board()
    assert len(b) == 4
    assert all(len(row) == 4 for row in b)
    assert all(cell == 0 for row in b for cell in row)


def test_spawn_tile():
    b = game2048.create_board()
    pos = game2048.spawn_tile(b)
    assert pos is not None
    r, c = pos
    assert b[r][c] in (2, 4)

    # Fill board completely
    full_board = [[2] * 4 for _ in range(4)]
    assert game2048.spawn_tile(full_board) is None


def test_slide_row_left():
    # Basic compress
    row, pts = game2048.slide_row_left([0, 2, 0, 2])
    assert row == [4, 0, 0, 0]
    assert pts == 4

    # Single merge per pair
    row2, pts2 = game2048.slide_row_left([2, 2, 2, 2])
    assert row2 == [4, 4, 0, 0]
    assert pts2 == 8

    # No merge when different
    row3, pts3 = game2048.slide_row_left([2, 4, 8, 16])
    assert row3 == [2, 4, 8, 16]
    assert pts3 == 0

    # Three of same kind: first two merge
    row4, pts4 = game2048.slide_row_left([4, 4, 4, 0])
    assert row4 == [8, 4, 0, 0]
    assert pts4 == 8


def test_move_left():
    b = [
        [2, 0, 0, 2],
        [4, 0, 4, 0],
        [0, 0, 0, 0],
        [8, 8, 8, 8],
    ]
    new_b, pts, changed = game2048.move(b, "a")
    assert changed is True
    assert pts == 4 + 8 + 32
    assert new_b[0] == [4, 0, 0, 0]
    assert new_b[1] == [8, 0, 0, 0]
    assert new_b[2] == [0, 0, 0, 0]
    assert new_b[3] == [16, 16, 0, 0]


def test_move_right():
    b = [
        [2, 0, 0, 2],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ]
    new_b, pts, changed = game2048.move(b, "d")
    assert changed is True
    assert pts == 4
    assert new_b[0] == [0, 0, 0, 4]


def test_move_up():
    b = [
        [2, 0, 0, 0],
        [2, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ]
    new_b, pts, changed = game2048.move(b, "w")
    assert changed is True
    assert pts == 4
    assert new_b[0][0] == 4
    assert new_b[1][0] == 0


def test_move_down():
    b = [
        [2, 0, 0, 0],
        [2, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ]
    new_b, pts, changed = game2048.move(b, "s")
    assert changed is True
    assert pts == 4
    assert new_b[3][0] == 4
    assert new_b[0][0] == 0


def test_can_move():
    # Empty cells available
    assert game2048.can_move([[0, 2, 4, 8], [16, 32, 64, 128], [2, 4, 8, 16], [32, 64, 128, 256]])

    # Full board but horizontal merge available
    b_horiz = [
        [2, 2, 4, 8],
        [16, 32, 64, 128],
        [2, 4, 8, 16],
        [32, 64, 128, 256],
    ]
    assert game2048.can_move(b_horiz)

    # Full board but vertical merge available
    b_vert = [
        [2, 4, 8, 16],
        [2, 32, 64, 128],
        [4, 8, 16, 32],
        [8, 16, 32, 64],
    ]
    assert game2048.can_move(b_vert)

    # Full board, completely locked
    b_locked = [
        [2, 4, 2, 4],
        [4, 2, 4, 2],
        [2, 4, 2, 4],
        [4, 2, 4, 2],
    ]
    assert not game2048.can_move(b_locked)


def test_format_board():
    b = game2048.create_board()
    b[0][0] = 2048
    formatted = game2048.format_board(b)
    assert "+-----+" in formatted
    assert "2048" in formatted


def test_play_quit():
    with patch("arcade.games.game2048.ask", return_value="q"):
        score = game2048.play()
        assert score >= 0
