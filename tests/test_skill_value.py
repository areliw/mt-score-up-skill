"""Check both directions of the main decision, including zero net change."""
from dataclasses import replace
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_skill_value as value


def pair(p, t):
    return {"scores": {"P": p, "T": t, "pos": "11111", "neg": "00000"}}


def test_do_not_cancel_harm_or_count_extra_detail_as_a_rescue():
    row = pair(["01111", "10000", "10000", "01111", "11111"],
               ["10000", "01111", "11111", "01111", "11111"])
    got = value.compare_rows([row], "P", "T")
    assert (got.rescue, got.harm, got.both, got.neither) == (1, 1, 2, 1)
    assert got.net == 0 and got.n == 5
    assert got.more == 8 and got.less == 4
    assert value.compare_rows([row], "T", "P") == replace(got, more=4, less=8)


@pytest.mark.parametrize("problem", ["missing", "corrupt", "control", "shift"])
def test_fail_closed(problem):
    row = pair(["11111"] * 5, ["11111"] * 5)
    if problem == "missing":
        row["scores"]["T"].pop()
    elif problem == "corrupt":
        row["scores"]["T"][2] = "110x0"
    elif problem == "control":
        row["scores"]["neg"] = "10000"
    else:
        row["scores"]["P"] = "11111"
    with pytest.raises(ValueError):
        value.compare_rows([row], "P", "T")


def test_report_matches_original_panel():
    assert value.render() == value.OUT.read_text(encoding="utf-8")
    rows = value.original.read(value.original.TRIAL)["cases"]
    assert len(rows) == 33
    for arm in "CSHT":
        result = value.compare_rows(rows, "P", arm)
        def first(a):
            return sum(x.startswith("1") for r in rows for x in r["scores"][a])

        assert result.n == 165
        assert result.net == first(arm) - first("P")
        assert (result.rescue, result.harm) == {"C": (3, 1), "S": (3, 4),
                                               "H": (3, 0), "T": (3, 5)}[arm]


def test_workflow_in_reach():
    for file in ("README.md", "skills/INDEX.md", "eval/README.md", "eval/IMPROVE-PLAYBOOK.md",
                 "scripts/leaderboard.template.html.in", "eval/leaderboard.html"):
        assert "skill-value.md" in (value.ROOT / file).read_text(encoding="utf8")
    index = (value.ROOT / "skills/INDEX.md").read_text(encoding="utf8")
    assert "(../eval/skill-value.md) อ่านหลังจบการฝึกเท่านั้น" in index
