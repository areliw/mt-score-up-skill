"""Recreate the Thai trial report from blinded scores, separate from the full-card ledger."""
from __future__ import annotations

import hashlib
import json
import math
import re
import statistics
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRIAL = ROOT / "eval" / "quick-checks.json"
REPORT = TRIAL.with_suffix(".md")
NOTES = ROOT / "prompts" / "quick-checks-v1.md"
ARMS = "PCST"
N = 5
LABELS = ("ผ่าน", "ยังไม่ชัด", "ลดลง", "ตรวจไม่ได้")


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def nonblank(value):
    return isinstance(value, str) and bool(value.strip())


def vector(value):
    return isinstance(value, list) and len(value) == N and all(map(nonblank, value))


def fingerprint(value):
    return isinstance(value, str) and re.fullmatch("[0-9a-f]{64}", value)


def grade(bits):
    check(isinstance(bits, str) and re.fullmatch("[01]{5}", bits), "invalid score")
    return bits.count("1")


def controls(scores):
    pos, neg = scores["pos"], scores["neg"]
    high, low = grade(pos), grade(neg)
    return pos[0] == "1" and high >= 4 and neg[0] == "0" and low <= 2


def compare(scores, baseline):
    if not controls(scores):
        return "ตรวจไม่ได้"
    current, base = ([grade(b) for b in scores[k]] for k in ("T", baseline))
    check(len(current) == len(base) == N, "need five answers per arm")
    se = math.sqrt((statistics.variance(current) + statistics.variance(base)) / N)
    bar = max(0.8, 2 * se)
    delta = (sum(current) - sum(base)) / N
    if delta <= -bar:
        return "ลดลง"
    if (delta >= bar and sum(current) >= 3 * N
            and all(bits[0] == "1" for bits in scores["T"])):
        return "ผ่าน"
    return "ยังไม่ชัด"


def combine(results):
    if "ตรวจไม่ได้" in results:
        return "ตรวจไม่ได้"
    if "ลดลง" in results:
        return "ลดลง"
    return "ผ่าน" if results and all(x == "ผ่าน" for x in results) else "ยังไม่ชัด"


def contexts():
    text = NOTES.read_text(encoding="utf-8")
    intro, parts = text.split("## เลือกตามชื่อบท\n")
    header = intro.split("## ใช้กับทุกข้อ\n")[1].strip()
    notes = {}
    for part in parts.strip().split("### ")[1:]:
        slug, note = part.strip().split("\n", 1)
        check(slug not in notes and note.strip(), f"duplicate or empty note {slug}")
        notes[slug] = digest(header + "\n" + note.strip())
    return notes


def load_rows(data):
    notes = contexts()
    check(len(notes) == 43 and set(notes) == set(data["first_draft_sha256"]), "trial roster")
    # Ordered backfire then neutral roster frozen at aa24697. Future catalog changes
    # must not silently substitute different subjects in this historical screen.
    check(digest("\n".join(notes)) ==
          "dccc419553aa1456539b9f7a17b44a669410fa13eb9fd24e2e8d2ec04948bc9f", "roster drift")
    check(all(map(fingerprint, data["first_draft_sha256"].values())), "draft fingerprints")
    check(nonblank(data["plain_prompt"]) and nonblank(data["generic"]), "empty prompt")
    expected = {f"{arm}{batch}{rep}" for arm in ARMS for batch in range(1, 4)
                for rep in range(1, N + 1)}
    judges = {"F10", "F11", "F12", "F20", "F21", "F22", "F30", "F31"}
    check(set(data["runs"]) == expected | judges, "run roster")
    for run, meta in data["runs"].items():
        model = "gpt-6-sol" if run in judges else "gpt-6-luna"
        check(isinstance(meta, dict) and meta.get("model") == model
              and fingerprint(meta.get("prompt_key")), f"run metadata {run}")
    seen = set()
    grouped = defaultdict(list)
    for row in data["cases"]:
        slug, panel = row["slug"], row["panel"]
        check(panel in {"primary", "challenge"}, panel)
        check((slug, panel) not in seen, f"duplicate {slug}")
        seen.add((slug, panel))
        check(notes[slug] == row["context_sha256"], f"changed note {slug}")
        check(vector(row["criteria"]), f"criteria {slug}")
        check(all(nonblank(row[k]) for k in ("task", "positive", "negative")), f"missing case {slug}")
        check(row["positive"] != row["negative"], "identical controls")
        check(row["group"] in judges, "missing judge")
        check(set(row["scores"]) == set(ARMS) | {"pos", "neg"}, "score groups")
        check(set(row["answers"]) == set(ARMS), "answer groups")
        for arm in ARMS:
            values = row["scores"][arm]
            check(vector(values) and vector(row["answers"][arm]), f"missing rep {slug}")
            for bits in values:
                grade(bits)
        grouped[slug].append(row)
    check(Counter(row["group"] for row in data["cases"]) ==
          Counter({group: 4 if group == "F31" else 7 for group in judges}), "judge coverage")
    check({n for n, p in seen if p == "primary"} == set(notes), "missing primary case")
    check({n for n, p in seen if p == "challenge"} == set(list(notes)[:10]), "missing challenge")
    return grouped


