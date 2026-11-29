"""Tests for scoreboard CSV and JSON export functionality."""

from __future__ import annotations

import csv
import json
import subprocess
import sys
from pathlib import Path

from arcade import scoreboard


def test_export_scores_csv_with_data(tmp_path: Path) -> None:
    """Verify CSV export formats headers, rankings, and rows properly."""
    scores_file = tmp_path / "scores.json"
    scores_file.write_text(
        json.dumps([
            {"player": "Alice", "game": "Hangman", "score": 100, "date": "2026-11-20"},
            {"player": "Bob", "game": "Blackjack", "score": 150, "date": "2026-11-21"},
        ]),
        encoding="utf-8",
    )

    export_file = tmp_path / "exported.csv"
    count = scoreboard.export_scores_csv(export_file, scores_path=scores_file)

    assert count == 2
    assert export_file.exists()

    with open(export_file, newline="", encoding="utf-8") as f:
        reader = list(csv.reader(f))

    assert reader[0] == ["Rank", "Player", "Game", "Score", "Date"]
    # top_scores sorts descending by score: Bob (150) should be Rank 1, Alice (100) Rank 2
    assert reader[1] == ["1", "Bob", "Blackjack", "150", "2026-11-21"]
    assert reader[2] == ["2", "Alice", "Hangman", "100", "2026-11-20"]


def test_export_scores_csv_empty(tmp_path: Path) -> None:
    """Exporting when no scores exist still writes a valid header row."""
    scores_file = tmp_path / "empty_scores.json"
    scores_file.write_text("[]", encoding="utf-8")

    export_file = tmp_path / "empty.csv"
    count = scoreboard.export_scores_csv(export_file, scores_path=scores_file)

    assert count == 0
    with open(export_file, newline="", encoding="utf-8") as f:
        reader = list(csv.reader(f))
    assert len(reader) == 1
    assert reader[0] == ["Rank", "Player", "Game", "Score", "Date"]


def test_export_scores_json_with_data(tmp_path: Path) -> None:
    """Verify JSON export contains metadata and ranked scores list."""
    scores_file = tmp_path / "scores.json"
    scores_file.write_text(
        json.dumps([
            {"player": "Charlie", "game": "Mastermind", "score": 92, "date": "2026-11-22"},
        ]),
        encoding="utf-8",
    )

    export_file = tmp_path / "exported.json"
    count = scoreboard.export_scores_json(export_file, scores_path=scores_file)

    assert count == 1
    assert export_file.exists()

    data = json.loads(export_file.read_text(encoding="utf-8"))
    assert data["total_records"] == 1
    assert "exported_at" in data
    assert data["scores"][0]["player"] == "Charlie"
    assert data["scores"][0]["score"] == 92


def test_export_scores_json_empty(tmp_path: Path) -> None:
    """JSON export with no scores records total_records as 0 and empty scores list."""
    scores_file = tmp_path / "empty_scores.json"
    scores_file.write_text("[]", encoding="utf-8")

    export_file = tmp_path / "empty.json"
    count = scoreboard.export_scores_json(export_file, scores_path=scores_file)

    assert count == 0
    data = json.loads(export_file.read_text(encoding="utf-8"))
    assert data["total_records"] == 0
    assert data["scores"] == []


def test_export_csv_cli_flag(tmp_path: Path) -> None:
    """Verify --export-csv CLI flag exports and terminates immediately with exit 0."""
    out_csv = tmp_path / "cli_out.csv"
    res = subprocess.run(
        [sys.executable, "-m", "arcade", "--export-csv", str(out_csv)],
        capture_output=True,
        text=True,
    )
    assert res.returncode == 0
    assert "Exported" in res.stdout
    assert out_csv.exists()


def test_export_json_cli_flag(tmp_path: Path) -> None:
    """Verify --export-json CLI flag exports and terminates immediately with exit 0."""
    out_json = tmp_path / "cli_out.json"
    res = subprocess.run(
        [sys.executable, "-m", "arcade", "--export-json", str(out_json)],
        capture_output=True,
        text=True,
    )
    assert res.returncode == 0
    assert "Exported" in res.stdout
    assert out_json.exists()


def test_export_works_with_sqlite_backend(tmp_path: Path, monkeypatch) -> None:
    """Exporting works seamlessly when SQLite backend is selected."""
    db_file = tmp_path / "test.db"
    monkeypatch.setenv("ARCADE_SCOREBOARD_BACKEND", "sqlite")

    scoreboard.save_score("Guess the Number", "Dana", 80, path=db_file)
    scoreboard.save_score("Blackjack", "Evan", 150, path=db_file)

    export_csv = tmp_path / "sqlite_export.csv"
    count = scoreboard.export_scores_csv(export_csv, scores_path=db_file)

    assert count == 2
    with open(export_csv, newline="", encoding="utf-8") as f:
        reader = list(csv.reader(f))
    assert reader[1][1] == "Evan"
    assert reader[2][1] == "Dana"
