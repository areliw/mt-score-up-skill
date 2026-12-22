#!/usr/bin/env python3
"""Build evidence-bounded insight artifacts from the canonical A/B registry."""

from __future__ import annotations
import json
import re
import sys
from collections import Counter
from pathlib import Path
from ab_tier import index_by_slug, load_rows
from build_triage import frontmatter_value, use_when
from check_maturity_gate import VALID, body_hash

ROOT = Path(__file__).resolve().parent.parent
SLIM, REGISTRY, README, SKILLS = (
    ROOT / "eval/_ab_slim.json",
    ROOT / "eval/ab-coverage.json",
    ROOT / "README.md",
    ROOT / "skills",
)
DATA_OUT, MD_OUT, HTML_OUT = (
    ROOT / "eval/insights-data.json",
    ROOT / "eval/INSIGHTS.md",
    ROOT / "eval/leaderboard.html",
)
TEMPLATE = ROOT / "scripts/leaderboard.template.html.in"
EFFECTS = {"lift", "rescued", "neutral", "backfire"}
ALIASES = {
    "preanalytical-judgment": "รับสิ่งส่งตรวจ เก็บสิ่งส่งตรวจ เจาะเลือด ส่งตัวอย่าง",
    "urinalysis-judgment": "ปัสสาวะ สารน้ำในร่างกาย",
    "clinchem-judgment": "ควบคุมคุณภาพ เคมีคลินิก",
    "result-release-judgment": "รายงานผล แจ้งค่าวิกฤต แก้ไขผล ส่งเวร",
    "bloodbank-judgment": "ให้เลือด จ่ายเลือด ตรวจหมู่เลือด",
    "blood-donor-component-judgment": "บริจาคเลือด ส่วนประกอบเลือด",
    "hematology-judgment": "ความสมบูรณ์ของเม็ดเลือด สเมียร์เลือด การแข็งตัวของเลือด",
    "method-validation-stats": "เปรียบเทียบวิธีตรวจ ทวนสอบวิธี",
}
CAT_TH = {
    "clinical": "งานแล็บ",
    "research": "งานวิจัยและสถิติ",
    "tools": "โค้ดและข้อมูล",
    "AImeta": "การใช้ AI",
    "comms": "การสื่อสาร",
    "career": "ชีวิตและอาชีพ",
    "business": "บริหารแล็บและขาย IVD",
    "other": "การจัดการ",
}
HEADINGS = {
    "งานแล็บ": "clinical",
    "งานวิจัย": "research",
    "โค้ด": "tools",
    "ใช้ AI": "AImeta",
    "สื่อสาร": "comms",
    "ชีวิต": "career",
    "บริหารแล็บ": "business",
    "จัดการ": "other",
}
LABELS = {
    "ivd-sales-judgment": "ขายน้ำยา/IVD",
    "content-creator-judgment": "ทำคอนเทนต์/เพจให้ความรู้",
    "mt-career-judgment": "เส้นทางอาชีพ MT",
    "anti-hallucination": "กัน AI มั่ว",
    "mt-exam-strategy-judgment": "กลยุทธ์สอบใบประกอบ",
    "polite-but-clear": "พูดสุภาพแต่ชัด",
    "report-up-judgment": "รายงานขึ้นบน",
    "pubmed-search-judgment": "ค้น PubMed",
    "r2r-research-proposal": "เขียน proposal R2R",
    "literature-review-judgment": "ทบทวนวรรณกรรม",
    "parasitology-judgment": "ปรสิตวิทยา",
    "lead-intelligence-judgment": "หาลีดลูกค้า",
    "token-budget-judgment": "คุม token/งบ AI",
    "what-skill-do-i-need": "เลือกสกิลไหนดี",
    "spreadsheet-judgment": "ใช้ Excel/Sheets",
    "ikigai-finder": "หาทิศชีวิต (ikigai)",
    "professional-voice-exit-judgment": "ทน/พูด/ลาออก",
    "writing-judgment": "เขียนงานยาว",
    "blood-donor-component-judgment": "ผู้บริจาค/ส่วนประกอบเลือด",
    "histotech-cytology-judgment": "ชิ้นเนื้อ/เซลล์วิทยา",
    "ai-assistant-calibration": "ตั้ง AI ให้คม",
    "critical-appraisal-judgment": "ประเมินงานวิจัย",
    "data-project-survival": "เอาตัวรอดงาน data",
    "financial-statement-judgment": "อ่านงบการเงิน",
    "marketing-judgment": "การตลาด",
    "ml-judgment": "ตัดสินใจ ML",
    "optimization-judgment": "optimization",
    "photography-judgment": "ถ่ายภาพ",
    "research-design-judgment": "ออกแบบงานวิจัย",
    "sales-psychology-judgment": "จิตวิทยาการขาย",
    "sample-size-power": "คำนวณ n/power",
    "self-development-coach": "พัฒนาตัวเอง",
    "molecular-judgment": "อณูชีววิทยา",
    "clinical-correlation-judgment": "เชื่อมผลแล็บ-คลินิก",
    "pharmacology-judgment": "เภสัชวิทยา",
    "chemistry-interpretation-judgment": "แปลผลเคมีคลินิก",
    "receiving-review-judgment": "รับ/กรอง feedback",
    "tdd-judgment": "เขียนเทสต์ก่อน",
    "choose-stat-test": "เลือกสถิติ",
    "self-improving-agent": "AI เรียนรู้ตัวเอง",
    "pathology-judgment": "พยาธิวิทยา",
    "result-release-judgment": "ปล่อยผลแล็บ",
    "source-credibility-judgment": "ประเมินแหล่งข้อมูล",
    "mt-law-ethics-judgment": "กฎหมาย/จรรยาบรรณ MT",
    "crm-judgment": "จัดการลูกค้า CRM",
    "cv-judgment": "computer vision",
    "progress-tracker": "ติดตามงาน",
    "python-coach": "โค้ช Python",
    "r2r-stats": "สถิติ R2R",
    "lab-management-judgment": "บริหารแล็บ",
    "applied-microbiology-judgment": "จุลชีววิทยาประยุกต์",
    "hematology-judgment": "โลหิตวิทยา",
    "clinmicro-judgment": "จุลชีววิทยาคลินิก",
    "immunoassay-judgment": "immunoassay/serology",
    "debugging-judgment": "ดีบักโค้ด",
    "interprofessional-communication-judgment": "สื่อสารข้ามวิชาชีพ",
    "db-judgment": "ฐานข้อมูล",
    "explain-simply": "อธิบายให้ง่าย",
    "finance-judgment": "การเงิน/ลงทุน",
    "manuscript-judgment": "เขียน manuscript",
    "lab-clinic-business-judgment": "เปิดแล็บ/คลินิก",
    "ai-agent-team": "ตั้งทีม AI",
    "digital-judgment": "PDPA/ดิจิทัล",
    "never-lose-a-file": "ไม่ทำไฟล์หาย",
    "clinchem-judgment": "เคมีคลินิก QC",
    "know-yourself": "รู้จักตัวเอง",
    "toxicology-judgment": "พิษวิทยา",
    "infection-control-judgment": "ควบคุมติดเชื้อ",
    "bloodbank-judgment": "ธนาคารเลือด",
    "offload-to-automation": "ยกงานให้ automation",
}


