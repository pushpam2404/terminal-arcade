"""Tests for Battleship game."""

from unittest.mock import patch

from arcade.games import battleship
from arcade.games.battleship import Board, Ship, calculate_score, parse_coordinate


def test_parse_coordinate_valid():
    assert parse_coordinate("A1") == (0, 0)
    assert parse_coordinate("a1") == (0, 0)
    assert parse_coordinate("J10") == (9, 9)
    assert parse_coordinate("b4") == (1, 3)
    assert parse_coordinate("  c7  ") == (2, 6)


def test_parse_coordinate_invalid():
    assert parse_coordinate("") is None
    assert parse_coordinate("K1") is None
    assert parse_coordinate("A0") is None
    assert parse_coordinate("A11") is None
    assert parse_coordinate("AA") is None
    assert parse_coordinate("11") is None
    assert parse_coordinate("A100") is None


def test_ship_hits_and_sinking():
    coords = [(0, 0), (0, 1), (0, 2)]
    ship = Ship("Destroyer", 3, coords)
    assert not ship.is_sunk

    assert not ship.take_hit((1, 1))
    assert len(ship.hits) == 0

    assert ship.take_hit((0, 0))
    assert ship.take_hit((0, 1))
    assert not ship.is_sunk

    assert ship.take_hit((0, 2))
    assert ship.is_sunk


def test_board_placement_and_shots():
    board = Board(size=5)
    # Ship 1 at (0, 0), (0, 1)
    assert board.place_ship("Patrol", 2, [(0, 0), (0, 1)])
    # Overlapping ship should fail
    assert not board.can_place_ship([(0, 1), (0, 2)])
    assert not board.place_ship("BadShip", 2, [(0, 1), (0, 2)])
    # Out of bounds
    assert not board.can_place_ship([(0, 4), (0, 5)])

    # Shot missing
    hit, ship = board.receive_shot((1, 1))
    assert not hit
    assert ship is None
    assert (1, 1) in board.shots

    # Shot hitting
    hit, ship = board.receive_shot((0, 0))
    assert hit
    assert ship.name == "Patrol"
    assert not board.all_sunk

    # Final shot sinking fleet
    hit, ship = board.receive_shot((0, 1))
    assert hit
    assert ship.is_sunk
    assert board.all_sunk


def test_place_fleet_randomly():
    board = Board(size=10)
    custom_fleet = {"S1": 3, "S2": 2}
    board.place_fleet_randomly(custom_fleet)
    assert len(board.ships) == 2
    # Ensure no overlaps
    occupied = set()
    for s in board.ships:
        for c in s.coordinates:
            assert c not in occupied
            occupied.add(c)
            assert 0 <= c[0] < 10
            assert 0 <= c[1] < 10


def test_calculate_score():
    assert calculate_score(17) > calculate_score(30)
    assert calculate_score(0) == 0
    assert calculate_score(100) >= 100


def test_board_render():
    board = Board(size=3)
    board.place_ship("Test", 1, [(0, 0)])
    board.receive_shot((0, 0))
    board.receive_shot((1, 1))
    rendered = board.render(reveal_ships=True)
    assert len(rendered) == 6  # col headers + top border + 3 rows + bottom border
    assert "A" in rendered[2]
    assert "B" in rendered[3]


def test_play_instant_quit():
    with patch("arcade.games.battleship.ask", return_value="quit"):
        score = battleship.play()
        assert score == 0


def test_play_full_victory():
    # Setup custom fleet on board
    mock_inputs = ["A1", "A2"]

    with patch("arcade.games.battleship.ask", side_effect=mock_inputs):
        with patch.object(Board, "place_fleet_randomly", autospec=True) as mock_fleet:
            def mock_place(board_inst, *args, **kwargs):
                board_inst.place_ship("Skiff", 2, [(0, 0), (0, 1)])

            mock_fleet.side_effect = mock_place
            score = battleship.play()
            assert score > 0
