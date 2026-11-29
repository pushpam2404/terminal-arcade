"""Tests for the Simon sequence memory game."""

from unittest.mock import patch

from arcade.games import simon


def test_game_has_name_and_description():
    assert simon.NAME == "Simon"
    assert "sequence" in simon.DESCRIPTION.lower()


def test_format_signal():
    assert "RED" in simon.format_signal("1")
    assert "GREEN" in simon.format_signal("2")
    assert "BLUE" in simon.format_signal("3")
    assert "YELLOW" in simon.format_signal("4")


def test_format_sequence():
    formatted = simon.format_sequence(["1", "2"])
    assert "RED" in formatted
    assert "GREEN" in formatted
    assert "->" in formatted


def test_parse_player_sequence_numeric_spaced():
    assert simon.parse_player_sequence("1 2 3") == ["1", "2", "3"]
    assert simon.parse_player_sequence(" 4  1 ") == ["4", "1"]


def test_parse_player_sequence_numeric_continuous():
    assert simon.parse_player_sequence("1234") == ["1", "2", "3", "4"]
    assert simon.parse_player_sequence("21") == ["2", "1"]


def test_parse_player_sequence_letters_and_words():
    assert simon.parse_player_sequence("r g b y") == ["1", "2", "3", "4"]
    assert simon.parse_player_sequence("rgb") == ["1", "2", "3"]
    assert simon.parse_player_sequence("red green") == ["1", "2"]


def test_parse_player_sequence_invalid():
    assert simon.parse_player_sequence("xyz") == []
    assert simon.parse_player_sequence("1 9 3") == []


def test_score_for():
    assert simon.score_for(0) == 0
    # Round 1 = 15
    assert simon.score_for(1) == 15
    # Round 1 + Round 2 = 15 + 30 = 45
    assert simon.score_for(2) == 45
    # Round 1 + 2 + 3 = 15 + 30 + 45 = 90
    assert simon.score_for(3) == 90


def test_play_clears_two_rounds_then_fails():
    with patch("arcade.games.simon.pause"), \
         patch("time.sleep"), \
         patch("random.choice", side_effect=["1", "2", "3"]), \
         patch("arcade.games.simon.ask", side_effect=["1", "1 2", "wrong"]):
        score = simon.play()
        assert score == 45


def test_play_fails_on_first_round():
    with patch("arcade.games.simon.pause"), \
         patch("time.sleep"), \
         patch("random.choice", return_value="1"), \
         patch("arcade.games.simon.ask", return_value="4"):
        score = simon.play()
        assert score == 0
