"""Battleship.

A naval combat deduction game against a computer opponent.
Locate and sink all hidden enemy ships across a 10x10 ocean grid
using coordinate targeting (e.g., A5, J10) before running out of turns.
"""

from __future__ import annotations

import random

from arcade import art
from arcade.input_utils import ask

NAME = "Battleship"
DESCRIPTION = "Target coordinates and sink the enemy fleet in minimal turns"

GRID_SIZE = 10
SHIPS = {
    "Carrier": 5,
    "Battleship": 4,
    "Cruiser": 3,
    "Submarine": 3,
    "Destroyer": 2,
}

# Grid cell states
WATER = "."
HIT = "X"
MISS = "O"


class Ship:
    """Represents a naval vessel on the grid."""

    def __init__(self, name: str, size: int, coordinates: list[tuple[int, int]]) -> None:
        self.name = name
        self.size = size
        self.coordinates = set(coordinates)
        self.hits: set[tuple[int, int]] = set()

    @property
    def is_sunk(self) -> bool:
        """Return True if all ship coordinates have been struck."""
        return self.coordinates == self.hits

    def take_hit(self, coord: tuple[int, int]) -> bool:
        """Register a hit on this ship if the coordinate matches."""
        if coord in self.coordinates:
            self.hits.add(coord)
            return True
        return False


class Board:
    """Represents a 10x10 ocean grid containing ships and attack history."""

    def __init__(self, size: int = GRID_SIZE) -> None:
        self.size = size
        self.ships: list[Ship] = []
        self.shots: dict[tuple[int, int], str] = {}  # coord -> HIT or MISS

    def can_place_ship(self, coords: list[tuple[int, int]]) -> bool:
        """Check whether the coordinates are within bounds and unreserved."""
        for r, c in coords:
            if not (0 <= r < self.size and 0 <= c < self.size):
                return False
            for ship in self.ships:
                if (r, c) in ship.coordinates:
                    return False
        return True

    def place_ship(self, name: str, size: int, coords: list[tuple[int, int]]) -> bool:
        """Place a ship if valid."""
        if not self.can_place_ship(coords):
            return False
        self.ships.append(Ship(name, size, coords))
        return True

    def place_fleet_randomly(self, fleet_def: dict[str, int] | None = None) -> None:
        """Randomly position all ships on the board."""
        fleet = fleet_def or SHIPS
        self.ships.clear()

        for name, size in fleet.items():
            placed = False
            attempts = 0
            while not placed and attempts < 1000:
                attempts += 1
                orientation = random.choice(["H", "V"])
                if orientation == "H":
                    row = random.randint(0, self.size - 1)
                    col = random.randint(0, self.size - size)
                    coords = [(row, col + i) for i in range(size)]
                else:
                    row = random.randint(0, self.size - size)
                    col = random.randint(0, self.size - 1)
                    coords = [(row + i, col) for i in range(size)]

                if self.can_place_ship(coords):
                    self.place_ship(name, size, coords)
                    placed = True

    def receive_shot(self, coord: tuple[int, int]) -> tuple[bool, Ship | None]:
        """Process an attack coordinate.

        Returns:
            (is_hit, hit_ship) where hit_ship is provided if struck.
        """
        if coord in self.shots:
            # Already fired here
            is_hit = self.shots[coord] == HIT
            struck_ship = next((s for s in self.ships if coord in s.coordinates), None)
            return is_hit, struck_ship

        for ship in self.ships:
            if ship.take_hit(coord):
                self.shots[coord] = HIT
                return True, ship

        self.shots[coord] = MISS
        return False, None

    @property
    def all_sunk(self) -> bool:
        """Check if all ships in the fleet are destroyed."""
        return bool(self.ships) and all(s.is_sunk for s in self.ships)

    def render(self, reveal_ships: bool = False) -> list[str]:
        """Render the ocean grid as formatted ASCII rows."""
        lines = []
        col_headers = "   " + " ".join(f"{i + 1:2d}" for i in range(self.size))
        lines.append(col_headers)
        lines.append("   +" + "--" * self.size + "-+")

        for r in range(self.size):
            row_letter = chr(ord("A") + r)
            row_cells = []
            for c in range(self.size):
                coord = (r, c)
                if coord in self.shots:
                    if self.shots[coord] == HIT:
                        row_cells.append(art.colour(" X", art.RED))
                    else:
                        row_cells.append(art.colour(" O", art.WHITE))
                elif reveal_ships and any(coord in s.coordinates for s in self.ships):
                    row_cells.append(art.colour(" #", art.GREEN))
                else:
                    row_cells.append(art.colour(" ~", art.BLUE))
            lines.append(f" {row_letter} |{''.join(row_cells)} |")

        lines.append("   +" + "--" * self.size + "-+")
        return lines


