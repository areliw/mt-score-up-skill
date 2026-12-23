"""Negative controls for the separate, fresh-question evaluation."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import check_fresh_checks as fresh


@pytest.fixture
def data():
    return json.loads(fresh.TRIAL.read_text(encoding="utf-8"))


def test_same_live_subjects_as_previous_unresolved_set():
    subjects = fresh.roster()
    assert len(subjects) == 39
    assert set(fresh.prompts()) == set(subjects)
    assert set(fresh.old.contexts()) - set(subjects) == {
        "cv-judgment", "manuscript-judgment", "mt-law-ethics-judgment", "immunoassay-judgment",
    }


def test_public_report(data):
    assert fresh.report(data) == fresh.REPORT.read_text(encoding="utf-8")
    pilot, latest = fresh.validate(data)
    assert len({row["task"] for row in pilot + latest}) == 78
    for row in latest:
        assert row["context_sha256"] != row["previous_sha256"]


@pytest.mark.parametrize("damage", [
    "wrong_slug", "double", "old", "rubric", "missing", "bad_bits", "string", "blank",
    "wrong_context", "wrong_pilot", "missing_run", "wrong_author", "replayed_run",
])
def test_no_silent_evidence_substitution(data, damage):
    sample = data["cases"][-1]
    if damage == "wrong_slug":
        sample["slug"] = "immunoassay-judgment"
    elif damage == "double":
        sample["task"] = data["cases"][0]["task"]
    elif damage == "old":
        sample["task"] = json.loads(fresh.old.TRIAL.read_text(encoding="utf-8"))["cases"][0]["task"]
    elif damage == "rubric":
        sample["criteria"][1] = "ไม่ต้องตรวจข้อนี้"
    elif damage == "missing":
        sample["scores"]["T"].pop()
    elif damage == "bad_bits":
        sample["scores"]["P"][0] = "11112"
    elif damage == "string":
        sample["answers"]["S"] = "abcde"
    elif damage == "blank":
        sample["answers"]["C"][2] = "  "
    elif damage == "wrong_context":
        sample["context_sha256"] = sample["previous_sha256"]
    elif damage == "wrong_pilot":
        data["pilot"]["header"] += "!"
    elif damage == "missing_run":
        del data["runs"]["S11"]
    elif damage == "wrong_author":
        data["runs"]["G10"]["model"] = data["runs"]["T11"]["model"]
    else:
        data["runs"]["C11"] = data["runs"]["P11"]
    with pytest.raises(ValueError):
        fresh.report(data)


def test_failed_control_voids_same_case_for_every_arm(data):
    row = data["cases"][-1]
    row["scores"]["neg"] = "11111"
    assert fresh.outcomes([row], "PCS") == ["ตรวจไม่ได้"]
    line = fresh.table([row])[-1]
    assert line.startswith(f"| [{row['slug']}]")
    assert line.endswith("ตรวจไม่ได้ | ตรวจไม่ได้ | ตรวจไม่ได้ |")


def test_pilot_does_not_count_as_confirmation(data):
    pilot, latest = fresh.validate(data)
    original = fresh.render(pilot, latest).split("## ชุด A")[0]
    for case in data["cases"][:39]:
        case["scores"]["P"] = ["00000"] * 5
        case["scores"]["T"] = ["11111"] * 5
    assert fresh.render(pilot, latest).split("## ชุด A")[0] == original


@pytest.mark.parametrize("field", ["answers", "scores", "key"])
def test_formally_valid_forgery_is_rejected(data, field):
    if field == "key":
        data["runs"]["T31"]["prompt_key"] = "0" * 64
    else:
        target = next(row[field] for row in data["cases"][39:] if row[field]["P"] != row[field]["T"])
        target["P"], target["T"] = target["T"], target["P"]
    with pytest.raises(ValueError, match="frozen run evidence changed"):
        fresh.report(data)


def test_active_links():
    for path in ["README.md", "SKILL.md", "skills/INDEX.md"]:
        assert "prompts/quick-checks.md" in (fresh.ROOT / path).read_text(encoding="utf-8")
    assert "/eval/fresh-checks.md" in (fresh.ROOT / "eval/leaderboard.html").read_text(encoding="utf-8")



def test_routing_matches_measured_declines(data):
    _, panel = fresh.validate(data)
    held = set(fresh.held_back(panel))
    for row in panel:
        calls = [fresh.compare(row["scores"], a) for a in "PS"]
        assert (row["slug"] in held) == bool({"ลดลง", "ตรวจไม่ได้"} & set(calls))
    assert "quick-checks-v1.md" in (fresh.ROOT / "SKILL.md").read_text(encoding="utf-8")
    assert fresh.routing_note(panel) in fresh.LIVE.read_text(encoding="utf-8")
