"""Tests for command-line interface arguments and flags."""

import subprocess
import sys


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "arcade", *args],
        capture_output=True,
        text=True,
        check=False,
    )


def test_cli_help():
    proc = run_cli("--help")
    assert proc.returncode == 0
    assert "Usage:" in proc.stdout
    assert "--list" in proc.stdout
    assert "--play" in proc.stdout
    assert "--scores" in proc.stdout

    proc_short = run_cli("-h")
    assert proc_short.returncode == 0
    assert "Usage:" in proc_short.stdout


def test_cli_list_games():
    proc = run_cli("--list")
    assert proc.returncode == 0
    assert "Available Games:" in proc.stdout
    assert "Guess the Number" in proc.stdout
    assert "Hangman" in proc.stdout
    assert "Tic Tac Toe" in proc.stdout
    assert "Blackjack" in proc.stdout
    assert "Connect Four" in proc.stdout
    assert "Wordle" in proc.stdout


def test_cli_scores_flag():
    proc = run_cli("--scores")
    assert proc.returncode == 0
    # Either prints table or 'No high scores recorded yet'
    assert "high scores" in proc.stdout.lower() or "rank" in proc.stdout.lower()


def test_cli_play_missing_game_argument():
    proc = run_cli("--play")
    assert proc.returncode == 1
    assert "requires a game name" in proc.stderr.lower()


def test_cli_play_unknown_game():
    proc = run_cli("--play", "nonexistentgame99")
    assert proc.returncode == 1
    assert "not found" in proc.stderr.lower()


def test_cli_clear_scores_flag():
    proc = run_cli("--clear-scores", "--yes")
    assert proc.returncode == 0
    assert "cleared" in proc.stdout.lower()


def test_cli_stats_flag():
    proc = run_cli("--stats")
    assert proc.returncode == 0
    assert "statistics summary" in proc.stdout.lower()

    proc_game = run_cli("--stats", "Guess the Number")
    assert proc_game.returncode == 0
    assert "games played:" in proc_game.stdout.lower()


def test_cli_recent_flag():
    proc = run_cli("--recent")
    assert proc.returncode == 0
    # Either lists recent games or says none recorded
    assert "recent" in proc.stdout.lower() or "no games" in proc.stdout.lower()