LAB = "### 🩸 งานแล็บ"
CATALOG = re.compile(
    r"(?m)^(\| \[([a-z0-9-]+)\]\(\./skills/\2\.md\) \| [^\n|]+\|)(?: [^|\n]*\|)?$"
)


def lab_cards(text: str, pattern: re.Pattern, group: int, slugs: set[str]) -> set[str]:
    if text.count(LAB) != 1:
        raise ValueError("expected one lab-bench section in each catalog")
    names = [m[group] for m in pattern.finditer(text)]
    if len(names) != len(slugs) or set(names) != slugs:
        missing = sorted(slugs - set(names))
        extra = sorted(set(names) - slugs)
        dupes = sorted(s for s, n in Counter(names).items() if n > 1)
        raise ValueError(
            f"check catalog entries: missing={missing}, extra={extra}, duplicates={dupes}"
        )
    section = text.split(LAB)[1].split("\n##", 1)[0]
    lab = {m[group] for m in pattern.finditer(section)}
    if not lab:
        raise ValueError("empty lab-bench catalog")
    return lab


def method_group(row: dict) -> str:
    if row["tier"] != "full":
        return row["tier"]
    return row.get("method", "legacy")


def catalog_info(text: str) -> dict[str, tuple[str, str]]:
    """Use the actual category tables and the author's one-line use cases."""
    out = {}
    category = None
    for line in text.splitlines():
        if line.startswith("## "):
            category = None
        if line.startswith("### "):
            category = next(
                (code for heading, code in HEADINGS.items() if heading in line), None
            )
        match = CATALOG.fullmatch(line)
        if match:
            slug = match[2]
            if category is None or slug in out:
                raise ValueError(f"Cannot identify a unique catalog section for {slug}")
            out[slug] = (category, line.split("|")[2].strip())
    return out


