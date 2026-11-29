import sys

from arcade import __version__, scoreboard
from arcade.main import main

if __name__ == "__main__":
    if "--version" in sys.argv or "-V" in sys.argv:
        print(f"terminal-arcade {__version__}")
        sys.exit(0)
    if "--export-csv" in sys.argv:
        idx = sys.argv.index("--export-csv")
        if idx + 1 < len(sys.argv):
            out_file = sys.argv[idx + 1]
            count = scoreboard.export_scores_csv(out_file)
            print(f"Exported {count} scores to {out_file}")
            sys.exit(0)
    if "--export-json" in sys.argv:
        idx = sys.argv.index("--export-json")
        if idx + 1 < len(sys.argv):
            out_file = sys.argv[idx + 1]
            count = scoreboard.export_scores_json(out_file)
            print(f"Exported {count} scores to {out_file}")
            sys.exit(0)
    try:
        main()
    except KeyboardInterrupt:
        print("\nGoodbye!", file=sys.stderr)
        sys.exit(130)
    except EOFError:
        print("\nGoodbye!", file=sys.stderr)
        sys.exit(0)
