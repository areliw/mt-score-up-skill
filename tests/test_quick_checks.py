"""Regression cases for partial batches, invalid controls and misleading wins."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import check_quick_checks as trial


def sample():
    return {"pos": "11111", "neg": "00000", "P": ["11000"] * 5,
            "C": ["11111"] * 5, "T": ["11111"] * 5}


def test_recompute_full_report_and_reject_fabricated_number():
    data = json.loads(trial.TRIAL.read_text(encoding="utf-8"))
    actual = trial.REPORT.read_text(encoding="utf-8")
    assert trial.report(data) == actual
    row = data["cases"][0]
    before = row["scores"]["T"][0]
    row["scores"]["T"][0] = "00000" if "1" in before else "11111"
    assert trial.report(data) != actual


def test_no_credit_for_ceiling_or_conflicting_cases():
    scores = sample()
    assert trial.compare(scores, "P") == "ผ่าน"
    assert trial.compare(scores, "C") == "ยังไม่ชัด"
    assert trial.combine(["ผ่าน", "ยังไม่ชัด"]) == "ยังไม่ชัด"
    assert trial.combine(["ผ่าน", "ลดลง"]) == "ลดลง"
    assert trial.combine(["ผ่าน", "ตรวจไม่ได้"]) == "ตรวจไม่ได้"
    scores["T"] = ["10000"] * 5
    assert trial.compare(scores, "P") == "ลดลง"


def test_essential_check_variance_and_minimum_margin():
    scores = sample()
    scores["T"][0] = "01111"
    assert trial.compare(scores, "P") == "ยังไม่ชัด"
    scores["T"] = ["11111", "11111", "11111", "10000", "10000"]
    assert trial.compare(scores, "P") == "ยังไม่ชัด"
    scores["P"] = ["11100"] * 5
    scores["T"] = ["11110"] * 4 + ["11100"]
    assert trial.compare(scores, "P") == "ผ่าน"
    scores["T"][0] = "11000"
    assert trial.compare(scores, "P") == "ยังไม่ชัด"


@pytest.mark.parametrize("control,bits", [
    ("pos", "01111"), ("neg", "10000"), ("pos", "11100"), ("neg", "01110"),
])
def test_failed_control_prevents_claim(control, bits):
    scores = sample()
    scores[control] = bits
    assert trial.compare(scores, "P") == "ตรวจไม่ได้"


def test_reject_incomplete_or_invalid_score():
    with pytest.raises(ValueError):
        trial.grade("10119")
    scores = sample()
    scores["P"].pop()
    with pytest.raises(ValueError):
        trial.compare(scores, "P")


@pytest.mark.parametrize("damage", ["missing", "duplicate", "stale", "empty"])
def test_ledger_must_cover_entire_frozen_set(damage):
    data = json.loads(trial.TRIAL.read_text(encoding="utf-8"))
    cases = data["cases"]
    if damage == "missing":
        cases.pop()
    elif damage == "duplicate":
        cases.append(cases[0])
    elif damage == "stale":
        cases[0]["context_sha256"] = "0" * 64
    else:
        cases[0]["answers"]["P"][0] = ""
    with pytest.raises(ValueError):
        trial.report(data)



@pytest.mark.parametrize("damage", ["hash", "metadata", "task", "criteria", "string", "control"])
def test_reject_wrong_types_and_blank_evidence(damage):
    data = json.loads(trial.TRIAL.read_text(encoding="utf-8"))
    row = data["cases"][0]
    if damage == "hash":
        data["first_draft_sha256"][row["slug"]] = ""
    elif damage == "metadata":
        data["runs"][row["group"]] = {}
    elif damage == "task":
        row["task"] = "  "
    elif damage == "criteria":
        row["criteria"] = "abcde"
    elif damage == "string":
        row["answers"]["P"] = "abcde"
    else:
        row["positive"] = "   "
    with pytest.raises(ValueError):
        trial.report(data)
