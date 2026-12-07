import os
import unittest

os.environ.setdefault("GITHUB_TOKEN", "unused")
from generate_stats import levels, streaks  # noqa: E402


def days(*counts):
    return [{"date": f"2026-01-{i + 1:02d}", "contributionCount": c} for i, c in enumerate(counts)]


class StreakTest(unittest.TestCase):
    def test_today_without_contribution_keeps_streak(self):
        self.assertEqual(streaks(days(1, 0, 2, 3, 0)), (2, 2))

    def test_today_counts_when_active(self):
        self.assertEqual(streaks(days(1, 1, 0, 1, 1, 1)), (3, 3))

    def test_no_activity(self):
        self.assertEqual(streaks(days(0, 0, 0)), (0, 0))


class LevelTest(unittest.TestCase):
    def test_zero_is_level_zero_and_max_is_top(self):
        lv = levels(days(0, 1, 2, 3, 10))
        self.assertEqual(lv["2026-01-01"], 0)
        self.assertEqual(lv["2026-01-05"], 4)
        self.assertTrue(all(0 <= v <= 4 for v in lv.values()))


if __name__ == "__main__":
    unittest.main()
