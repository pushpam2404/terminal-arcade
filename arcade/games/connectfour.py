"""Connect Four (Four in a Row).

Drop discs into a vertical grid to connect four in a row horizontally,
vertically, or diagonally before the computer does.
"""

from __future__ import annotations

import random

from arcade import art
from arcade.input_utils import ask

NAME = "Connect Four"
DESCRIPTION = "Drop tokens to connect four in a row before the computer"

ROWS = 6
COLS = 7
EMPTY = " "
PLAYER_PIECE = "X"
COMPUTER_PIECE = "O"


def create_board() -> list[list[str]]:
    """Create and return a new empty 6x7 Connect Four board.

    Returns:
        A 2D list of size ROWS x COLS filled with EMPTY spaces.
    """
    return [[EMPTY for _ in range(COLS)] for _ in range(ROWS)]


def is_valid_location(board: list[list[str]], col: int) -> bool:
    """Check if a column has at least one open slot.

    Args:
        board: 2D grid of size ROWS x COLS.
        col: 0-indexed column index.

    Returns:
        True if the top cell of the column is empty, False otherwise.
    """
    if col < 0 or col >= COLS:
        return False
    return board[0][col] == EMPTY


def get_valid_locations(board: list[list[str]]) -> list[int]:
    """Return all column indices that still have open slots.

    Args:
        board: 2D grid of size ROWS x COLS.

    Returns:
        Sorted list of available column indices.
    """
    return [col for col in range(COLS) if is_valid_location(board, col)]


def get_next_open_row(board: list[list[str]], col: int) -> int | None:
    """Find the lowest available row in a given column.

    Pieces drop to the bottom by gravity.

    Args:
        board: 2D grid of size ROWS x COLS.
        col: 0-indexed column index.

    Returns:
        Row index where the piece will land, or None if the column is full.
    """
    for r in range(ROWS - 1, -1, -1):
        if board[r][col] == EMPTY:
            return r
    return None


def drop_piece(board: list[list[str]], row: int, col: int, piece: str) -> None:
    """Place a piece on the board at the given row and column.

    Args:
        board: 2D grid of size ROWS x COLS.
        row: Row index.
        col: Column index.
        piece: The piece identifier ("X" or "O").
    """
    board[row][col] = piece


def winning_move(board: list[list[str]], piece: str) -> bool:
    """Check if the specified piece has 4 consecutive items anywhere on the board.

    Checks horizontal, vertical, and both diagonal directions.

    Args:
        board: 2D grid of size ROWS x COLS.
        piece: The piece to check ("X" or "O").

    Returns:
        True if a 4-in-a-row is detected, False otherwise.
    """
    # Horizontal check
    for r in range(ROWS):
        for c in range(COLS - 3):
            if (
                board[r][c] == piece
                and board[r][c + 1] == piece
                and board[r][c + 2] == piece
                and board[r][c + 3] == piece
            ):
                return True

    # Vertical check
    for c in range(COLS):
        for r in range(ROWS - 3):
            if (
                board[r][c] == piece
                and board[r + 1][c] == piece
                and board[r + 2][c] == piece
                and board[r + 3][c] == piece
            ):
                return True

    # Positively sloped diagonals (up and right: bottom-left to top-right)
    for r in range(3, ROWS):
        for c in range(COLS - 3):
            if (
                board[r][c] == piece
                and board[r - 1][c + 1] == piece
                and board[r - 2][c + 2] == piece
                and board[r - 3][c + 3] == piece
            ):
                return True

    # Negatively sloped diagonals (down and right: top-left to bottom-right)
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            if (
                board[r][c] == piece
                and board[r + 1][c + 1] == piece
                and board[r + 2][c + 2] == piece
                and board[r + 3][c + 3] == piece
            ):
                return True

    return False


def is_board_full(board: list[list[str]]) -> bool:
    """Check whether every slot on the board is occupied.

    Args:
        board: 2D grid of size ROWS x COLS.

    Returns:
        True if no open columns remain, False otherwise.
    """
    return len(get_valid_locations(board)) == 0


