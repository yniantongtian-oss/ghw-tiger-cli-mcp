import io
import json
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from report_overview import main, overview, session, streaming, vector


class ReportTests(unittest.TestCase):
    def test_archived_session(self):
        path = Path(__file__).parent / "results" / "mcp_session.md"
        data = session(path.read_text(encoding="utf-8"))
        self.assertGreaterEqual(data["calls"], data["distinct_tools"])
        self.assertGreater(data["distinct_tools"], 0)

    def test_markdown_metrics(self):
        wiki = ("### Ingested events\n\n| rows | first_event | last_event | events_per_s | wikis |\n"
                "|---|---|---|---|---|\n| 12 | first | last | 4.2 | 3 |")
        self.assertEqual(streaming(wiki), {"events": 12, "wikis": 3})
        hn = "Loaded **2,200** stories (dates) into hypertable `hn` (23 monthly chunks)."
        self.assertEqual(vector(hn), {"stories": 2200, "monthly_chunks": 23})

    def test_incomplete_checkouts_keep_valid_reports(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            path = root / "ghw-tiger-hypertable" / "results" / "results.json"
            path.parent.mkdir(parents=True)
            path.write_text('{"rows": true}', encoding="utf-8")
            self.assertEqual(overview(root)["ghw-tiger-hypertable"]["status"], "unreadable")
            path.write_text('{"rows": 42}', encoding="utf-8")
            with redirect_stdout(io.StringIO()) as output:
                self.assertEqual(main(["--root", folder, "--require-all"]), 1)
            report = json.loads(output.getvalue())
            self.assertEqual(report["ghw-tiger-hypertable"]["hourly_observations"], 42)
            self.assertEqual(report["ghw-tiger-pgvector"]["status"], "missing")
