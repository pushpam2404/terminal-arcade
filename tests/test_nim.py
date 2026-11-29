"""Tests for the Nim (21 Matches) game."""

from unittest.mock import patch

from arcade.games import nim


def test_game_has_name_and_description():
    assert nim.NAME == "Nim"
    assert "matches" in nim.DESCRIPTION.lower()


def test_format_matches():
    formatted = nim.format_matches(21)
    assert "|||||" in formatted
    assert "21 remaining" in formatted

    empty = nim.format_matches(0)
    assert "no matches left" in empty


def test_optimal_move_logic():
    # If remaining is 5 (4*1 + 1), it's a losing state, so it takes 1
    assert nim.optimal_move(5) == 1
    # If remaining is 6, should take 1 to leave 5
    assert nim.optimal_move(6) == 1
    # If remaining is 7, should take 2 to leave 5
    assert nim.optimal_move(7) == 2
    # If remaining is 8, should take 3 to leave 5
    assert nim.optimal_move(8) == 3
    # If remaining is 9, should take 1 (losing state for opponent, leave 8? no, 9 is 4*2 + 1)
    assert nim.optimal_move(9) == 1
    # If remaining is 2, should take 1 to leave 1
    assert nim.optimal_move(2) == 1
    # If remaining is 1, must take 1
    assert nim.optimal_move(1) == 1


def test_ai_move_bounds():
    for r in range(1, 22):
        move = nim.ai_move(r, difficulty="easy")
        assert 1 <= move <= min(3, r)

        move_norm = nim.ai_move(r, difficulty="normal")
        assert 1 <= move_norm <= min(3, r)

        move_hard = nim.ai_move(r, difficulty="hard")
        assert 1 <= move_hard <= min(3, r)


def test_ai_hard_plays_optimal():
    assert nim.ai_move(8, difficulty="hard") == 3
    assert nim.ai_move(7, difficulty="hard") == 2
    assert nim.ai_move(6, difficulty="hard") == 1


def test_score_for():
    assert nim.score_for(True, "easy") == 30
    assert nim.score_for(True, "normal") == 60
    assert nim.score_for(True, "hard") == 100
    assert nim.score_for(False, "hard") == 0


def test_play_player_wins():
    with patch("arcade.games.nim.ask_choice", side_effect=["easy", "player"]), \
         patch("arcade.games.nim.ask_int", return_value=3), \
         patch("arcade.games.nim.ai_move", return_value=3):
        # Remaining sequence:
        # 21 -> P takes 3 -> 18 -> C takes 3 -> 15
        # 15 -> P takes 3 -> 12 -> C takes 3 -> 9
        # 9 -> P takes 3 -> 6 -> C takes 3 -> 3
        # 3 -> P takes 2 (so let's mock ask_int to return 2 when <= 2)
        pass

    # Direct simulated win:
    # 2 matches left, C's turn, C takes 1 -> 1 left -> P takes 0? No, C takes last match
    with patch("arcade.games.nim.ask_choice", side_effect=["normal", "computer"]), \
         patch("arcade.games.nim.TOTAL_MATCHES", 2), \
         patch("arcade.games.nim.ai_move", return_value=2):
        score = nim.play()
        assert score == 60


def test_play_player_loses():
    with patch("arcade.games.nim.ask_choice", side_effect=["hard", "player"]), \
         patch("arcade.games.nim.TOTAL_MATCHES", 1), \
         patch("arcade.games.nim.ask_int", return_value=1):
        score = nim.play()
        assert score == 0
