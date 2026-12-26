import importlib
import pkgutil
import subprocess
import tempfile
from contextlib import contextmanager
from pathlib import Path

from greenlint import rules as rules_package
from greenlint.models import Rule


class CloneError(Exception):
    """Raised when a remote repo cannot be cloned."""


def load_rules():
    """Import every file in greenlint/rules/ and create one object per Rule."""
    found = []
    for info in pkgutil.iter_modules(rules_package.__path__):
        module = importlib.import_module(f"greenlint.rules.{info.name}")
        for obj in vars(module).values():
            if (isinstance(obj, type) and issubclass(obj, Rule)
                    and obj is not Rule and obj.__module__ == module.__name__):
                found.append(obj())
    return found


def run_rules(repo):
    """Return a list of (rule, findings) for every rule that applies."""
    results = []
    for rule in load_rules():
        if rule.applies(repo):
            results.append((rule, rule.check(repo)))
    return results


@contextmanager
def open_repo(target):
    """Yield a local path for target, cloning a URL into a temp folder.

    A target that already exists locally is used as-is and never deleted.
    Anything else is shallow-cloned with git into a TemporaryDirectory that
    is removed when the context exits.
    """
    path = Path(target)
    if path.exists():
        yield path
        return

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        dest = Path(tmp) / "repo"
        try:
            completed = subprocess.run(
                ["git", "clone", "--depth", "1", str(target), str(dest)],
                capture_output=True,
                text=True,
                check=False,
            )
        except OSError as exc:
            raise CloneError(f"Could not run git: {exc}") from exc
        if completed.returncode != 0:
            message = completed.stderr.strip() or completed.stdout.strip()
            raise CloneError(f"Could not clone {target}: {message}")
        yield dest
