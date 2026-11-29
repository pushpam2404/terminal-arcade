"""Unit tests for the Connect Four game."""

from arcade.games import connectfour


def test_game_has_name_and_description():
    assert connectfour.NAME == "Connect Four"
    assert "connect four" in connectfour.DESCRIPTION.lower()


def test_create_board_dimensions_and_initial_empty():
    board = connectfour.create_board()
    assert len(board) == connectfour.ROWS
    assert all(len(row) == connectfour.COLS for row in board)
    assert all(cell == connectfour.EMPTY for row in board for cell in row)


def test_drop_piece_and_gravity():
    board = connectfour.create_board()
    row = connectfour.get_next_open_row(board, 3)
    assert row == connectfour.ROWS - 1
    connectfour.drop_piece(board, row, 3, "X")
    assert board[connectfour.ROWS - 1][3] == "X"

    next_row = connectfour.get_next_open_row(board, 3)
    assert next_row == connectfour.ROWS - 2


def test_is_valid_location_and_full_column():
    board = connectfour.create_board()
    assert connectfour.is_valid_location(board, 0) is True
    assert connectfour.is_valid_location(board, -1) is False
    assert connectfour.is_valid_location(board, 7) is False

    # Fill column 0 completely
    for _ in range(connectfour.ROWS):
        r = connectfour.get_next_open_row(board, 0)
        assert r is not None
        connectfour.drop_piece(board, r, 0, "X")

    assert connectfour.is_valid_location(board, 0) is False
    assert connectfour.get_next_open_row(board, 0) is None


def test_get_valid_locations():
    board = connectfour.create_board()
    assert connectfour.get_valid_locations(board) == list(range(7))

    for _ in range(connectfour.ROWS):
        r = connectfour.get_next_open_row(board, 2)
        assert r is not None
        connectfour.drop_piece(board, r, 2, "X")

    assert connectfour.get_valid_locations(board) == [0, 1, 3, 4, 5, 6]


def test_horizontal_win():
    board = connectfour.create_board()
    assert connectfour.winning_move(board, "X") is False

    for c in range(4):
        connectfour.drop_piece(board, 5, c, "X")

    assert connectfour.winning_move(board, "X") is True
    assert connectfour.winning_move(board, "O") is False


def test_vertical_win():
    board = connectfour.create_board()
    for r in range(2, 6):
        connectfour.drop_piece(board, r, 1, "O")

    assert connectfour.winning_move(board, "O") is True
    assert connectfour.winning_move(board, "X") is False


def test_positive_diagonal_win():
    # Diagonal going up and right: (5,0), (4,1), (3,2), (2,3)
    board = connectfour.create_board()
    coords = [(5, 0), (4, 1), (3, 2), (2, 3)]
    for r, c in coords:
        connectfour.drop_piece(board, r, c, "X")

    assert connectfour.winning_move(board, "X") is True


def test_negative_diagonal_win():
    # Diagonal going down and right: (1,1), (2,2), (3,3), (4,4)
    board = connectfour.create_board()
    coords = [(1, 1), (2, 2), (3, 3), (4, 4)]
    for r, c in coords:
        connectfour.drop_piece(board, r, c, "O")

    assert connectfour.winning_move(board, "O") is True


def test_no_win_with_three_in_a_row():
    board = connectfour.create_board()
    for c in range(3):
        connectfour.drop_piece(board, 5, c, "X")
    assert connectfour.winning_move(board, "X") is False


def test_is_board_full():
    board = connectfour.create_board()
    assert connectfour.is_board_full(board) is False

    for r in range(connectfour.ROWS):
        for c in range(connectfour.COLS):
            board[r][c] = "X"

    assert connectfour.is_board_full(board) is True


def test_score_for():
    assert connectfour.score_for(False, 10) == 0
    assert connectfour.score_for(True, 1) == 100
    assert connectfour.score_for(True, 4) == 85
    assert connectfour.score_for(True, 25) == 10


def test_ai_takes_immediate_win():
    board = connectfour.create_board()
    # Give AI three in a row horizontally at the bottom: cols 0, 1, 2
    for c in range(3):
        connectfour.drop_piece(board, 5, c, connectfour.COMPUTER_PIECE)

    best_move = connectfour.find_best_move(board)
    assert best_move == 3


def test_ai_blocks_player_immediate_win():
    board = connectfour.create_board()
    # Give Player three in a row horizontally: cols 1, 2, 3
    for c in range(1, 4):
        connectfour.drop_piece(board, 5, c, connectfour.PLAYER_PIECE)

    best_move = connectfour.find_best_move(board)
    # AI should block at col 0 or col 4
    assert best_move in (0, 4)


def test_ai_prefers_center_column():
    board = connectfour.create_board()
    best_move = connectfour.find_best_move(board)
    assert best_move == 3


def test_format_board():
    board = connectfour.create_board()
    connectfour.drop_piece(board, 5, 3, "X")
    connectfour.drop_piece(board, 5, 4, "O")
    formatted = connectfour.format_board(board)
    assert "1   2   3   4   5   6   7" in formatted
    assert "X" in formatted
    assert "O" in formatted


def test_play_player_wins(monkeypatch):
    # Player plays col 1 repeatedly (4 times) while AI plays other cols
    # Cols 1, 1, 1, 1 (1-indexed for prompt)
    inputs = ["1", "1", "1", "1"]
    monkeypatch.setattr(connectfour, "ask", lambda prompt: inputs.pop(0))
    # Direct AI moves to col 6 (0-indexed 5) so it doesn't interfere
    monkeypatch.setattr(connectfour, "find_best_move", lambda b: 5)

    score = connectfour.play()
    assert score > 0
