"""Tests for the Blackjack game module."""

from __future__ import annotations

from unittest.mock import patch

from arcade.games import blackjack


def test_game_has_name_and_description() -> None:
    """Verify standard game metadata exports."""
    assert blackjack.NAME == "Blackjack"
    assert len(blackjack.DESCRIPTION) > 5


def test_deck_creation_has_52_cards() -> None:
    """A standard deck must contain 52 unique rank-suit pairs."""
    deck = blackjack.create_deck()
    assert len(deck) == 52
    assert len(set(deck)) == 52


def test_card_values() -> None:
    """Test standard card values including face cards and aces."""
    assert blackjack.card_value(("2", "♠")) == 2
    assert blackjack.card_value(("9", "♥")) == 9
    assert blackjack.card_value(("10", "♦")) == 10
    assert blackjack.card_value(("J", "♣")) == 10
    assert blackjack.card_value(("Q", "♠")) == 10
    assert blackjack.card_value(("K", "♥")) == 10
    assert blackjack.card_value(("A", "♦")) == 11


def test_hand_value_without_aces() -> None:
    """Calculate hand value with no aces."""
    hand = [("10", "♠"), ("7", "♥")]
    assert blackjack.hand_value(hand) == 17

    bust_hand = [("10", "♠"), ("8", "♥"), ("5", "♦")]
    assert blackjack.hand_value(bust_hand) == 23


def test_hand_value_with_aces_soft_and_hard() -> None:
    """Aces start at 11 and demote to 1 to prevent busting."""
    soft_19 = [("A", "♠"), ("8", "♥")]
    assert blackjack.hand_value(soft_19) == 19

    # Ace demotes to 1: 11 + 8 + 5 = 24 -> 1 + 8 + 5 = 14
    hard_14 = [("A", "♠"), ("8", "♥"), ("5", "♦")]
    assert blackjack.hand_value(hard_14) == 14

    # Two aces: 11 + 1 = 12
    two_aces = [("A", "♠"), ("A", "♥")]
    assert blackjack.hand_value(two_aces) == 12

    # Two aces + 9 = 1 + 11 + 9 = 21
    two_aces_nine = [("A", "♠"), ("A", "♥"), ("9", "♦")]
    assert blackjack.hand_value(two_aces_nine) == 21


def test_is_blackjack() -> None:
    """Natural blackjack requires exactly 2 cards totaling 21."""
    assert blackjack.is_blackjack([("A", "♠"), ("K", "♥")]) is True
    assert blackjack.is_blackjack([("A", "♦"), ("10", "♣")]) is True
    # 3 cards totaling 21 is NOT natural blackjack
    assert blackjack.is_blackjack([("7", "♠"), ("7", "♥"), ("7", "♦")]) is False
    assert blackjack.is_blackjack([("10", "♠"), ("9", "♥")]) is False


def test_is_bust() -> None:
    """Identify hands exceeding 21."""
    assert blackjack.is_bust([("10", "♠"), ("K", "♥")]) is False
    assert blackjack.is_bust([("10", "♠"), ("K", "♥"), ("2", "♦")]) is True


def test_format_card_and_hand() -> None:
    """Card and hand formatting for terminal display."""
    card = ("10", "♠")
    assert blackjack.format_card(card) == "[10♠]"

    hand = [("A", "♠"), ("K", "♥")]
    rendered = blackjack.format_hand(hand)
    assert "[A♠] [K♥]" in rendered
    assert "(Total: 21)" in rendered

    hidden = blackjack.format_hand(hand, hide_first=True)
    assert "[??] [K♥]" in hidden


def test_score_calculation() -> None:
    """Points calculation based on victory, blackjack, and streaks."""
    assert blackjack.score_for(player_won=False) == 0
    assert blackjack.score_for(player_won=True) == 100
    assert blackjack.score_for(player_won=True, natural_blackjack=True) == 150
    assert blackjack.score_for(player_won=True, streak=2) == 200
    assert blackjack.score_for(player_won=True, natural_blackjack=True, streak=3) == 450


def test_play_natural_blackjack(capsys) -> None:
    """Player natural blackjack awards 150 points without further prompt."""
    deck = [
        ("9", "♦"),   # Dealer card 2
        ("8", "♣"),   # Dealer card 1
        ("K", "♥"),   # Player card 2
        ("A", "♠"),   # Player card 1
    ]
    with patch("arcade.games.blackjack.create_deck", return_value=deck):
        score = blackjack.play()
        assert score == 150
        out = capsys.readouterr().out
        assert "Blackjack! You win!" in out


def test_play_player_stands_and_wins(capsys) -> None:
    """Player stands on 20, dealer draws to 18 and player wins."""
    deck = [
        ("2", "♦"),   # Dealer hit: 8 + 8 + 2 = 18
        ("8", "♦"),   # Dealer card 2: 8 + 8 = 16 (must hit)
        ("8", "♣"),   # Dealer card 1
        ("K", "♥"),   # Player card 2: 10 + 10 = 20
        ("10", "♠"),  # Player card 1
    ]
    with (
        patch("arcade.games.blackjack.create_deck", return_value=deck),
        patch("arcade.games.blackjack.ask_choice", return_value="s"),
    ):
        score = blackjack.play()
        assert score == 100
        out = capsys.readouterr().out
        assert "You win! (20 vs 18)" in out


def test_play_player_hits_and_busts(capsys) -> None:
    """Player hits on 16, draws 10 and busts."""
    deck = [
        ("10", "♦"),  # Player hit card: 16 + 10 = 26 (bust)
        ("9", "♦"),   # Dealer card 2
        ("8", "♣"),   # Dealer card 1
        ("6", "♥"),   # Player card 2: 10 + 6 = 16
        ("10", "♠"),  # Player card 1
    ]
    with (
        patch("arcade.games.blackjack.create_deck", return_value=deck),
        patch("arcade.games.blackjack.ask_choice", return_value="h"),
    ):
        score = blackjack.play()
        assert score == 0
        out = capsys.readouterr().out
        assert "Bust! You exceeded 21" in out
