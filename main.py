import sys
from pathlib import Path

from greenlint.runner import run_rules


def main():
    repo = Path(sys.argv[1])          # a folder (the real main.py also takes a URL)
    for rule, findings in run_rules(repo):
        for f in findings:
            print(f"[{rule.severity.upper()}] {rule.id} {rule.name}  "
                  f"{f.file}:{f.line}  {f.text}")


main()