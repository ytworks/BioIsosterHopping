"""Regression tests for the progress log checks."""

import unittest

from scripts.check_progress_size import problems_in


def progress(product="", status="", changes=""):
    return (
        f"# Progress\n## Product\n{product}"
        f"## Current Status\n{status}"
        f"## Change Log\n{changes}"
    )


class ProgressTests(unittest.TestCase):
    def test_requires_exactly_three_sections_in_order(self):
        for sections in (
            ("Product", "Change Log"),
            ("Product", "Current Status", "Current Status", "Change Log"),
            ("Current Status", "Product", "Change Log"),
            ("Product", "Current Status", "Change Log", "Notes"),
        ):
            with self.subTest(sections=sections):
                text = "".join(f"## {section}\n" for section in sections)
                self.assertTrue(problems_in(text))

    def test_snapshot_limits_include_fenced_examples(self):
        for section, limit in (("product", 25), ("status", 80)):
            with self.subTest(section=section):
                body = "detail\n" * (limit - 3) + "```\n## Example\n```\n"
                self.assertEqual(problems_in(progress(**{section: body})), [])
                self.assertTrue(problems_in(progress(**{section: body + "extra\n"})))

    def test_file_limit_counts_blank_lines_and_headings(self):
        text = progress()
        text += "\n" * (200 - len(text.splitlines()))
        self.assertEqual(problems_in(text), [])
        self.assertTrue(problems_in(text + "\n"))

    def test_only_level_three_headings_in_change_log_count_as_entries(self):
        text = progress(status="### Blockers\n", changes="### Update\n#### Details\n" * 10)
        self.assertEqual(problems_in(text), [])
        self.assertTrue(problems_in(text + "  ### Another update\n"))

    def test_headings_in_code_are_ignored_until_the_matching_close(self):
        for fence in ("````", "~~~~"):
            with self.subTest(fence=fence):
                example = f"{fence}markdown\n{fence[:-1]}\n## Example\n### Example\n{fence}\n"
                text = progress(changes="### Update\n" * 10 + example)
                self.assertEqual(problems_in(text), [])
                self.assertTrue(problems_in(text + "### Another update\n"))
