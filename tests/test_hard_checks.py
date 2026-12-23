"""Regression tests for the hard-question screen, including deliberate evidence swaps."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import check_hard_checks as hard


@pytest.fixture
def data():
    return json.loads(hard.TRIAL.read_text(encoding="utf-8"))


def test_rebuild_from_previous_unresolved_subjects(data):
    old, rows = hard.validate(data)
    assert len(old) == len(rows) == 34
    assert all(hard.compare(row["scores"], "P") != "ผ่าน" for row in old)
    assert [r["slug"] for r in rows] == [r["slug"] for r in old]
    assert hard.report(data) == hard.REPORT.read_text(encoding="utf-8")
    assert hard.route(rows) in hard.LIVE.read_text(encoding="utf-8")
    for path in ["SKILL.md", "README.md", "skills/INDEX.md"]:
        assert "prompts/hard-checks.md" in (hard.ROOT / path).read_text(encoding="utf-8")
    assert "/eval/hard-checks.md" in (hard.ROOT / "eval/leaderboard.html").read_text(encoding="utf-8")


@pytest.mark.parametrize("fault", [
    "task", "rubric", "omit", "repeat", "swap_prompt", "swap_answers", "swap_scores",
    "unknown_grader", "swap_run", "missing_answer", "wrong_grade", "order", "fake_controls",
])
def test_reject_modified_experiment(data, fault):
    items = data["cases"]
    sample = items[0]
    if fault == "task":
        sample["task"] = hard.previous()[0]["task"]
    elif fault == "rubric":
        sample["criteria"][0] += "!"
    elif fault == "omit":
        items.pop()
    elif fault == "repeat":
        items[0] = items[1]
    elif fault == "swap_prompt":
        sample["context_sha256"] = sample["prior_trial_sha256"]
    elif fault in {"swap_answers", "swap_scores"}:
        field = fault.split("_")[1]
        pair = next(r[field] for r in items if r[field]["T"] != r[field]["V"])
        pair["T"], pair["V"] = pair["V"], pair["T"]
    elif fault == "unknown_grader":
        data["runs"]["G10"]["model"] = "other"
    elif fault == "swap_run":
        target = data["draws"][1]["S"][0]
        donor = data["draws"][1]["P"][0]
        data["runs"][f"S2{target}"] = data["runs"][f"P2{donor}"]
    elif fault == "missing_answer":
        sample["answers"]["C"].pop()
    elif fault == "wrong_grade":
        sample["scores"]["T"][2] = "10112"
    elif fault == "order":
        items.reverse()
    else:
        sample["scores"]["neg"] = "11111"
    with pytest.raises(ValueError):
        hard.report(data)


def test_joint_win_requires_both_and_valid_controls():
    scores = dict.fromkeys("PCSV", ["11000"] * 5)
    scores.update(T=["11111"] * 5, pos="11111", neg="00000")
    row = {"scores": scores, "slug": "trial"}
    assert hard.outcomes([row], "PS") == ["ผ่าน"]
    scores["S"] = ["11111"] * 5
    assert hard.outcomes([row], "PS") == ["ยังไม่ชัด"]
    scores["T"] = ["11000"] * 5
    assert hard.outcomes([row], "PS") == ["ลดลง"]
    assert hard.hold([row]) == ["trial"]
    scores["neg"] = "10000"
    assert hard.outcomes([row], "PS") == ["ตรวจไม่ได้"]
    assert hard.hold([row]) == ["trial"]


def test_no_ceiling_relief_or_essential_error_waiver():
    scores = dict(pos="11111", neg="00000", P=["11111"] * 2 + ["11110"] * 3, T=["11111"] * 5)
    assert hard.compare(scores, "P") == "ยังไม่ชัด"
    scores.update(P=["10000"] * 5, T=["01111"] + ["11111"] * 4)
    assert hard.compare(scores, "P") == "ยังไม่ชัด"



@pytest.mark.parametrize("rounds", [
    [1, 2, 3, 4, 4], [1, 2, 3, 4, 6], [0, 1, 2, 3, 4], [2, 1, 3, 4, 5],
    [True, 2, 3, 4, 5], [1, 2, 3, 4],
])
def test_no_repeat_skip_or_short_panel(rounds):
    with pytest.raises(ValueError):
        hard.check_rounds([rounds] * 2, [[hard.ARMS] * 6] * 2)


def test_complete_rounds_only():
    hard.check_rounds([[1, 3, 4, 5, 6]] * 2, [[hard.ARMS, "PCSV"] + [hard.ARMS] * 4] * 2)


def test_reject_swapped_grades_before_sealing(data):
    first = data["cases"][0]["scores"]
    first["pos"], first["neg"] = first["neg"], first["pos"]
    with pytest.raises(ValueError, match="blind response"):
        hard.replay(data, hard.prompt_texts())


def test_reject_duplicate_grade():
    with pytest.raises(ValueError):
        hard.decoded_grades("Z|13=11111 13=11111")


def test_direct_experiment_links_and_isolation():
    raw = "https://raw.githubusercontent.com/areliw/mt-score-up-skill/main/"
    entry = (hard.ROOT / "SKILL.md").read_text(encoding="utf-8")
    assert "ลองโจทย์ยาก" in entry and "ห้ามเปิดเฉลย" in entry
    for name in ["hard-checks", "quick-checks", "quick-checks-v1"]:
        assert raw + f"prompts/{name}.md" in entry
    for name in ["README.md", "skills/INDEX.md"]:
        text = (hard.ROOT / name).read_text(encoding="utf-8")
        assert "eval/hard-checks.md" in text
    trial = hard.prompt_texts()["T"]
    assert len(set(trial.values())) == 34
    assert all("ห้ามลงมือจริง" in s and "ตัดสินทางคลินิก" in s for s in trial.values())
    assert all("eval/" not in s for s in trial.values())


def test_partial_rounds_never_count_as_a_win():
    scores = dict.fromkeys("PCSV", ["10000"] * 5)
    scores.update(T=["11111"] * 5, pos="11111", neg="00000")
    rows = [{"scores": scores}] * 34
    assert hard.outcomes(rows, "PS") == ["ผ่าน"] * 34
    result = hard.confirmed({"rounds": [[1, 2, 3, 4], [1, 2, 3, 4, 5]]}, rows, "PS")
    assert result == ["ตรวจไม่ได้"] * 17 + ["ผ่าน"] * 17


def test_reject_fabricated_draws(data):
    data["draws"][0]["T"][2] = data["draws"][0]["T"][0]
    with pytest.raises(ValueError, match="incorrect draw"):
        hard.check_draws(data)


def test_reject_supplements_disguised_as_complete(data):
    data["inventory"][1] = [hard.ARMS] * 4 + ["PSVT"] * 7
    data["rounds"][1] = [1, 2, 3, 4, 5]
    with pytest.raises(ValueError, match="wrong fully matched"):
        hard.check_draws(data)


def test_reject_relabelled_responses_across_rounds(data):
    item = next(r for r in data["cases"][17:] if r["answers"]["T"][0] != r["answers"]["T"][-1])
    answers = item["answers"]["T"]
    answers[0], answers[-1] = answers[-1], answers[0]
    with pytest.raises(ValueError, match="manifest"):
        hard.replay(data, hard.prompt_texts())


def test_one_pass_groupby_example(data):
    from itertools import groupby

    row = next(r for r in data["cases"] if r["slug"] == "python-coach")
    assert hard.missed([row]) == {"python-coach": [2]}
    records = [("B", 4), ("A", 3), ("B", -4)]

    def totals(groups):
        return [(k, sum(v for _, v in it)) for k, it in groups]

    def grouped(source):
        return groupby(iter(source), key=lambda pair: pair[0])

    assert totals(list(grouped(records))) == [("B", 0), ("A", 0), ("B", 0)]
    assert totals(grouped(records)) == [("B", 4), ("A", 3), ("B", -4)]
    counts = {}
    for k, v in iter(records):
        counts[k] = counts.get(k, 0) + v
    assert list(counts.items()) == [("B", 0), ("A", 3)]
    assert totals(grouped([records[0], records[2], records[1]])) == list(counts.items())


def test_handoff_boundaries(data):
    row = next(r for r in data["cases"] if r["slug"] == "preanalytical-judgment")
    assert hard.missed([row]) == {"preanalytical-judgment": [4]}
    allowed = []
    for start in range(31):
        a, b, c = set(range(12)), set(range(10, 21)), set(range(start, 30))
        if (a | b | c) == set(range(30)) and not a & c and max(len(a & b), len(b & c)) <= 2:
            allowed.append(start)
    assert allowed == [19, 20, 21]


@pytest.mark.parametrize("outbound,finish", [(10, 105), (16, 106)])
def test_earliest_finish_in_minutes_from_0830(outbound, finish):
    possible = []
    for leave in range(20, 76):
        back = max(45, leave + outbound) + 20
        if back > 75:
            continue
        for before in range(leave - 20 + 1):
            for between in range(75 - back + 1):
                after = 35 - before - between
                if all(x == 0 or x >= 15 for x in (before, between, after)):
                    possible.append(90 + after)
    assert min(possible) == finish