def score_tier(delta: float) -> str:
    return (
        "gap"
        if delta >= 1.5
        else "lift"
        if delta >= 0.5
        else "tie"
        if delta > -0.5
        else "back"
    )


def _meta(slug: str, skills: Path) -> tuple[str, str, str, str]:
    path = skills / f"{slug}.md"
    if not path.exists():
        raise ValueError(f"scoreboard skill missing from inventory: {slug}")
    text = path.read_text(encoding="utf-8")
    status = frontmatter_value(text, "status")
    if status not in VALID:
        raise ValueError(f"skill has no frontmatter status: {slug}")
    return (
        status,
        frontmatter_value(text, "title") or slug,
        use_when(text),
        body_hash(text),
    )


def compute(
    rows: list[dict],
    registry: dict,
    lab: set[str],
    skills: Path = SKILLS,
    *,
    catalog: dict | None = None,
) -> dict:
    selected = index_by_slug(rows)
    extra, missing = (
        sorted(set(selected) - set(registry)),
        sorted(set(registry) - set(selected)),
    )
    inventory = {
        path.stem
        for path in skills.glob("*.md")
        if path.name not in {"README.md", "INDEX.md"}
    }
    extra_inventory = sorted(inventory - set(registry))
    missing_inventory = sorted(set(registry) - inventory)
    if not registry or extra or missing or extra_inventory or missing_inventory:
        raise ValueError(
            "inventory/registry mismatch: "
            f"extra={extra}, missing={missing}, extra_inventory={extra_inventory}, "
            f"missing_inventory={missing_inventory}"
        )
    items = []
    for slug, row in selected.items():
        entry = registry[slug]
        effect = row.get("effect")
        if not isinstance(entry, dict) or not isinstance(entry.get("body_hash"), str):
            raise ValueError(f"registry missing body_hash: {slug}")
        if effect not in EFFECTS:
            raise ValueError(f"unsupported effect for {slug}: {effect!r}")
        status, title, when, current = _meta(slug, skills)
        category, brief = (
            catalog[slug]
            if catalog is not None
            else ("clinical" if slug in lab else "other", "")
        )
        if (category == "clinical") != (slug in lab):
            raise ValueError(f"Conflicting lab category for {slug}")
        delta = round(float(row["delta"]), 2)
        items.append(
            {
                "slug": slug,
                "label": LABELS.get(slug, title),
                "delta": delta,
                "with": None if row.get("synthetic") else row.get("withScore"),
                "without": None if row.get("synthetic") else row.get("withoutScore"),
                "synthetic": bool(row.get("synthetic")),
                "cat": category,
                "title": title,
                "tier": score_tier(delta),
                "method": method_group(row),
                "status": status,
                "effect": effect,
                "stale": current != entry["body_hash"],
                "lab": slug in lab,
                "use_when": brief or when,
                "search_terms": f"{when} {ALIASES.get(slug, '')}".strip(),
            }
        )
    items.sort(key=lambda x: (-x["delta"], x["slug"]))
    by_category = {}
    for category in {item["cat"] for item in items}:
        deltas = [item["delta"] for item in items if item["cat"] == category]
        by_category[category] = {
            "n": len(deltas),
            "avg": round(sum(deltas) / len(deltas), 2),
        }
    clinical = [item["delta"] for item in items if item["cat"] == "clinical"]
    grouped = [
        item["delta"]
        for item in items
        if item["cat"] in {"career", "business", "comms", "AImeta"}
    ]
    clinical_avg = round(sum(clinical) / len(clinical), 2) if clinical else None
    grouped_avg = round(sum(grouped) / len(grouped), 2) if grouped else None
    return {
        "n": len(items),
        "record_count": len(rows),
        "categories": CAT_TH,
        "distribution": dict(Counter(x["tier"] for x in items)),
        "effects": dict(Counter(x["effect"] for x in items)),
        "headline": {
            "clinical_avg": clinical_avg,
            "clinical_n": len(clinical),
            "judgment_avg": grouped_avg,
            "judgment_n": len(grouped),
            "ratio": round(grouped_avg / clinical_avg, 1)
            if clinical_avg and clinical_avg > 0 and grouped_avg is not None
            else None,
        },
        "by_category": dict(sorted(by_category.items())),
        "top_gaps": items[:10],
        "backfires": [item for item in items if item["effect"] == "backfire"],
        "items": items,
    }


