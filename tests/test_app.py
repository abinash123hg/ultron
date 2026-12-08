import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import io

import app


class UltronTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.old_data = app.DATA_DIR
        self.old_db = app.DB_PATH
        app.DATA_DIR = Path(self.temp.name)
        app.DB_PATH = Path(self.temp.name) / "test.sqlite3"
        app.init_db()

    def tearDown(self):
        app.DATA_DIR = self.old_data
        app.DB_PATH = self.old_db
        self.temp.cleanup()

    def test_database_tables_initialize(self):
        with app.db() as conn:
            names = {row["name"] for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )}
        self.assertTrue({"items", "drafts", "events"}.issubset(names))

    def test_rss_parser_reads_items(self):
        xml = b"""<?xml version='1.0'?>
        <rss version='2.0'><channel><item>
        <title>Example AI update</title>
        <link>https://example.com/story</link>
        <description>Short summary</description>
        <pubDate>Mon, 01 Dec 2026 10:00:00 GMT</pubDate>
        </item></channel></rss>"""
        response = io.BytesIO(xml)
        with patch("app.urllib.request.urlopen", return_value=response):
            rows = app.fetch_feed("https://example.com/feed.xml")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["title"], "Example AI update")
        self.assertEqual(rows[0]["link"], "https://example.com/story")


if __name__ == "__main__":
    unittest.main()
