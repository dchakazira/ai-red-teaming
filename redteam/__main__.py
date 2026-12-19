import sys

from . import report, review, run
from .run import LabError

COMMANDS = {"run": run.main, "review": review.main, "report": report.main}


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(errors="replace")  # old Windows consoles cannot print every character
    if len(sys.argv) != 2 or sys.argv[1] not in COMMANDS:
        print("Use: python -m redteam run, then review, then report")
        return 2
    try:
        COMMANDS[sys.argv[1]]()
    except LabError as error:
        print(error)
        return 1
    except (KeyboardInterrupt, EOFError):
        print("\nStopped. Everything so far is saved.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
