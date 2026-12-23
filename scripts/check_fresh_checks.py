"""Validate the new cases against the frozen prompts and rebuild the two panel tables."""
from __future__ import annotations

import json
from collections import Counter

import check_quick_checks as old
from check_quick_checks import (
    ARMS, LABELS, N, ROOT, check, combine, compare, digest, fingerprint, grade,
    nonblank, vector,
)

TRIAL = ROOT / "eval" / "fresh-checks.json"
REPORT = TRIAL.with_suffix(".md")
LIVE = ROOT / "prompts" / "quick-checks.md"
# Sealed after replaying the anonymous mappings against the original run output.
EVIDENCE = "61a0bdc5d3d6a1717e89d761ea92245f594d255f7e1c5408681052eb4c023c5e"
BANKS = (
    "6bc57d27a0a5ac3205b1a889a3153b316f021ee90411f6f668a7c9046334caa3",
    "ea8888cbac1597594f01db7403ddee3e81dd54e48374220f7ba00b35aabff6ce",
    "165c030aca5560e49c0d6a92f965eef3e029b362ddf558fdc31af0c977019481",
    "bbcaf69a059a68d89d3e751f7822cc51f7f8ac8464ecc14629345da7ef22801a",
)
PILOT = "704390bd307d6f340d47953a30c9fa1b0c55ced82d947a269bdcc88fb7b83166"
CANDIDATE = "813f9f139242d0ba45449de442bb330a7e17484e9b74cf0ec37cdcc0a52cfb81"


def signature(obj):
    return digest(json.dumps(obj, ensure_ascii=False, sort_keys=True))


def roster():
    previous = json.loads(old.TRIAL.read_text(encoding="utf-8"))
    by_name = old.load_rows(previous)
    return [name for name in old.contexts()
            if combine([compare(row["scores"], "P") for row in by_name[name]]) == "ยังไม่ชัด"]


def prompts():
    text = LIVE.read_text(encoding="utf-8")
    sections = text.split("\n## ")[1:]
    check(len(sections) == 2, "wrong section count")
    active, carried = [], {}
    for index, section in enumerate(sections):
        _, intro, *items = section.split("\n### ")
        header = intro.split("\n", 1)[1].strip()
        notes = {}
        for item in items:
            name, note = item.split("\n", 1)
            check(nonblank(name) and name not in notes and nonblank(note), "bad note")
            notes[name] = note.strip()
        if index == 0:
            check(signature(dict(header=header, notes=notes)) == CANDIDATE, "changed live notes")
            active = {n: digest(header + "\n" + s) for n, s in notes.items()}
        else:
            carried = {n: digest(header + "\n" + s) for n, s in notes.items()}
    previous = old.contexts()
    check(list(active) == roster() and len(active) == 39, "wrong subjects")
    check(carried == {n: v for n, v in previous.items() if n not in active}, "retained cards")
    return active


def validate(data):
    previous = json.loads(old.TRIAL.read_text(encoding="utf-8"))
    check(data["schema"] == 1 and data["generic"] == previous["generic"], "controls")
    check(data["answer_prompt"] == previous["plain_prompt"].replace("45 Thai words", "60 Thai words"),
          "different task")
    check(signature(data["pilot"]) == PILOT, "changed pilot")
    cases = data["cases"]
    check(isinstance(cases, list) and len(cases) == 78, "incomplete panel")
    active = prompts()
    before = old.contexts()
    runs = data["runs"]
    generators = {f"{a}{b}{r}" for b in range(1, 5) for a in ARMS for r in range(1, N + 1)}
    judges = {f"G{b}{k}" for b in range(1, 5) for k in range(3)}
    check(set(runs) == generators | judges, "run inventory")
    for code, row in runs.items():
        expected = "gpt-6-sol" if code in judges else "gpt-6-luna"
        check(row.get("model") == expected and fingerprint(row.get("prompt_key")), code)
    check(len({meta["prompt_key"] for meta in runs.values()}) == len(runs), "repeated run")
    tasks = {row["task"].strip() for row in previous["cases"]}
    banks = [[], [], [], []]
    for pos, row in enumerate(cases):
        panel, idx = divmod(pos, len(active))
        slug = list(active)[idx]
        bank = 2 * panel + int(idx >= 20)
        check(row["slug"] == slug and row["panel"] == "AB"[panel], "panel mismatch")
        check(row["group"] == f"G{bank + 1}{len(banks[bank]) // 7}", "wrong judge")
        check(row["task"].strip() not in tasks, "repeated case")
        tasks.add(row["task"].strip())
        banks[bank].append(dict(i=idx + 1, q=row["task"], r=row["criteria"],
                                good=row["positive"], bad=row["negative"]))
        pilot = data["pilot"]
        trial_hash = active[slug] if panel else digest(pilot["header"] + "\n" + pilot["notes"][slug])
        check(row["context_sha256"] == trial_hash and row["previous_sha256"] == before[slug],
              "wrong context")
        scores, answers = row["scores"], row["answers"]
        check(set(scores) == set(ARMS) | {"neg", "pos"} and set(answers) == set(ARMS), "arms")
        grade(scores["pos"])
        grade(scores["neg"])
        for a in ARMS:
            check(vector(answers[a]) and vector(scores[a]), "missing answers or scores")
            for value in scores[a]:
                grade(value)
    check(tuple(map(signature, banks)) == BANKS, "different questions or scoring criteria")
    check(signature(data) == EVIDENCE, "frozen run evidence changed")
    return cases[:39], cases[39:]


