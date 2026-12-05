import json
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/job-fit-check/scripts/score.py"
sys.path.insert(0, str(SCRIPT.parent))
from score import score  # noqa: E402


def req(i, grade, type_="must", category="skills", evidence="resume line"):
    return {"id": f"r{i}", "text": f"req {i}", "type": type_, "category": category,
            "grade": grade, "evidence": evidence if grade else "no evidence"}


def run(*reqs, **weights):
    return score({"requirements": list(reqs), "category_weights": weights})


class ScoreTests(unittest.TestCase):
    def test_all_top_grades(self):
        out = run(req(1, 3), req(2, 3, "nice"))
        self.assertEqual((out["score"], out["verdict"]), (100, "Strong fit - apply"))

    def test_must_weighs_three_times_nice(self):
        self.assertEqual(run(req(1, 3), req(2, 0, "nice"))["score"], 75)

    def test_category_weight(self):
        out = run(req(1, 3), req(2, 0, category="tools"), tools=0.5)
        self.assertEqual(out["uncapped_score"], 67)

    def test_missing_must_caps_at_60(self):
        out = run(*[req(i, 3) for i in range(9)], req(9, 0))
        self.assertEqual((out["score"], out["uncapped_score"]), (60, 90))
        self.assertIn("must-have missing", out["verdict"])
        self.assertEqual(out["missing_must_haves"], ["req 9"])

    def test_missing_nice_does_not_cap(self):
        out = run(*[req(i, 3) for i in range(9)], req(9, 0, "nice"))
        self.assertGreater(out["score"], 90)

    def test_low_score_with_missing_must(self):
        self.assertEqual(run(req(1, 0), req(2, 1))["verdict"], "Skip or upskill first")

    def test_band_edges(self):
        # n nice requirements at grade 3 out of 20 gives n*5 percent
        for n, word in [(16, "Strong"), (15, "Good"), (13, "Good"),
                        (12, "Stretch"), (10, "Stretch"), (9, "Skip")]:
            out = run(*[req(i, 3 if i < n else 0, "nice") for i in range(20)])
            self.assertTrue(out["verdict"].startswith(word), (n, out))

    def test_half_rounds_up(self):
        # 1 of 8 equal requirements = 12.5
        out = run(*[req(i, 3 if i == 0 else 0, "nice") for i in range(8)])
        self.assertEqual(out["score"], 13)

    def test_sub_scores(self):
        out = run(req(1, 3), req(2, 0, "nice", "domain"))
        self.assertEqual(out["sub_scores"], {"skills": 100, "domain": 0})

    def test_rejects_bad_input(self):
        bad = [
            {"requirements": []},
            {"requirements": [req(1, 4)]},
            {"requirements": [req(1, True)]},
            {"requirements": [req(1, 2, type_="should")]},
            {"requirements": [req(1, 2, category="vibes")]},
            {"requirements": [req(1, 2, evidence="  ")]},
            {"requirements": [req(1, 2), req(1, 2)]},
            {"requirements": [req(1, 2)], "category_weights": {"skills": 0}},
            {"requirements": [req(1, 2)], "category_weights": {"skill": 1}},
        ]
        for data in bad:
            with self.assertRaises(ValueError, msg=data):
                score(data)

    def test_command_line(self):
        ok = subprocess.run([sys.executable, str(SCRIPT)], capture_output=True, text=True,
                            input=json.dumps({"requirements": [req(1, 3)]}))
        self.assertEqual(json.loads(ok.stdout)["score"], 100)
        bad = subprocess.run([sys.executable, str(SCRIPT)], capture_output=True,
                             text=True, input="not json")
        self.assertEqual(bad.returncode, 1)
        self.assertTrue(bad.stderr.startswith("error:"))


if __name__ == "__main__":
    unittest.main()
