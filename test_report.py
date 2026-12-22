import json
import random
import sqlite3
import unittest

from report import ROOT, load, summary

DAY = "2026-12-17"


class ReportTest(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.events = json.loads((ROOT / "events.json").read_text(encoding="utf-8"))

    def test_replay(self):
        for _ in range(2):
            load(self.db, self.events)
            self.assertEqual(summary(self.db, DAY), (3, 1, 2))
            self.assertEqual(self.db.execute("SELECT count(*) FROM payments").fetchone(), (2,))
            sources = self.db.execute("SELECT source FROM leads WHERE id='42' ORDER BY source")
            self.assertEqual(list(sources), [("vk1",), ("vk2",)])

    def test_delivery_order(self):
        for seed in range(20):
            with self.subTest(seed=seed), sqlite3.connect(":memory:") as db:
                self.addCleanup(db.close)
                random.Random(seed).shuffle(self.events)
                for event in self.events:
                    load(db, [event])
                self.assertEqual(summary(db, DAY), (3, 1, 2))

    def test_late_visit(self):
        form, visit = self.events[3:5]
        query = "SELECT visited_at FROM lead_visits WHERE source='site' AND id='F1'"
        load(self.db, [form])
        self.assertEqual(self.db.execute(query).fetchone(), (None,))
        load(self.db, [visit])
        self.assertEqual(self.db.execute(query).fetchone(), (visit["at"],))
        self.assertEqual(summary(self.db, DAY), (1, 0, 0))

    def test_late_first_payment_and_midnight(self):
        later = dict(self.events[8], at="2026-12-17T21:05:00+00:00")
        load(self.db, [later, self.events[5], self.events[0]])
        self.assertEqual(summary(self.db, "2026-12-18"), (0, 1, 2))
        load(self.db, [self.events[6]])
        self.assertEqual(summary(self.db, DAY), (1, 1, 2))
        self.assertEqual(summary(self.db, "2026-12-18"), (0, 0, 0))

    def test_cancel_before_payment(self):
        payment = dict(self.events[6], id="P3", booking="B2", at="2026-12-17T14:00:00+03:00")
        load(self.db, [payment, *self.events])
        self.assertEqual(summary(self.db, DAY), (3, 1, 2))

    def test_invalid_batch_rolls_back(self):
        with self.assertRaises(sqlite3.IntegrityError):
            load(self.db, [self.events[0], dict(self.events[5], nights=0)])
        self.assertEqual(summary(self.db, DAY), (0, 0, 0))