def write_md(ins: dict, path: Path = MD_OUT) -> None:
    e = ins["effects"]
    m = Counter(x["method"] for x in ins["items"])
    stale = sum(x["stale"] for x in ins["items"])
    lines = [
        "# MT Score UP — Insights",
        "",
        f"> ผลทดสอบเดิมมี {ins['record_count']} รายการจาก **{ins['n']} สกิล** เลือกรายการระดับสูงสุดต่อสกิล ถ้าเท่ากันใช้รายการหลังสุด",
        "> `effect` คือผลที่บันทึกไว้ ส่วน `tier` ในไฟล์สรุปแบ่งช่วงค่า Δ เพื่อดูการกระจาย",
        "",
        "[วิธีทดสอบและข้อจำกัด](./METHOD.md) · [หน้าค้นหาสกิล](https://areliw.github.io/mt-score-up-skill/) · [ไฟล์ออฟไลน์](./leaderboard.html)",
        "",
        "## ภาพรวมหลักฐาน",
        f"- ผลบวก {e.get('lift', 0) + e.get('rescued', 0)} · ไม่ชัด {e.get('neutral', 0)} · ผลลบ {e.get('backfire', 0)}",
        f"- รุ่นเก่า {m['legacy']} · x3 {m['x3']} · x5 {m['x5']} · manual {m['manual']} · screen {m['screen']}",
        f"- เนื้อหาเปลี่ยนจากทะเบียนเดิม {stale} สกิล",
        "",
        "## รายสกิล",
        "",
        "| สกิล | สถานะ | วิธี | effect | Δ | เนื้อหา |",
        "|---|---|---|---|---:|---|",
    ]
    for x in ins["items"]:
        label = x["label"].replace("|", r"\|")
        state = "เปลี่ยนแล้ว" if x["stale"] else "ตรงทะเบียน"
        lines.append(f"| [{label}](../skills/{x['slug']}.md) | `{x['status']}` | "
                     f"{x['method']} | {x['effect']} | {x['delta']:+g} | {state} |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def safe_json_for_script(data: object) -> str:
    return (
        json.dumps(data, ensure_ascii=False, allow_nan=False)
        .replace("&", "\\u0026")
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
    )


def write_html(ins: dict, template: Path = TEMPLATE, path: Path = HTML_OUT) -> None:
    source = template.read_text(encoding="utf-8")
    if source.count("__REPORT_JSON__") != 1:
        raise ValueError(
            "leaderboard template must contain exactly one __REPORT_JSON__ placeholder"
        )
    path.write_text(
        source.replace("__REPORT_JSON__", safe_json_for_script(ins)), encoding="utf-8"
    )


def main() -> int:
    try:
        rows = load_rows(SLIM)
        registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
        if not isinstance(registry, dict):
            raise ValueError("ab-coverage.json is not an object")
        readme = README.read_text(encoding="utf-8")
        lab = lab_cards(readme, CATALOG, 2, set(registry))
        ins = compute(rows, registry, lab, catalog=catalog_info(readme))
        write_html(ins)
        DATA_OUT.write_text(
            json.dumps(ins, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        write_md(ins)
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
        print(f"build_insights: {exc}", file=sys.stderr)
        return 1
    print(f"build_insights: {ins['record_count']} records -> {ins['n']} distinct cards")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