def parse_coordinate(coord_str: str, size: int = GRID_SIZE) -> tuple[int, int] | None:
    """Parse user input into (row, col) indices (e.g. 'A5' -> (0, 4))."""
    s = coord_str.strip().upper()
    if len(s) < 2 or len(s) > 3:
        return None
    row_char = s[0]
    col_str = s[1:]
    if not ("A" <= row_char <= chr(ord("A") + size - 1)):
        return None
    if not col_str.isdigit():
        return None
    col_num = int(col_str)
    if not (1 <= col_num <= size):
        return None
    row = ord(row_char) - ord("A")
    col = col_num - 1
    return row, col


def calculate_score(turns: int, max_turns: int = 50) -> int:
    """Calculate score based on turns used. Lower turns = higher score."""
    if turns <= 0:
        return 0
    # Perfect game (17 hits minimum for standard fleet): 1000 points
    # Decreases gracefully with additional turns taken
    base = 1200
    penalty = turns * 20
    return max(100, base - penalty)


def play() -> int:
    """Play a game of Battleship."""
    if hasattr(art, "BATTLESHIP_BANNER"):
        print(art.fit(art.BATTLESHIP_BANNER, fallback_title="Battleship"))
    else:
        print(art.banner("Battleship"))

    print("\nWelcome Commander! Enemy fleet has been spotted in the sector.")
    print("Coordinates are designated by Row (A-J) and Column (1-10), e.g. B4 or J10.")
    print("Symbols: ~ = Uncharted Water, O = Miss, X = Direct Hit!\n")

    board = Board(GRID_SIZE)
    board.place_fleet_randomly()

    turns = 0
    max_turns = 60

    while not board.all_sunk and turns < max_turns:
        print(f"\n--- Turn {turns + 1} / {max_turns} ---")
        for line in board.render():
            print(line)

        # Remaining fleet summary
        remaining_ships = [s for s in board.ships if not s.is_sunk]
        sunk_ships = [s for s in board.ships if s.is_sunk]
        status_parts = [f"{s.name} ({len(s.coordinates) - len(s.hits)} left)" for s in remaining_ships]
        print(f"Active ships: {', '.join(status_parts)}")
        if sunk_ships:
            print(art.colour(f"Sunk: {', '.join(s.name for s in sunk_ships)}", art.GREEN))

        while True:
            target_input = ask("Enter target coordinate (or 'quit' to abandon): ").strip()
            if target_input.lower() in ("quit", "q", "exit"):
                print("Mission aborted by command.")
                return 0

            coord = parse_coordinate(target_input, board.size)
            if coord is None:
                print("Invalid coordinate format. Use letter + number (e.g., A5, C10).")
                continue

            if coord in board.shots:
                print("You have already targeted those coordinates! Choose another.")
                continue
            break

        turns += 1
        is_hit, struck_ship = board.receive_shot(coord)

        if is_hit and struck_ship:
            if struck_ship.is_sunk:
                print(art.colour(f"\nBOOM! You SUNK the enemy {struck_ship.name}!", art.GREEN + art.BOLD))
            else:
                print(art.colour(f"\nDIRECT HIT on enemy {struck_ship.name}!", art.YELLOW + art.BOLD))
        else:
            print(art.colour("\nSplash! Target missed.", art.WHITE + art.DIM))

    print("\n--- Final Fleet Status ---")
    for line in board.render(reveal_ships=True):
        print(line)

    if board.all_sunk:
        final_score = calculate_score(turns, max_turns)
        print(art.colour(f"\nVictory! All enemy vessels sunk in {turns} turns!", art.GREEN + art.BOLD))
        print(f"Final Score: {final_score}")
        return final_score
    else:
        print(art.colour("\nMission Failed: You ran out of ammunition.", art.RED + art.BOLD))
        return 0