def report(data):
    grouped = load_rows(data)
    plain, both, details = Counter(), Counter(), []
    for slug, cases in grouped.items():
        outcomes = {arm: combine([compare(x["scores"], arm) for x in cases]) for arm in "PC"}
        plain[outcomes["P"]] += 1
        both[combine(list(outcomes.values()))] += 1
        for row in cases:
            scores = row["scores"]
            marks = [f"{sum(map(grade, scores[a])) / N:.1f}" for a in ARMS]
            which = "เสริม" if row["panel"] == "challenge" else "หลัก"
            details.append(f"| [{slug}](../prompts/quick-checks-v1.md#{slug}) | {which} | "
                           + " | ".join(marks)
                           + f" | {compare(scores, 'P')} | {compare(scores, 'C')} |")
    n = len(grouped)
    gaps = []
    for slug, cases in grouped.items():
        for row in cases:
            if not controls(row["scores"]):
                continue
            misses = [column.count("0") for column in zip(*row["scores"]["T"])]
            count = max(misses)
            if count:
                idx = misses.index(count)
                text = row["criteria"][idx].replace("|", r"\|").replace("\n", " ")
                which = "เสริม" if row["panel"] == "challenge" else "หลัก"
                gaps.append(f"| {slug} | {which} | {text} | {count}/{N} |")
    lines = [
        "# ผลทดสอบฉบับสั้นของ MT Score UP", "",
        f"**ผ่านเกณฑ์เทียบ AI เปล่า {plain['ผ่าน']}/{n} บท** และผ่านทั้งสองกลุ่มเทียบ "
        f"{both['ผ่าน']}/{n} บทในชุดนี้ บทเต็มและสถานะการทบทวนเดิมยังคงเดิม", "",
        "| กลุ่มที่เทียบ | ผ่านทุกข้อ | ยังไม่ชัด | ลดลงอย่างน้อยหนึ่งข้อ | ตรวจไม่ได้ |",
        "|---|---:|---:|---:|---:|",
    ]
    for title, counts in (("AI เปล่า", plain), ("ทั้งสองกลุ่ม", both)):
        lines.append("| " + title + " | " + " | ".join(str(counts[k]) for k in LABELS) + " |")
    cases = data["cases"]
    for_trial = {arm: [sum(map(grade, row["scores"][arm])) for row in cases] for arm in ARMS}
    changes = [t - p for t, p in zip(for_trial["T"], for_trial["P"])]
    passed = [slug for slug, rows in grouped.items()
              if combine([compare(row["scores"], "P") for row in rows]) == "ผ่าน"]
    passed_both = [slug for slug in passed
                   if combine([compare(row["scores"], "C") for row in grouped[slug]]) == "ผ่าน"]
    old_losses = {r["slug"] for r in cases if r["panel"] == "challenge"}
    lines.extend([
        "", f"กลุ่มที่เคยแพ้ผ่านเมื่อเทียบ AI เปล่า {len(old_losses.intersection(passed))}/{len(old_losses)} บท "
        f"กลุ่มที่เคยไม่ชัดผ่าน {len(set(passed) - old_losses)}/{n - len(old_losses)} บท",
        "", "ผ่านทั้งสองกลุ่มเทียบ ได้แก่ " + (", ".join(passed_both) or "ไม่มี"),
        "", "ผ่านเฉพาะเมื่อเทียบ AI เปล่า ได้แก่ "
        + (", ".join(slug for slug in passed if slug not in passed_both) or "ไม่มี"),
        "", "## วิธีอ่านตาราง", "",
        f"เมื่อดูค่าเฉลี่ยรายโจทย์เทียบกับ AI เปล่า ฉบับแก้ได้สูงกว่า {sum(d > 0 for d in changes)} ข้อ "
        f"เท่ากัน {changes.count(0)} ข้อ และต่ำกว่า {sum(d < 0 for d in changes)} ข้อ "
        "การนับบทที่ผ่านยังต้องตรวจขนาดผลต่าง ความสม่ำเสมอและเงื่อนไขสำคัญ",
        "", f"มี {sum(total > (5 - 0.8) * N for total in for_trial['P'])} โจทย์ที่ AI เปล่าเฉลี่ยเกิน 4.2 "
        "จาก 5 คะแนน ต่อให้ตอบได้เต็มก็เพิ่มไม่ถึงเกณฑ์ 0.8 คะแนน",
        "",
        "คะแนนเต็ม 5 แสดงค่าเฉลี่ยห้ารอบต่อกลุ่ม อ่านผลต่างจากฉบับแก้เทียบกับสองกลุ่มแรก "
        "ผลของร่างแรกแสดงไว้ให้เห็นทั้งจุดที่ดีขึ้นและแย่ลง", "",
        "| บท | โจทย์ | AI เปล่า | สั่งให้รอบคอบ | ร่างแรก | ฉบับแก้ | เทียบ AI เปล่า | เทียบคำสั่งรอบคอบ |",
        "|---|---|---:|---:|---:|---:|---|---|", *details, "",
        "## จุดที่ฉบับแก้ยังพลาด", "",
        "แสดงเกณฑ์ที่ผู้ตรวจให้ศูนย์บ่อยที่สุดของแต่ละโจทย์ที่มีข้อพลาด "
        "ถ้าเท่ากันแสดงเกณฑ์แรกตามลำดับ โจทย์เหล่านี้เป็นสถานการณ์สมมติ", "",
        "| บท | โจทย์ | เกณฑ์ที่ยังทำได้ไม่ครบ | รอบที่พลาด |", "|---|---|---|---:|",
        *gaps, "",
        "## วิธีทดสอบและข้อจำกัด", "",
        f"- ทดสอบ [คำแนะนำฉบับสั้น](../prompts/quick-checks-v1.md) แยกจากบทเต็ม เลือกจากผลเดิม "
        f"10 บทที่คะแนนลดลงและ 33 บทที่ยังไม่ชัด รวม {len(details)} โจทย์สมมติ "
        f"และ {len(details) * N * len(ARMS):,} คำตอบที่นำมาคิดคะแนน",
        "- ผู้ตั้งโจทย์แยกจากผู้เขียนร่าง คัดโจทย์ที่ตีความ CV เป็นประวัติสมัครงานออกก่อนตัดเกรด "
        "ใช้โจทย์วิเคราะห์ภาพแทน เพิ่มโจทย์เสริมให้ทุกบทที่เคยติดลบ",
        "- ขอให้ Codex CLI ใช้ gpt-6-luna ตอบเป็นชุดในบริบทแยกตามกลุ่มและรอบ "
        "คำสั่งพื้นฐานเดียวกัน สุ่มลำดับโจทย์ในแต่ละรอบ ใช้คำตอบกลุ่มเทียบชุดเดิมทั้งสองร่าง ถ้าจำนวนคำตอบไม่ครบให้รันใหม่ทั้งชุด "
        "การให้หลายโจทย์อยู่ด้วยกันอาจส่งผลข้ามข้อ",
        "- ขอให้ gpt-6-sol ตรวจคำตอบทั้งสี่กลุ่มพร้อมกันโดยสลับลำดับและปิดชื่อกลุ่ม "
        "ตรวจห้าเงื่อนไขข้อละหนึ่งคะแนน ตัวอย่างถูกต้องได้อย่างน้อยสี่และผ่านข้อแรก "
        "ตัวอย่างผิดได้ไม่เกินสองและตกข้อแรก หากตัวควบคุมพลาด งดตัดสินทั้งบท",
        "- ในการตรวจเบื้องต้นสามกลุ่ม ผู้ตรวจพลาดตัวควบคุมบวกของ tdd-judgment "
        "ตารางนี้ใช้การตรวจใหม่พร้อมกันทั้งสี่กลุ่มทุกข้อโดยไม่เลือกคะแนนจากรอบเก่า",
        "- ผลต่างต้องถึงค่ามากกว่าระหว่าง 0.8 กับสองเท่าของ SE โดย SE คำนวณจากรากที่สองของผลรวม"
        "ความแปรปรวนตัวอย่างของสองกลุ่มหารห้า ฉบับแก้ต้องเฉลี่ยอย่างน้อยสามและผ่านข้อแรกทุกรอบ "
        "ถ้าคะแนนตกถึงเกณฑ์ให้แสดงว่าลดลง บทที่มีสองโจทย์ต้องผ่านทั้งคู่",
        "- ฉบับแก้ใช้บทเรียนจากการดูข้อผิดพลาดบางข้อแล้วทดสอบซ้ำ จึงเป็นผลระหว่างพัฒนา "
        "ห้ารอบยังเป็นโจทย์เดียวกัน คะแนนอาจชนเพดานและผู้ตรวจ AI อาจพลาด ผลนี้ยังไม่ยืนยันกับโจทย์ใหม่ "
        "ผู้เชี่ยวชาญ หรือ AI ของผู้ใช้ และไม่เปลี่ยนระดับใน [ผลบทเต็ม](./INSIGHTS.md)",
        "- [ข้อมูลทดสอบและคะแนนรายข้อ](./quick-checks.json) ใช้ P สำหรับ AI เปล่า C สำหรับคำสั่งรอบคอบ "
        "S สำหรับร่างแรก และ T สำหรับฉบับแก้ ข้อมูลรวมคำตอบผิดที่ใช้ทดสอบ ห้ามนำไปอ้างเป็นคำแนะนำ",
        "", "คำนวณตารางซ้ำจากไฟล์ข้อมูลด้วย `python scripts/check_quick_checks.py`",
    ])
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    result = report(json.loads(TRIAL.read_text(encoding="utf-8")))
    REPORT.write_text(result, encoding="utf-8")
    print(result.splitlines()[2])