def find_best_move(
    board: list[list[str]],
    ai_piece: str = COMPUTER_PIECE,
    player_piece: str = PLAYER_PIECE,
) -> int:
    """Determine the optimal move for the AI opponent.

    1. Play an immediate winning move if available.
    2. Block player's immediate winning move.
    3. Prefer center column (col 3).
    4. Prefer adjacent columns (2 and 4).
    5. Pick among remaining available columns.

    Args:
        board: 2D grid of size ROWS x COLS.
        ai_piece: AI disc identifier. Defaults to COMPUTER_PIECE ("O").
        player_piece: Player disc identifier. Defaults to PLAYER_PIECE ("X").

    Returns:
        Column index for the AI to play.
    """
    valid_cols = get_valid_locations(board)
    if not valid_cols:
        return 0

    # 1. Immediate win
    for col in valid_cols:
        row = get_next_open_row(board, col)
        if row is not None:
            board[row][col] = ai_piece
            if winning_move(board, ai_piece):
                board[row][col] = EMPTY
                return col
            board[row][col] = EMPTY

    # 2. Block player win
    for col in valid_cols:
        row = get_next_open_row(board, col)
        if row is not None:
            board[row][col] = player_piece
            if winning_move(board, player_piece):
                board[row][col] = EMPTY
                return col
            board[row][col] = EMPTY

    # 3. Positional preference: center outward
    preference = [3, 2, 4, 1, 5, 0, 6]
    for col in preference:
        if col in valid_cols:
            return col

    return random.choice(valid_cols)


def format_board(board: list[list[str]]) -> str:
    """Render the Connect Four grid with column dividers and colored tokens.

    Args:
        board: 2D grid of size ROWS x COLS.

    Returns:
        Formatted multi-line string ready for display.
    """
    lines: list[str] = []
    lines.append("  +---+---+---+---+---+---+---+")
    for r, row in enumerate(board):
        cells: list[str] = []
        for cell in row:
            if cell == PLAYER_PIECE:
                cells.append(art.red(art.bold(f" {cell} ")))
            elif cell == COMPUTER_PIECE:
                cells.append(art.yellow(art.bold(f" {cell} ")))
            else:
                cells.append("   ")
        lines.append("  |" + "|".join(cells) + "|")
        if r < ROWS - 1:
            lines.append("  +---+---+---+---+---+---+---+")
    lines.append("  +---+---+---+---+---+---+---+")
    lines.append("    1   2   3   4   5   6   7  ")
    return "\n".join(lines)


def score_for(won: bool, turns: int) -> int:
    """Calculate the player's score for a completed game.

    Args:
        won: Whether the player won the game.
        turns: How many moves the player took to win.

    Returns:
        Points awarded, or 0 if player lost or drew.
    """
    if not won:
        return 0
    return max(10, 100 - (turns - 1) * 5)


def play() -> int:
    """Run one interactive game of Connect Four against the computer.

    Returns:
        The score achieved by the player.
    """
    print(art.CONNECTFOUR_BANNER)
    print("  Connect four of your discs ('X') in a row horizontally, vertically,")
    print("  or diagonally before the computer ('O') does!\n")

    board = create_board()
    turns = 0

    while True:
        print(format_board(board))
        print()
        valid_cols = get_valid_locations(board)
        if not valid_cols:
            print(art.yellow("\n  The board is full! It's a draw.\n"))
            return 0

        valid_display = [str(c + 1) for c in valid_cols]
        while True:
            col_str = ask(f"  Choose a column ({', '.join(valid_display)}):").strip()
            if col_str.isdigit() and int(col_str) in [c + 1 for c in valid_cols]:
                col = int(col_str) - 1
                break
            print(
                art.red(
                    f"  Invalid column. Please pick an open column from {', '.join(valid_display)}."
                )
            )

        row = get_next_open_row(board, col)
        if row is None:
            continue
        drop_piece(board, row, col, PLAYER_PIECE)
        turns += 1

        if winning_move(board, PLAYER_PIECE):
            print(f"\n{format_board(board)}\n")
            score = score_for(True, turns)
            print(art.green(art.bold(f"  Four in a row! You win in {turns} turns!")))
            print(art.green(f"  Score: {score} points.\n"))
            return score

        if is_board_full(board):
            print(f"\n{format_board(board)}\n")
            print(art.yellow("  The board is full! It's a draw.\n"))
            return 0

        ai_col = find_best_move(board)
        ai_row = get_next_open_row(board, ai_col)
        if ai_row is not None:
            drop_piece(board, ai_row, ai_col, COMPUTER_PIECE)
            print(art.dim(f"  Computer drops disc into column {ai_col + 1}."))

            if winning_move(board, COMPUTER_PIECE):
                print(f"\n{format_board(board)}\n")
                print(art.red(art.bold("  Computer connected four! Better luck next time.\n")))
                return 0

            if is_board_full(board):
                print(f"\n{format_board(board)}\n")
                print(art.yellow("  The board is full! It's a draw.\n"))
                return 0
