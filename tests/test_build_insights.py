from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from build_insights import compute, safe_json_for_script, write_html


def _skill(skills: Path, slug: str, status: str = "draft", body: str = "body") -> str:
    text = f"---\nskill: {slug}\ntitle: ชื่อ {slug}\nstatus: {status}\n---\n# {slug}\n\n{body}\n\n## ใช้เมื่อ\n- ทดสอบ\n"
    (skills / f"{slug}.md").write_text(text, encoding="utf-8")
    return text


def _registry(slug: str, text: str) -> dict:
    from check_maturity_gate import body_hash

    return {slug: {"body_hash": body_hash(text)}}


def test_compute_selects_one_best_row_and_keeps_effect_separate_from_delta_tier(
    tmp_path: Path,
) -> None:
    skills = tmp_path / "skills"
    skills.mkdir()
    text = _skill(skills, "card")
    rows = [
        {
            "skill": "card.md",
            "delta": 3,
            "effect": "lift",
            "method": "manual",
            "tier": "manual",
        },
        {"skill": "card.md", "delta": 0.5, "effect": "neutral", "method": "legacy"},
    ]
    result = compute(rows, _registry("card", text), set(), skills)
    assert result["record_count"] == 2
    assert result["n"] == 1
    item = result["items"][0]
    assert item["method"] == "legacy"
    assert item["effect"] == "neutral"
    assert item["tier"] == "lift"  # descriptive delta bucket, not the recorded effect


def test_compute_is_reproducible_and_marks_stale_and_lab_from_inputs(
    tmp_path: Path,
) -> None:
    skills = tmp_path / "skills"
    skills.mkdir()
    original = _skill(skills, "lab-card", "semi-stable")
    rows = [{"skill": "lab-card.md", "delta": 1, "effect": "rescued", "method": "x3"}]
    registry = _registry("lab-card", original)
    first = compute(rows, registry, {"lab-card"}, skills)
    second = compute(rows, registry, {"lab-card"}, skills)
    assert first == second
    assert first["items"][0]["lab"] is True
    assert first["items"][0]["cat"] == "clinical"
    _skill(skills, "lab-card", "semi-stable", "changed body")
    assert compute(rows, registry, {"lab-card"}, skills)["items"][0]["stale"] is True


def test_compute_rejects_inventory_mismatch_and_unsupported_effect(
    tmp_path: Path,
) -> None:
    skills = tmp_path / "skills"
    skills.mkdir()
    text = _skill(skills, "card")
    row = {"skill": "card.md", "delta": 0, "effect": "neutral", "method": "legacy"}
    with pytest.raises(ValueError, match="mismatch"):
        compute([row], {}, set(), skills)
    with pytest.raises(ValueError, match="unsupported effect"):
        compute([{**row, "effect": "made-up"}], _registry("card", text), set(), skills)
    _skill(skills, "unregistered")
    with pytest.raises(ValueError, match="extra_inventory"):
        compute([row], _registry("card", text), set(), skills)


def test_compute_rejects_registry_skill_missing_from_inventory(tmp_path: Path) -> None:
    skills = tmp_path / "skills"
    skills.mkdir()
    row = {"skill": "missing.md", "delta": 0, "effect": "neutral", "method": "legacy"}
    with pytest.raises(ValueError, match="missing_inventory"):
        compute([row], {"missing": {"body_hash": "0" * 12}}, set(), skills)


def test_safe_json_for_script_escapes_html_breakout_characters() -> None:
    rendered = safe_json_for_script({"label": "</script>&<tag>"})
    assert "</script>" not in rendered
    assert "\\u003c/script\\u003e\\u0026\\u003ctag\\u003e" in rendered


def test_write_html_rejects_bad_template_without_overwriting_existing_output(
    tmp_path: Path,
) -> None:
    template = tmp_path / "template.html"
    output = tmp_path / "leaderboard.html"
    template.write_text("no placeholder", encoding="utf-8")
    output.write_text("keep this", encoding="utf-8")
    with pytest.raises(ValueError, match="exactly one"):
        write_html({"label": "x"}, template, output)
    assert output.read_text(encoding="utf-8") == "keep this"


def test_negative_delta_can_still_be_neutral(tmp_path: Path) -> None:
    skills = tmp_path / "skills"
    skills.mkdir()
    text = _skill(skills, "example")
    rows = [
        {"skill": "example.md", "delta": -0.67, "effect": "neutral", "method": "x3"}
    ]
    result = compute(rows, _registry("example", text), set(), skills)
    assert result["items"][0]["tier"] == "back"
    assert result["backfires"] == []


def test_public_categories_and_effects_match_source(repo_root: Path, tmp_path: Path) -> None:
    import json
    from build_insights import CATALOG, catalog_info, lab_cards, write_md

    data = json.loads(
        (repo_root / "eval/insights-data.json").read_text(encoding="utf8")
    )
    readme = (repo_root / "README.md").read_text(encoding="utf8")
    catalog = catalog_info(readme)
    registry = json.loads((repo_root / "eval/ab-coverage.json").read_text(encoding="utf8"))
    scores = json.loads((repo_root / "eval/_ab_slim.json").read_text(encoding="utf8"))
    lab = lab_cards(readme, CATALOG, 2, set(registry))
    rebuilt = compute(scores, registry, lab, catalog=catalog)
    assert data == rebuilt
    write_html(rebuilt, path=tmp_path / "leaderboard.html")
    write_md(rebuilt, path=tmp_path / "INSIGHTS.md")
    for name in ("leaderboard.html", "INSIGHTS.md"):
        assert (tmp_path / name).read_text(encoding="utf8") == (
            repo_root / "eval" / name
        ).read_text(encoding="utf8")
    terms = {x["slug"]: x["search_terms"] for x in data["items"]}
    assert "รับสิ่งส่งตรวจ" in terms["preanalytical-judgment"]
    assert "ปัสสาวะ" in terms["urinalysis-judgment"]
    assert {x["slug"] for x in data["items"]} == set(catalog)
    assert len(data["backfires"]) == data["effects"]["backfire"]
    assert all(x["effect"] == "backfire" for x in data["backfires"])
    assert catalog["git-workflow-judgment"][0] == "tools"
    assert catalog["writing-judgment"][0] == "comms"
    assert all(x["cat"] == catalog[x["slug"]][0] for x in data["items"])


def test_insights_preserves_pipe_in_label(tmp_path: Path) -> None:
    from build_insights import write_md

    text = _skill(tmp_path, "test-card")
    data = compute([{"skill": "test-card.md", "delta": 0, "effect": "neutral"}],
                   _registry("test-card", text), set(), tmp_path)
    data["items"][0]["label"] = "QC | EQA"
    target = tmp_path / "report.md"
    write_md(data, target)
    assert r"[QC \| EQA]" in target.read_text(encoding="utf-8")