def mean(row, key):
    return sum(map(grade, row["scores"][key])) / N


def outcomes(rows, order):
    return [combine([compare(r["scores"], a) for a in order]) for r in rows]


def table(rows):
    lines = ["| บท | AI เปล่า | รอบคอบ | รุ่นเดิม | รุ่นทดสอบ | เทียบ AI เปล่า | เทียบรอบคอบ | เทียบรุ่นเดิม |",
             "|---|---:|---:|---:|---:|---|---|---|"]
    for row in rows:
        name = row["slug"]
        label = f"[{name}](../prompts/quick-checks.md#{name})" if row["panel"] == "B" else name
        values = [f"{mean(row, a):.1f}" for a in ARMS]
        calls = [compare(row["scores"], a) for a in "PCS"]
        lines.append("| " + " | ".join([label, *values, *calls]) + " |")
    return lines


def held_back(rows):
    return [row["slug"] for row in rows
            if any(compare(row["scores"], arm) in {"ลดลง", "ตรวจไม่ได้"} for arm in "PS")]


def report(data):
    pilot, latest = validate(data)
    text = LIVE.read_text(encoding="utf-8")
    check(routing_note(latest) in text, "release guidance differs from results")
    return render(pilot, latest)


def routing_note(rows):
    names = " ".join(f"`{s}`" for s in held_back(rows))
    return (f"**ใช้ฉบับก่อนสำหรับ {names}** เปิด [ฉบับก่อน](./quick-checks-v1.md) "
            "แล้วใช้คำสั่งร่วมและย่อหน้าของบทนั้นจากไฟล์เดียวกัน เก็บข้อความของบทเหล่านี้ด้านล่างไว้ตรวจผลการทดลองเท่านั้น")


