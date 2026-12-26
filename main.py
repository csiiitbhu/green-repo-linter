import argparse
import sys

from greenlint.report import print_report
from greenlint.runner import CloneError, open_repo, run_rules
from greenlint.scoring import calculate_score


def build_parser():
    parser = argparse.ArgumentParser(
        prog="green-repo-linter",
        description="Check a Git repository for green practices.",
    )
    parser.add_argument(
        "target",
        help="GitHub URL or path to a local repository folder",
    )
    return parser


def _use_utf8_stdio():
    """Let report symbols like the category bar print on Windows pipes."""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            reconfigure(encoding="utf-8", errors="replace")


def main(argv=None):
    _use_utf8_stdio()
    args = build_parser().parse_args(argv)
    try:
        with open_repo(args.target) as repo:
            results = run_rules(repo)
            summary = calculate_score(results)
            print_report(results, summary["score"], summary["grade"],
                         summary["categories"])
    except CloneError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
