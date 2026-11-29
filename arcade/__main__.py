import sys

from arcade import __version__, scoreboard


def print_help() -> None:
    """Print command-line usage information and options."""
    help_text = f"""terminal-arcade {__version__} - Classic CLI arcade games in your terminal

Usage:
  python -m arcade [options]

Options:
  -h, --help            Show this help message and exit
  -V, --version         Show application version and exit
  --list, --list-games  List all available games and exit
  --play <game>         Launch a game directly by name or number and exit
  --scores, --high-scores
                        Display the top high scores table and exit
  --export-csv <file>   Export all saved scores to a CSV file and exit
  --export-json <file>  Export all saved scores to a JSON file and exit
  --clear-scores [-y]   Clear all recorded scores from storage and exit
  --stats [game]        Display game statistics and exit
  --recent [count]      Display most recent games and exit
"""
    print(help_text.strip())


if __name__ == "__main__":
    if "-h" in sys.argv or "--help" in sys.argv:
        print_help()
        sys.exit(0)

    if "--version" in sys.argv or "-V" in sys.argv:
        print(f"terminal-arcade {__version__}")
        sys.exit(0)

    if "--list" in sys.argv or "--list-games" in sys.argv:
        from arcade.main import GAMES

        print(f"terminal-arcade {__version__} - Available Games:\n")
        for num, g in enumerate(GAMES, start=1):
            print(f"  {num:2d}. {g.NAME:<20} - {g.DESCRIPTION}")
        sys.exit(0)

    if "--scores" in sys.argv or "--high-scores" in sys.argv:
        scores = scoreboard.load_scores()
        if not scores:
            print("No high scores recorded yet.")
        else:
            print(scoreboard.format_scoreboard(scoreboard.top_scores(limit=10)))
        sys.exit(0)

    if "--export-csv" in sys.argv:
        idx = sys.argv.index("--export-csv")
        if idx + 1 < len(sys.argv):
            out_file = sys.argv[idx + 1]
            count = scoreboard.export_scores_csv(out_file)
            print(f"Exported {count} scores to {out_file}")
            sys.exit(0)
        print("Error: --export-csv requires an output file path.", file=sys.stderr)
        sys.exit(1)

    if "--export-json" in sys.argv:
        idx = sys.argv.index("--export-json")
        if idx + 1 < len(sys.argv):
            out_file = sys.argv[idx + 1]
            count = scoreboard.export_scores_json(out_file)
            print(f"Exported {count} scores to {out_file}")
            sys.exit(0)
        print("Error: --export-json requires an output file path.", file=sys.stderr)
        sys.exit(1)

    if "--clear-scores" in sys.argv:
        auto_yes = "--yes" in sys.argv or "-y" in sys.argv
        confirmed = False
        if auto_yes:
            confirmed = True
        else:
            try:
                ans = input("Are you sure you want to clear all high scores? (y/N): ")
                confirmed = ans.strip().lower() in ("y", "yes")
            except (KeyboardInterrupt, EOFError):
                confirmed = False

        if confirmed:
            removed = scoreboard.clear_scores()
            print(f"Cleared {removed} score records.")
            sys.exit(0)
        else:
            print("Scoreboard reset cancelled.")
            sys.exit(0)

    if "--stats" in sys.argv:
        from arcade.main import GAMES

        idx = sys.argv.index("--stats")
        target_game = None
        if idx + 1 < len(sys.argv) and not sys.argv[idx + 1].startswith("-"):
            target_game = sys.argv[idx + 1]

        if target_game:
            stats = scoreboard.stats_for(target_game)
            print(f"Statistics for '{target_game}':")
            print(f"  Games played:  {stats['games_played']}")
            print(f"  Best score:    {stats['best_score']}")
            print(f"  Average score: {stats['average_score']}")
            print(f"  Last played:   {stats['last_played']}")
        else:
            print("Per-Game Statistics Summary:\n")
            for g in GAMES:
                stats = scoreboard.stats_for(g.NAME)
                print(
                    f"  {g.NAME:<20} - Played: {stats['games_played']:2d} | "
                    f"Best: {str(stats['best_score']):<4} | Avg: {str(stats['average_score']):<5}"
                )
        sys.exit(0)

    if "--recent" in sys.argv:
        idx = sys.argv.index("--recent")
        limit = 5
        if idx + 1 < len(sys.argv) and sys.argv[idx + 1].isdigit():
            limit = int(sys.argv[idx + 1])
        recents = scoreboard.recent_scores(limit=limit)
        if not recents:
            print("No games recorded yet.")
        else:
            print(f"Recent Games (last {len(recents)}):\n")
            print(scoreboard.format_scoreboard(recents))
        sys.exit(0)

    if "--play" in sys.argv:
        from arcade.main import GAMES, run_game

        idx = sys.argv.index("--play")
        if idx + 1 >= len(sys.argv) or sys.argv[idx + 1].startswith("-"):
            print("Error: --play requires a game name or number.", file=sys.stderr)
            sys.exit(1)
        target = sys.argv[idx + 1].strip().lower()
        selected_game = None
        if target.isdigit():
            num = int(target)
            if 1 <= num <= len(GAMES):
                selected_game = GAMES[num - 1]
        else:
            for g in GAMES:
                mod_name = g.__name__.rsplit(".", 1)[-1].lower()
                clean_name = g.NAME.lower().replace(" ", "")
                target_clean = target.replace(" ", "").replace("-", "").replace("_", "")
                if target_clean in (mod_name, clean_name) or mod_name.startswith(target_clean):
                    selected_game = g
                    break
        if selected_game is None:
            print(
                f"Error: game '{target}' not found. Use --list to see available games.",
                file=sys.stderr,
            )
            sys.exit(1)
        try:
            run_game(selected_game)
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!", file=sys.stderr)
        sys.exit(0)

    from arcade.main import main

    try:
        main()
    except KeyboardInterrupt:
        print("\nGoodbye!", file=sys.stderr)
        sys.exit(130)
    except EOFError:
        print("\nGoodbye!", file=sys.stderr)
        sys.exit(0)
