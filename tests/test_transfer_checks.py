"""Guard the complete, matched five-round experiment against plausible mistakes."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_transfer_checks as trial


@pytest.fixture
def data():
    return trial.read(trial.TRIAL)


def test_roster_and_new_cases(data):
    before, rows = trial.validate(data)
    assert len(before) == len(rows) == 33
    assert [r["slug"] for r in rows] == [r["slug"] for r in before]
    assert "python-coach" not in {r["slug"] for r in rows}
    assert len({row["task"] for row in rows}) == 33
    assert len(data["runs"]) == 32
    assert trial.report(data) == trial.REPORT.read_text(encoding="utf-8")
    assert trial.route(rows) in trial.LIVE.read_text(encoding="utf-8")
    assert "](./hard-checks.md)" in trial.route(rows)
    prior = (trial.ROOT / "prompts/hard-checks.md").read_text(encoding="utf-8")
    for name in trial.hold(rows):
        assert f"### {name}\n" in prior
        assert name not in prior.split("## วิธีตอบร่วม")[0]
    assert "บทที่อยู่ในรายการใช้ขั้นตอน “ลองโจทย์ยาก”" in (
        trial.ROOT / "SKILL.md").read_text(encoding="utf-8")


@pytest.mark.parametrize("kind", [
    "old_task", "criterion", "swap_scores", "swap_answers", "swap_labels", "repeat_round",
    "missing_arm", "duplicate_run", "wrong_version", "order", "lost_answer", "wrong_judge",
    "bad_score", "answer_type", "bad_control", "missing_case", "tool", "change_model",
])
def test_no_evidence_tampering(data, kind):
    items = data["cases"]
    sample = items[0]
    if kind == "old_task":
        sample["task"] = trial.previous()[0]["task"]
    elif kind == "criterion":
        sample["criteria"].reverse()
    elif kind in {"swap_scores", "swap_answers"}:
        field = kind.removeprefix("swap_")
        pair = next(r[field] for r in items if r[field]["H"] != r[field]["T"])
        pair["H"], pair["T"] = pair["T"], pair["H"]
    elif kind == "swap_labels":
        sample["slug"] = items[1]["slug"]
    elif kind == "repeat_round":
        data["rounds"][1] = data["rounds"][0]
    elif kind == "missing_arm":
        del sample["answers"]["C"]
    elif kind == "duplicate_run":
        data["runs"]["J1"] = data["runs"]["J0"]
    elif kind == "wrong_version":
        sample["contexts"]["T"] = sample["contexts"]["H"]
    elif kind == "order":
        items.reverse()
    elif kind == "lost_answer":
        sample["answers"]["T"].pop()
    elif kind == "wrong_judge":
        data["blind_grades"]["J0"] = data["blind_grades"]["J1"]
    elif kind == "bad_score":
        sample["scores"]["C"][0] = "11112"
    elif kind == "answer_type":
        sample["answers"]["P"] = "abcde"
    elif kind == "bad_control":
        sample["scores"]["neg"] = "11111"
    elif kind == "missing_case":
        items.pop()
    elif kind == "tool":
        data["runs"]["J3"]["tools"] = 1
    else:
        data["runs"]["J3"]["model"] = "different"
    with pytest.raises(ValueError):
        trial.validate(data)


@pytest.mark.parametrize("ids", [[1, 2, 3, 4], [1, 2, 3, 4, 4], [2, 1, 3, 4, 5],
                                 [1, 2, 3, 4, 6], [True, 2, 3, 4, 5]])
def test_no_missing_or_cherry_picked_rounds(ids):
    with pytest.raises(ValueError):
        trial.check_schedule(ids, [trial.ARMS] * 6)


def test_incomplete_batches_replaced_in_full():
    trial.check_schedule([1, 3, 4, 5, 6], [trial.ARMS, "PSHT"] + [trial.ARMS] * 4)
    with pytest.raises(ValueError):
        trial.check_schedule([1, 2, 3, 4, 5], [trial.ARMS, "PSHT"] + [trial.ARMS] * 4)


def test_inventory_stops_after_fifth_match():
    with pytest.raises(ValueError):
        trial.check_schedule([1, 2, 3, 4, 5], [trial.ARMS] * 6)


def test_older_version_and_reviewer_controls():
    scores = {a: ["11000"] * 5 for a in trial.ARMS}
    scores.update(T=["11111"] * 5, pos="11111", neg="00000")
    row = {"slug": "x", "scores": scores}
    assert trial.outcomes([row], "PSH") == ["ผ่าน"]
    scores["H"] = scores["T"]
    assert trial.outcomes([row], "PSH") == ["ยังไม่ชัด"]
    scores["T"] = ["11100"] * 5
    assert trial.outcomes([row], "PSH") == ["ลดลง"]
    assert trial.hold([row]) == ["x"]
    scores["neg"] = "10000"
    assert trial.outcomes([row], "PSH") == ["ตรวจไม่ได้"]
    assert trial.hold([row]) == ["x"]


def test_experiment_discoverable():
    index = (trial.ROOT / "skills/INDEX.md").read_text(encoding="utf-8")
    assert "เฉพาะเมื่อผู้ใช้ขอ [ลองฉบับตรวจซ้ำ]" in index
    for rel in ["SKILL.md", "README.md", "skills/INDEX.md"]:
        assert "prompts/transfer-checks.md" in (trial.ROOT / rel).read_text(encoding="utf-8")
    for rel in ["scripts/leaderboard.template.html.in", "eval/leaderboard.html"]:
        assert "/eval/transfer-checks.md" in (trial.ROOT / rel).read_text(encoding="utf-8")
