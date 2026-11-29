"""The size ratchet: sdd-core may shrink or stay, never grow past its recorded size without a visible decision.

`core-size.txt` holds the recorded bytes, one `name bytes` line each for `core` (every .md outside when/) and `when`.
A group is over when it exceeds its recorded number or its hard limit, or when the recorded number is higher than on
`main`. Run: python3 -m unittest discover -s scripts/tests
"""
from __future__ import annotations

import subprocess
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[2]
LIMITS = {"core": 51_200, "when": 24 * 1024}


def read_sizes(text: str) -> dict[str, int]:
    return {name: int(value) for name, value in (line.split() for line in text.splitlines() if line.strip())}


def measured() -> dict[str, int]:
    sizes = dict.fromkeys(LIMITS, 0)
    for path in SKILL.rglob("*.md"):
        group = "when" if path.relative_to(SKILL).parts[0] == "when" else "core"
        sizes[group] += path.stat().st_size
    return sizes


def sizes_on_main() -> dict[str, int] | None:
    """The numbers on `main` (the remote's when there is no local one); None before the first release."""
    for ref in ("main", "origin/main"):
        if subprocess.run(["git", "rev-parse", "--verify", "-q", f"{ref}^{{commit}}"], cwd=SKILL,
                          capture_output=True).returncode != 0:
            continue
        listed = subprocess.run(["git", "ls-tree", "--name-only", ref, "./core-size.txt"], cwd=SKILL,
                                capture_output=True, text=True, check=True).stdout
        if not listed.strip():
            return None
        return read_sizes(subprocess.run(["git", "show", f"{ref}:./core-size.txt"], cwd=SKILL, capture_output=True,
                                         text=True, check=True).stdout)
    raise AssertionError("neither main nor origin/main can be read")


class CoreSize(unittest.TestCase):
    def setUp(self) -> None:
        self.recorded = read_sizes((SKILL / "core-size.txt").read_text(encoding="utf-8"))

    def test_the_recorded_numbers_are_within_the_limits(self) -> None:
        self.assertEqual(set(self.recorded), set(LIMITS))
        for group, limit in LIMITS.items():
            self.assertLessEqual(self.recorded[group], limit, group)

    def test_the_files_are_within_the_recorded_numbers(self) -> None:
        for group, size in measured().items():
            self.assertLessEqual(size, self.recorded[group], group)

    def test_the_recorded_numbers_are_not_higher_than_on_main(self) -> None:
        on_main = sizes_on_main()
        if on_main is None:
            self.skipTest("core-size.txt is not on main yet")
        for group, size in self.recorded.items():
            self.assertLessEqual(size, on_main[group], group)


if __name__ == "__main__":
    unittest.main()
