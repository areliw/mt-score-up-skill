"""Check the public GitHub entry point against independent source files, offline."""
from __future__ import annotations

import re
import shutil
from pathlib import Path

import pytest

from conftest import run_script

RAW = "https://raw.githubusercontent.com/areliw/mt-score-up-skill/main/"


def field(text: str, key: str) -> str:
    header = text.split("\n---", 1)[0]
    match = re.search(rf"^{key}:\s*(.+)$", header, re.M)
    assert match, key
    return match[1].split(" #", 1)[0].strip().strip("\"'")


def test_github_entrypoint(repo_root: Path) -> None:
    entry = (repo_root / "SKILL.md").read_text(encoding="utf-8")
    assert entry.startswith("---\n")
    assert field(entry, "name") == "mt-score-up-skill"
    assert 0 < len(field(entry, "description")) <= 1024
    assert RAW + "SKILL.md" in (repo_root / "README.md").read_text(encoding="utf-8")
    targets = re.findall(r"\]\((https?://[^)]+)\)", entry)
    assert RAW + "skills/INDEX.md" in targets
    for url in targets:
        assert url.startswith(RAW)
        path = url.removeprefix(RAW)
        assert re.fullmatch(r"skills/(?:INDEX|[a-z0-9-]+)\.md", path)
        assert (repo_root / path).is_file()


def test_index_routes_every_card_once(repo_root: Path) -> None:
    index = (repo_root / "skills/INDEX.md").read_text(encoding="utf-8")
    cards = {p.stem: p for p in (repo_root / "skills").glob("*.md")
             if p.stem not in {"README", "INDEX"}}
    rows = [line for line in index.splitlines() if line.startswith("| `")]
    assert len(rows) == len(cards)
    for row in rows:
        slug, title, needs, status, edited, url = split_row(row)
        name = slug.strip("`")
        source = cards.pop(name).read_text(encoding="utf-8")
        assert field(source, "skill") == name
        assert title == field(source, "title")
        assert needs == field(source, "needs").split()[0]
        assert status == field(source, "status")
        assert edited == field(source, "last_edited")
        assert url == f"{RAW}skills/{name}.md"
    assert not cards


def split_row(row: str) -> list[str]:
    cells = re.split(r"(?<!\\)\|", row)[1:-1]
    return [v.strip().replace(r"\|", "|") for v in cells]


def test_title_with_pipe(repo_root: Path, tmp_path: Path) -> None:
    for folder in ("scripts", "skills", "prompts"):
        (tmp_path / folder).mkdir()
    for path in ("scripts/build_triage.py", "prompts/triage.md"):
        shutil.copyfile(repo_root / path, tmp_path / path)
    card = Path("skills/poct-judgment.md")
    source = (repo_root / card).read_text(encoding="utf-8")
    (tmp_path / card).write_text(re.sub(r"^title: .*", "title: QC | EQA", source, flags=re.M),
                                 encoding="utf-8")
    result = run_script(tmp_path, "build_triage.py")
    assert result.returncode == 0, result.stderr
    index = (tmp_path / "skills/INDEX.md").read_text(encoding="utf-8")
    row, = [s for s in index.splitlines() if s.startswith("| `")]
    assert split_row(row)[1] == "QC | EQA"


@pytest.mark.parametrize("slug", ["../outside", "wrong-owner"])
def test_router_refuses_misaddressed_card(repo_root: Path, tmp_path: Path, slug: str) -> None:
    for folder in ("scripts", "skills", "prompts"):
        (tmp_path / folder).mkdir()
    for path in ("scripts/build_triage.py", "prompts/triage.md"):
        shutil.copyfile(repo_root / path, tmp_path / path)
    card = Path("skills/poct-judgment.md")
    source = (repo_root / card).read_text(encoding="utf-8")
    (tmp_path / card).write_text(source.replace("skill: poct-judgment", f"skill: {slug}", 1),
                                 encoding="utf-8")
    result = run_script(tmp_path, "build_triage.py")
    assert result.returncode != 0 and card.name in result.stderr
    assert not (tmp_path / "skills/INDEX.md").exists()
