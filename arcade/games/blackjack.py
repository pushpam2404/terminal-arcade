"""Blackjack — get as close to 21 as possible without going over."""

from __future__ import annotations

import random

from arcade import art
from arcade.input_utils import ask_choice

NAME = "Blackjack"
DESCRIPTION = "Beat the dealer to 21 without going bust"

RANKS = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]
SUITS = ["♠", "♥", "♦", "♣"]


def create_deck() -> list[tuple[str, str]]:
    """Create a standard shuffled 52-card deck.

    Returns:
        A list of (rank, suit) tuples shuffled randomly.
    """
    deck = [(rank, suit) for suit in SUITS for rank in RANKS]
    random.shuffle(deck)
    return deck


def card_value(card: tuple[str, str]) -> int:
    """Return the base blackjack value of a card (Aces count as 11).

    Args:
        card: A tuple of (rank, suit).

    Returns:
        Integer value between 2 and 11.
    """
    rank = card[0]
    if rank in ("J", "Q", "K"):
        return 10
    if rank == "A":
        return 11
    return int(rank)


def hand_value(cards: list[tuple[str, str]]) -> int:
    """Calculate the best total value for a hand, treating Aces as 1 or 11.

    Args:
        cards: A list of (rank, suit) card tuples.

    Returns:
        The highest valid blackjack hand total <= 21, or lowest bust total.
    """
    total = sum(card_value(c) for c in cards)
    num_aces = sum(1 for c in cards if c[0] == "A")

    while total > 21 and num_aces > 0:
        total -= 10
        num_aces -= 1

    return total


def is_blackjack(cards: list[tuple[str, str]]) -> bool:
    """Check if a two-card hand is a natural 21.

    Args:
        cards: A list of card tuples.

    Returns:
        True if exactly two cards total 21, False otherwise.
    """
    return len(cards) == 2 and hand_value(cards) == 21


def is_bust(cards: list[tuple[str, str]]) -> bool:
    """Check if a hand total exceeds 21.

    Args:
        cards: A list of card tuples.

    Returns:
        True if hand value > 21, False otherwise.
    """
    return hand_value(cards) > 21


def format_card(card: tuple[str, str]) -> str:
    """Format a single card for terminal display.

    Args:
        card: A tuple of (rank, suit).

    Returns:
        Formatted card string like '[10♠]' or '[A♥]'.
    """
    return f"[{card[0]}{card[1]}]"


def format_hand(cards: list[tuple[str, str]], hide_first: bool = False) -> str:
    """Format a hand of cards with their total.

    Args:
        cards: A list of card tuples.
        hide_first: Whether to hide the first card (for dealer's face-down card).

    Returns:
        Human-readable representation of cards in the hand.
    """
    if hide_first:
        visible = [format_card(c) for c in cards[1:]]
        return f"[??] {' '.join(visible)}"
    rendered = " ".join(format_card(c) for c in cards)
    return f"{rendered} (Total: {hand_value(cards)})"


def score_for(player_won: bool, natural_blackjack: bool = False, streak: int = 1) -> int:
    """Calculate the score awarded for a round outcome.

    Args:
        player_won: Whether the player won the round.
        natural_blackjack: Whether the player achieved natural Blackjack (21 on deal).
        streak: Number of consecutive rounds won.

    Returns:
        Integer score points.
    """
    if not player_won:
        return 0
    base = 150 if natural_blackjack else 100
    return base * max(1, streak)


def play() -> int:
    """Play a game of Blackjack against the automated dealer.

    Returns:
        Total points accumulated across the game.
    """
    print(art.fit(art.BLACKJACK_BANNER, fallback_title="Blackjack").strip("\r\n"))
    print("  Dealer stands on 17. Natural blackjack pays 150 points.\n")

    deck = create_deck()
    player_hand = [deck.pop(), deck.pop()]
    dealer_hand = [deck.pop(), deck.pop()]

    print(f"  Dealer: {format_hand(dealer_hand, hide_first=True)}")
    print(f"  Player: {format_hand(player_hand)}")

    # Check natural blackjack
    if is_blackjack(player_hand):
        if is_blackjack(dealer_hand):
            print(f"\n  Dealer: {format_hand(dealer_hand)}")
            print(art.yellow("  Both have Blackjack! Push (Draw). 50 points."))
            return 50
        print(art.green("\n  Blackjack! You win!"))
        return score_for(player_won=True, natural_blackjack=True)

    # Player turn
    while not is_bust(player_hand):
        if hand_value(player_hand) == 21:
            break
        choice = ask_choice("  Would you like to (H)it or (S)tand?", ["h", "s"])
        if choice == "h":
            card = deck.pop()
            player_hand.append(card)
            print(f"  Dealt: {format_card(card)}")
            print(f"  Player: {format_hand(player_hand)}")
        else:
            break

    if is_bust(player_hand):
        print(art.red(f"\n  Bust! You exceeded 21 with {hand_value(player_hand)}."))
        return 0

    # Dealer turn
    print(f"\n  Dealer reveals: {format_hand(dealer_hand)}")
    while hand_value(dealer_hand) < 17:
        card = deck.pop()
        dealer_hand.append(card)
        print(f"  Dealer hits: {format_card(card)}")
        print(f"  Dealer: {format_hand(dealer_hand)}")

    dealer_val = hand_value(dealer_hand)
    player_val = hand_value(player_hand)

    if is_bust(dealer_hand):
        print(art.green(f"\n  Dealer busts with {dealer_val}! You win!"))
        return score_for(player_won=True)

    if player_val > dealer_val:
        print(art.green(f"\n  You win! ({player_val} vs {dealer_val})"))
        return score_for(player_won=True)
    if player_val < dealer_val:
        print(art.red(f"\n  Dealer wins. ({dealer_val} vs {player_val})"))
        return 0

    print(art.yellow(f"\n  Push! It's a tie at {player_val}. 30 points."))
    return 30
