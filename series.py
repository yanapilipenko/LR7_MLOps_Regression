"""Names of the completed comparisons, including the first repair."""
from pathlib import Path


def comparisons(root="eval"):
    root = Path(root)
    latest = (root / "latest.txt").read_text().strip()
    first = "fix" if (root / "fix" / "summary.json").exists() else "short_rule_removed"
    versions = ["aa", "candidate", first]
    if (root / "compact" / "summary.json").exists():
        versions.append("compact")
    return list(dict.fromkeys([*versions, latest]))
