import importlib
import pkgutil

from greenlint import rules as rules_package
from greenlint.models import Rule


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