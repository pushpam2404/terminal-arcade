"""Tests for Yahtzee (Dice Poker) game."""

from unittest.mock import patch

from arcade.games import yahtzee


def test_game_has_name_and_description():
    assert yahtzee.NAME == "Yahtzee"
    assert "dice" in yahtzee.DESCRIPTION.lower()


def test_format_dice():
    formatted = yahtzee.format_dice([1, 2, 3, 4, 5])
    assert "1:[ . ]" in formatted
    assert "2:[ : ]" in formatted
    assert "5:[:.:]" in formatted


def test_score_hand_three_of_a_kind():
    assert yahtzee.score_hand([3, 3, 3, 1, 2], "three_of_a_kind") == 12
    assert yahtzee.score_hand([3, 3, 2, 1, 2], "three_of_a_kind") == 0


def test_score_hand_four_of_a_kind():
    assert yahtzee.score_hand([5, 5, 5, 5, 2], "four_of_a_kind") == 22
    assert yahtzee.score_hand([5, 5, 5, 1, 2], "four_of_a_kind") == 0


def test_score_hand_full_house():
    assert yahtzee.score_hand([2, 2, 3, 3, 3], "full_house") == 25
    assert yahtzee.score_hand([6, 6, 6, 6, 6], "full_house") == 25
    assert yahtzee.score_hand([2, 2, 2, 3, 4], "full_house") == 0


def test_score_hand_small_straight():
    # 1-2-3-4
    assert yahtzee.score_hand([1, 2, 3, 4, 6], "small_straight") == 30
    # 2-3-4-5
    assert yahtzee.score_hand([2, 3, 4, 5, 2], "small_straight") == 30
    # 3-4-5-6
    assert yahtzee.score_hand([3, 4, 5, 6, 1], "small_straight") == 30
    # Not a straight
    assert yahtzee.score_hand([1, 2, 4, 5, 6], "small_straight") == 0


def test_score_hand_large_straight():
    assert yahtzee.score_hand([1, 2, 3, 4, 5], "large_straight") == 40
    assert yahtzee.score_hand([2, 3, 4, 5, 6], "large_straight") == 40
    assert yahtzee.score_hand([1, 2, 3, 4, 6], "large_straight") == 0


def test_score_hand_yahtzee():
    assert yahtzee.score_hand([4, 4, 4, 4, 4], "yahtzee") == 50
    assert yahtzee.score_hand([4, 4, 4, 4, 1], "yahtzee") == 0


def test_score_hand_chance():
    assert yahtzee.score_hand([1, 2, 3, 4, 5], "chance") == 15
    assert yahtzee.score_hand([6, 6, 6, 6, 6], "chance") == 30


def test_roll_dice():
    dice = yahtzee.roll_dice(5)
    assert len(dice) == 5
    assert all(1 <= d <= 6 for d in dice)


def test_play_simulation():
    with patch("arcade.games.yahtzee.roll_dice", side_effect=[
        [6, 6, 6, 6, 6],  # Round 1: Yahtzee
        [1, 2, 3, 4, 5],  # Round 2: Large straight
        [2, 2, 3, 3, 3],  # Round 3: Full house
    ]), \
    patch("arcade.games.yahtzee.ask", return_value=""), \
    patch("arcade.games.yahtzee.ask_choice", side_effect=[
        "6",  # Pick yahtzee (index 6 among initial 7)
        "5",  # Pick large_straight
        "3",  # Pick full_house
    ]):
        score = yahtzee.play()
        assert score == 50 + 40 + 25
