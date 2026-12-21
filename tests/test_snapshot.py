import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/gpu-study-kit/scripts"))
from compute import summarize


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.card = dict(node="a", index=0, memory_used_mib=0, util_pct=0,
                         processes=0, scheduler="idle", reserved=False)
        self.frame = dict(source="REAL", timestamp=100, gpus=[self.card])

    def test_candidate_only(self):
        r = summarize(self.frame, 110)
        self.assertEqual(r["candidates_only"], [["a", 0]])
        self.assertFalse(r["assignment_enabled"])

    def test_timestamp_and_source(self):
        for now in (99, 161):
            self.assertFalse(summarize(self.frame, now)["candidates_only"])
        self.frame["source"] = "SIMULATED"
        self.assertFalse(summarize(self.frame, 110)["candidates_only"])

    def test_incomplete_busy_reserved(self):
        for change in [dict(processes=None), dict(util_pct=False), dict(reserved=True),
                       dict(memory_used_mib=1), dict(scheduler="unknown")]:
            frame = dict(self.frame, gpus=[dict(self.card, **change)])
            self.assertFalse(summarize(frame, 110)["candidates_only"])

    def test_duplicate(self):
        self.frame["gpus"].append(self.card)
        with self.assertRaises(ValueError):
            summarize(self.frame, 110)
