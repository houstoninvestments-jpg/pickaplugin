import json
from datetime import date, timedelta
from pathlib import Path
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

import catalog as c


class CatalogTest(unittest.TestCase):
    def setUp(self):
        self.item = dict(slug="example", name="Example", description="Search notes",
                         category="Other", link="https://github.com/Team/Example.git",
                         install="do not run", internal="private")

    def test_public_fields_and_search(self):
        index = c.normalize([self.item])
        hit, = c.search(index, "NOtes example")
        self.assertEqual(hit["github"], "team/example")
        self.assertIsNone(hit["license"])
        self.assertNotIn("internal", hit)
        self.assertNotIn("install", hit)
        self.assertEqual(list(c.search(index, "notes mail")), [])

    def test_hosted_format(self):
        item = self.item.copy()
        item["repo"] = item.pop("link")
        item["summary"] = item.pop("description")
        self.assertEqual(c.normalize([self.item]), c.normalize(dict(count=1, plugins=[item])))

    def test_export_round_trip(self):
        index = c.normalize([self.item])
        self.assertEqual(index, c.normalize(dict(count=1, plugins=list(c.search(index, "")))))

    def test_reject_bad_input(self):
        for data in [[], [self.item] * 2, dict(count=2, plugins=[self.item]),
                     [dict(self.item, slug="../escape")], [dict(self.item, link="file:///tmp/x")],
                     [dict(self.item, link="https://secret@github.com/test/x")]]:
            with self.subTest(data=data), self.assertRaises(ValueError):
                c.normalize(data)

    def test_github_only(self):
        for bad in ("https://github.com.example/a/b", "https://github.com/a/..",
                    "https://example.com/a/b", "https://github.com/a/b%2Fc"):
            self.assertIsNone(c.github_repo(bad))
        self.assertEqual(c.github_repo("https://github.com/T/R/tree/main"), "t/r")

    def test_stable_rotation(self):
        index = c.normalize([dict(self.item, slug=str(i), link=f"https://github.com/a/r{i%7}")
                             for i in range(10)])
        self.assertEqual(c.stats(index)["distinct_github_repos"], 7)
        day = date(2026, 12, 14)
        groups = [c.sample(index, day + timedelta(days=i), 3) for i in range(3)]
        self.assertEqual(len(set().union(*groups)), 7)
        self.assertEqual(len(c.sample(index, day, 25)), 7)

    @patch("catalog.urlopen")
    def test_response_classification(self, fetch):
        for code, status in [(404, "not_visible"), (429, "limited"), (403, "limited"),
                             (503, "unknown")]:
            fetch.side_effect = HTTPError("https://api.github.com", code, "", {}, None)
            self.assertEqual(c.check("a/b"), status)
        fetch.side_effect = TimeoutError()
        self.assertEqual(c.check("a/b"), "unknown")
        fetch.side_effect = None
        stream = fetch.return_value.__enter__.return_value
        for data, expected in [({}, "unknown"), ({"archived": True}, "archived"),
                               ({"archived": False}, "public")]:
            stream.read.return_value = json.dumps(data)
            self.assertEqual(c.check("a/b"), expected)

    def test_real_snapshot(self):
        rows = json.loads(c.DEFAULT.read_text(encoding="utf-8"))
        index = c.normalize(rows)
        self.assertEqual(len(rows), sum(c.stats(index)["categories"].values()))
        built = Path(c.DEFAULT.parents[1], "dist/catalog.json")
        if built.is_file():
            self.assertEqual(set(index), set(c.normalize(json.loads(built.read_text(encoding="utf-8")))))


if __name__ == "__main__":
    unittest.main()
