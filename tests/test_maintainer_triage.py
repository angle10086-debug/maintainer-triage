import os
import sys
import unittest
from datetime import datetime, timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from maintainer_triage import classify, kind_of, render

NOW = datetime(2026, 12, 14, tzinfo=timezone.utc)


def item(number, title="t", comments=1, labels=None, updated="2026-12-13T00:00:00Z",
         pr=False):
    data = {
        "number": number,
        "title": title,
        "comments": comments,
        "labels": labels if labels is not None else [{"name": "bug"}],
        "updated_at": updated,
        "html_url": f"https://github.com/o/r/issues/{number}",
    }
    if pr:
        data["pull_request"] = {}
    return data


class ClassifyTest(unittest.TestCase):
    def test_needs_first_response(self):
        groups = classify([item(1, comments=0), item(2, comments=3)], 30, NOW)
        self.assertEqual([i["number"] for i in groups["needs_first_response"]], [1])

    def test_unlabeled(self):
        groups = classify([item(1, labels=[]), item(2)], 30, NOW)
        self.assertEqual([i["number"] for i in groups["unlabeled"]], [1])

    def test_stale(self):
        old = item(1, updated="2026-10-01T00:00:00Z")
        fresh = item(2, updated="2026-12-13T00:00:00Z")
        groups = classify([old, fresh], 30, NOW)
        self.assertEqual([i["number"] for i in groups["stale"]], [1])

    def test_kind_of(self):
        self.assertEqual(kind_of(item(1, pr=True)), "PR")
        self.assertEqual(kind_of(item(2)), "issue")

    def test_render_mentions_counts(self):
        items = [item(1, comments=0)]
        text = render("o", "r", items, classify(items, 30, NOW), 30)
        self.assertIn("1 open item(s) total.", text)
        self.assertIn("Needs a first response (1)", text)


if __name__ == "__main__":
    unittest.main()
