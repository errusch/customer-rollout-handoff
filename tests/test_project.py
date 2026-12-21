"""Focused checks for the one-way handoff and the synthetic billing decision."""
import itertools
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from handoff import read_json, verify
from rollout import DATA, correlate, decide, draft, replay, report


class Handoff(unittest.TestCase):
    def setUp(self):
        self.case = read_json(ROOT / "examples/case.json")
        self.items = read_json(ROOT / "examples/jira.json")

    def test_recorded_example(self):
        self.assertEqual(verify(self.case, self.items, example=True), ("00001027", "KAN-6"))
        with self.assertRaises(ValueError):
            verify(self.case, self.items)  # A placeholder cannot qualify as a private readback.

    def test_do_not_match_on_number_alone(self):
        item = self.items[0]
        wrong = dict(item, description=item["description"].replace("1027/view", "1028/view"))
        for candidates in ([], [item, item], [wrong], [dict(item, summary="TEST PAYLOAD")]):
            with self.subTest(count=len(candidates)), self.assertRaises(ValueError):
                verify(self.case, candidates, example=True)

    def test_new_draft_must_match_both_readbacks(self):
        batches, _ = replay()
        request = draft(batches)
        url = "https://training.invalid.lightning.force.com/lightning/r/Case/500000000009999/view"
        case = dict(caseNumber="00009999", subject=request["Subject"],
                    description=request["Description"], caseUrl=url)
        task = dict(key="KAN-9999", summary="Salesforce case 00009999: DEMO: Branchline billing retest",
                    description=f"Synthetic demo. Salesforce case: {url}\n{case['description']}\n"
                    "Triage the issue and record evidence, remediation and retest before recommending release.")
        with tempfile.TemporaryDirectory() as directory:
            sf, jira = (Path(directory) / f for f in ("case.json", "jira.json"))
            sf.write_text(json.dumps(case))
            jira.write_text(json.dumps([task]))
            self.assertEqual(correlate(batches, sf, jira), ("00009999", "KAN-9999"))
            task["description"] = task["description"].replace("WO-1051", "WO-1050")
            case["description"] = case["description"].replace("WO-1051", "WO-1050")
            sf.write_text(json.dumps(case))
            jira.write_text(json.dumps([task]))
            with self.assertRaisesRegex(ValueError, "batch"):
                correlate(batches, sf, jira)


class Billing(unittest.TestCase):
    def test_balanced_totals_and_retest(self):
        batches, stages = replay()
        for rows in batches.values():
            self.assertEqual((len(rows), sum(r["cents"] for r in rows)), (18, 1100000))
        mismatches = [(r["order_id"], r["imported_account"], r["signed_account"])
                      for r in batches["v1"] if r["result"] != "MATCH"]
        self.assertEqual(mismatches, [("WO-1048", "BA-310", "BA-711"), ("WO-1051", "BA-405", "BA-624")])
        self.assertEqual(stages[0]["exposure"], 125000)
        self.assertEqual((stages[1]["selected"], stages[1]["cents"]), (6, 405000))
        self.assertEqual([s["decision"] for s in stages], ["HOLD"] * 3 + ["READY FOR REVIEW"])
        saved = ROOT / "evidence/replay"
        self.assertEqual(report(batches, stages, correlate(batches)), (saved / "review.md").read_text())
        self.assertEqual(draft(batches), read_json(saved / "intake.json"))

    def test_missing_or_ambiguous_customer_never_defaults(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = shutil.copytree(DATA, Path(directory) / "input")
            path = folder / "crosswalk.csv"
            original = path.read_text()
            for changed, reason in [(original.replace("4,GB,1088", "4,GB,9999"), "MISSING"),
                                    (original + "19,GB,1088,BA-405,Monroe Market\n", "AMBIGUOUS")]:
                path.write_text(changed)
                batches, stages = replay(folder)
                row = next(r for r in batches["v2"] if r["order_id"] == "WO-1051")
                self.assertEqual((row["result"], row["imported_account"]), (reason, None))
                self.assertEqual(stages[-1]["decision"], "HOLD")

    def test_incorrect_route_stale_acceptance_and_missing_ticket(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = shutil.copytree(DATA, Path(directory) / "input")
            for file, old, new, reason in [
                ("queues.csv", "40500,legacy,central", "40500,legacy,legacy", "unsafeRouting"),
                ("retest.csv", "v2,WO-1051", "v1,WO-1051", "awaitingRetest"),
            ]:
                path = folder / file
                original = path.read_text()
                path.write_text(original.replace(old, new))
                self.assertEqual(replay(folder)[1][-1]["rule"], reason)
                path.write_text(original)
            tickets = folder / "tickets.csv"
            tickets.write_text(tickets.read_text().replace("WO-1051,BA-624\n", ""))
            with self.assertRaisesRegex(ValueError, "exactly once"):
                replay(folder)

    def test_unique_rule_for_each_combination(self):
        for flags in itertools.product([False, True], repeat=3):
            self.assertEqual(decide(*flags)[0], "READY FOR REVIEW" if all(flags) else "HOLD")
        with self.assertRaises(ValueError):
            decide(True, True, None)


if __name__ == "__main__":
    unittest.main()