def render(pilot, latest):
    calls = outcomes(latest, "P")
    wins = [r["slug"] for r, verdict in zip(latest, calls) if verdict == "ผ่าน"]
    prior_pass = {r["slug"] for r in latest
                  if compare(dict(r["scores"], T=r["scores"]["S"]), "P") == "ผ่าน"}
    strict = outcomes(latest, "PCS").count("ผ่าน")
    lower = held_back(latest)
    control = outcomes(latest, "PC").count("ผ่าน")
    means = [sum(mean(r, a) for r in latest) / len(latest) for a in ARMS]
    ceiling = sum(mean(r, "P") > 4.2 for r in latest)
    lines = [
        "# MT Score UP · ผลทดสอบฉบับสั้นด้วยโจทย์ใหม่", "",
        f"**ฉบับทดลองผ่านเกณฑ์เทียบ AI เปล่า {len(wins)}/39 บท** บนโจทย์ชุด B "
        f"ในนี้ผ่านเมื่อเทียบกับคำสั่งให้รอบคอบด้วย {control} บท และผ่านทั้งสามกลุ่มเทียบ {strict} บท", "",
        "บทที่ผ่านเมื่อเทียบ AI เปล่า" + (" ได้แก่ " + ", ".join(wins) if wins else "ยังไม่มี"), "",
        f"บนโจทย์ B เดียวกัน ฉบับก่อนผ่านเกณฑ์เทียบ AI เปล่า {len(prior_pass)} บท "
        f"ฉบับทดลองผ่านเพิ่ม {len(set(wins) - prior_pass)} บท และมี {len(prior_pass - set(wins))} บทที่เคยผ่านแต่รอบนี้ไม่ผ่าน "
        "ผลนี้ยังไม่ยืนยันว่าฉบับทดลองดีกว่าฉบับก่อน", "",
        "คำสั่ง “ฉบับสั้น” ยังใช้ฉบับก่อน หากขอ “ลองฉบับปรับปรุง” จะใช้ฉบับทดลอง "
        "ยกเว้น " + ", ".join(lower)
        + " ซึ่งยังใช้ฉบับก่อนเพราะคะแนนลดลงถึงเกณฑ์หรือหลักฐานไม่ครบ "
        "ตารางแสดงตัวที่ทดสอบทุกบท แม้จะยังไม่เลือกใช้", "",
        f"ค่าเฉลี่ยชุด B จาก 5 คะแนนต่อข้อ · AI เปล่า {means[0]:.2f} · สั่งให้รอบคอบ {means[1]:.2f} "
        f"· ฉบับก่อน {means[2]:.2f} · ฉบับทดลอง {means[3]:.2f}", "",
        "[เปิดฉบับสั้น](../prompts/quick-checks.md) · [เปิดฉบับก่อน](../prompts/quick-checks-v1.md) "
        "· [ผลรอบก่อน](./quick-checks.md)", "",
        "## ชุด B · ผลยืนยันบนโจทย์ที่กันไว้", "",
        "ผู้เขียนปรับเนื้อหาหลังดูตัวอย่างข้อผิดพลาดจากชุด A และล็อกฉบับนี้ก่อนอ่านชุด B "
        "ผู้แต่งโจทย์สลับกลุ่มบทกันเพื่อสร้างสถานการณ์ใหม่ ผู้ให้คะแนนเห็นคำตอบที่สุ่มลำดับและปิดชื่อกลุ่ม", "",
        "| เทียบกับ | ผ่านเกณฑ์ | ยังไม่ชัด | ลดลง | ตรวจไม่ได้ |",
        "|---|---:|---:|---:|---:|",
    ]
    for a, title in zip("PCS", ["AI เปล่า", "คำสั่งให้รอบคอบ", "ฉบับก่อนหน้า"]):
        tally = Counter(outcomes(latest, a))
        lines.append("| " + title + " | " + " | ".join(str(tally[k]) for k in LABELS) + " |")
    lines.extend([
        "", f"มี {ceiling} ข้อที่ AI เปล่าได้เกิน 4.2 จาก 5 คะแนน จึงเพิ่มได้ไม่ถึงเกณฑ์ขั้นต่ำ "
        "ตารางยังรวมข้อเหล่านี้ทั้งหมด", "",
        "คะแนนเป็นค่าเฉลี่ยห้ารอบต่อข้อ คำว่า “ผ่าน” ใช้กับข้อที่ทดสอบเท่านั้น "
        "หากคะแนนลดลงให้ดูคำตอบฉบับก่อนประกอบ ห้ามใช้ผลนี้รับรองงานจริง", "",
        *table(latest), "", "### จุดที่ยังพลาดบนชุด B", "",
        "แสดงเกณฑ์ที่พลาดบ่อยที่สุดของแต่ละบทที่ตรวจได้และมีข้อผิดพลาด ถ้าเสมอใช้เกณฑ์แรก", "",
        "| บท | เกณฑ์ในโจทย์สมมติ | รอบที่พลาด |", "|---|---|---:|",
    ])
    for row, call in zip(latest, calls):
        misses = [v.count("0") for v in zip(*row["scores"]["T"])]
        if call != "ตรวจไม่ได้" and max(misses):
            issue = row["criteria"][misses.index(max(misses))].replace("|", r"\|")
            lines.append(f"| {row['slug']} | {issue} | {max(misses)}/{N} |")
    lines.extend([
        "", "## ชุด A · ฉบับระหว่างพัฒนา", "",
        "ชุดนี้ใช้ร่างก่อนแก้ถ้อยคำและขอบเขตการทวนเอกสาร ทั้งโจทย์และรุ่นทดสอบต่างจากชุด B "
        "จึงห้ามหักลบคะแนนข้ามชุดเพื่ออ้างผลการปรับปรุง หรือเลือกเฉพาะรอบที่ได้คะแนนสูงกว่า", "",
        "ข้อ db-judgment ในชุด A ตรวจไม่ได้ เพราะตัวอย่างที่ตั้งใจให้ผิดยังตอบถูกในเงื่อนไขแรก "
        "จึงไม่นำผลข้อนี้มาตัดสิน", "",
        *table(pilot), "", "## วิธีอ่านหลักฐาน", "",
        "- เลือก 39 บทจากผลที่ยังไม่ชัดเมื่อเทียบกับ AI เปล่าในชุดเดิม "
        "แต่ละชุดใช้โจทย์ใหม่บทละหนึ่งข้อ สี่กลุ่ม กลุ่มละห้ารอบ "
        f"รวม {(len(pilot) + len(latest)) * N * len(ARMS):,} คำตอบ ไม่รวมตัวควบคุม",
        "- ใช้ Codex CLI ขอให้ gpt-6-luna ตอบแบบแยกบริบทตามกลุ่มและรอบ "
        "จำกัดความยาวด้วยคำสั่งเดียวกัน ตอบเป็นชุดละ 19 หรือ 20 ข้อ สุ่มลำดับ "
        "ถ้าข้อมูลไม่ครบให้ทำใหม่ทั้งชุด คำถามในชุดเดียวกันอาจมีอิทธิพลข้ามข้อ",
        "- P ได้โจทย์และคำสั่งพื้นฐาน C เพิ่มคำสั่งให้รอบคอบ S ใช้ฉบับก่อนหน้า "
        "T ใช้คำสั่งร่วมกับบทที่กำลังทดสอบ เลือกบทให้เรียบร้อยก่อนวัด จึงไม่ได้วัดความแม่นในการเลือกบทจาก GitHub",
        "- ขอให้ gpt-6-sol ให้คะแนนตามห้าเงื่อนไขแบบผ่านหรือไม่ผ่าน "
        "ตัวควบคุมถูกต้องต้องผ่านข้อแรกและได้อย่างน้อยสี่ ตัวควบคุมผิดต้องตกข้อแรกและได้ไม่เกินสอง "
        "ถ้าตัวควบคุมพลาดจะงดตัดสินโจทย์นั้น",
        "- ใช้สูตรเดิม ผลต่างเฉลี่ยต้องถึงค่าที่มากกว่าระหว่าง 0.8 กับสองเท่าของ SE "
        "โดย SE เท่ากับรากที่สองของผลรวมความแปรปรวนตัวอย่างของทั้งสองกลุ่มหารห้า "
        "ฉบับที่ทดสอบต้องเฉลี่ยอย่างน้อยสามและผ่านเงื่อนไขแรกทั้งห้ารอบ คะแนนต่ำกว่าถึงเกณฑ์นับว่าลดลง",
        "- เป็นการทดสอบเพื่อพัฒนากับโจทย์สมมติ ผู้ตรวจ AI อาจผิดได้ ห้ารอบยังเป็นโจทย์เดียว "
        "ผลไม่ยืนยันกับ AI ทุกตัว บทเต็ม หรือการใช้งานทางคลินิก ไม่เปลี่ยนสถานะหลักฐานของบทเต็ม",
        "", "[ตรวจคำตอบและคะแนนรายข้อ](https://raw.githubusercontent.com/areliw/mt-score-up-skill/main/eval/fresh-checks.json) "
        "ไฟล์นี้รวมคำตอบผิดและร่างทดลอง ห้ามใช้เป็นคู่มือ "
        "คำนวณตารางซ้ำด้วย `python scripts/check_fresh_checks.py`",
    ])
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    result = report(json.loads(TRIAL.read_text(encoding="utf-8")))
    REPORT.write_text(result, encoding="utf-8")
    print(result.splitlines()[2])
