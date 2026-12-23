"""Replay the five matched transfer rounds against both frozen short versions."""
from __future__ import annotations

import json
import random
from collections import Counter

import check_hard_checks as hard
from check_fresh_checks import mean, outcomes, signature
from check_hard_checks import read
from check_quick_checks import LABELS, N, ROOT, check, compare, digest, grade, vector

ARMS = "PCSHT"
TRIAL = ROOT / "eval" / "transfer-checks.json"
REPORT = TRIAL.with_suffix(".md")
LIVE = ROOT / "prompts" / "transfer-checks.md"
PLAN = "a57ca16bfcef8a7afbf25623e2e92485be99612e3ff83b3152b44f59d045894c"
EVIDENCE = "fe8118eda5abb9f98c96ecc50415fc9d0657049d0e68b59818380325b22f4f03"


def previous():
    _, items = hard.validate(read(hard.TRIAL))
    return [item for item in items if outcomes([item], "PS")[0] != "ผ่าน"]


def prompts(plan):
    historical = hard.prompt_texts()
    note, cards = LIVE.read_text(encoding="utf-8").split("## เลือกบท\n")
    header = note.split("## คำสั่งร่วม\n")[1].strip()
    notes = {}
    for section in cards.strip().split("### ")[1:]:
        slug, body = section.split("\n", 1)
        check(slug not in notes and body.strip(), "empty or repeated note")
        notes[slug] = body.strip()
    check(signature(dict(header=header, notes=notes)) == plan["variant"], "changed variant")
    return {"S": historical["S"], "H": historical["T"],
            "T": {n: header + "\n" + v for n, v in notes.items()}}


def check_schedule(rounds, inventory):
    check(all(type(r) is int and r > 0 for r in rounds), "invalid round ID")
    check(all(isinstance(v, str) and v == "".join(a for a in ARMS if a in v)
              for v in inventory), "bad inventory")
    matched = [r for r, v in enumerate(inventory, start=1) if v == ARMS]
    check(len(rounds) == N and rounds == matched[:N], "expected earliest complete rounds")
    check(rounds[-1] == len(inventory), "inventory must end at the fifth complete round")


def encode(obj):
    return json.dumps(obj, ensure_ascii=False)


def manifest(model, prompt, keys, response):
    check(set(keys) == set(response), "missing response key")
    return dict(model=model, mode="file-io", prompt_key=digest(prompt),
                reply_key=signature(response))


def replay(data, texts):
    """Reconstruct the inputs, JSON response shape and per-ID grade assignment."""
    plan, rows = data["plan"], data["cases"]
    runs = {}
    for j, r in enumerate(data["rounds"]):
        rng = random.Random(928671 + r)
        order = list(range(len(rows)))
        rng.shuffle(order)
        ids = ["Q" + str(v) for v in rng.sample(range(100, 999), len(order))]
        for arm in ARMS:
            inputs, responses = [], {}
            for k, i in zip(ids, order):
                case = rows[i]
                item = dict(id=k, q=case["task"])
                if arm == "C":
                    item["context"] = data["generic"]
                elif arm != "P":
                    item["context"] = texts[arm][case["slug"]]
                inputs.append(encode(item))
                responses[k] = case["answers"][arm][j]
            question = plan["answer_prompt"] + "\n".join(inputs)
            runs[arm + str(r)] = manifest("gpt-6-luna", question, ids, responses)

    for group, offset in enumerate(range(0, len(rows), 5)):
        rng = random.Random(847311 + group)
        tag = f"J{group}"
        inputs, expected = [], {}
        for case in rows[offset:offset + 5]:
            scores = case["scores"]
            pairs = [(case["positive"], scores["pos"]), (case["negative"], scores["neg"])]
            for arm in ARMS:
                pairs.extend(zip(case["answers"][arm], scores[arm]))
            rng.shuffle(pairs)
            code = "B" + str(rng.randrange(1000, 9999))
            check(code not in expected, "anonymous ID collision")
            ids = list(map(str, rng.sample(range(10, 99), len(pairs))))
            expected[code] = {k: v[1] for k, v in zip(ids, pairs)}
            inputs.append(dict(id=code, q=case["task"], r=case["criteria"],
                               a={k: v[0] for k, v in zip(ids, pairs)}))
        rng.shuffle(inputs)
        prompt = data["grader_prompt"] + "\n".join(map(encode, inputs))
        result = data["blind_grades"][tag]
        decoded = hard.decoded_grades("\n".join(f"{k}|{v}" for k, v in result.items()))
        check(decoded == expected, "blind grade differs from original")
        runs[tag] = manifest("gpt-6-sol", prompt, [v["id"] for v in inputs], result)
    check(len(runs) == 32 and len({r["prompt_key"] for r in runs.values()}) == 32, "run count")
    check(runs == data["runs"], "run model, input, delivery mode or answer mismatch")


def validate(data):
    plan = data["plan"]
    check(data["schema"] == 1 and signature(plan) == PLAN, "unknown design")
    check_schedule(data["rounds"], data["inventory"])
    old, rows = previous(), data["cases"]
    texts = prompts(plan)
    check(len(old) == len(rows) == 33 and list(texts["T"]) == [x["slug"] for x in old], "roster")
    check(data["generic"] == read(hard.TRIAL)["generic"], "generic control")
    seen = {x["task"].strip() for p in (hard.TRIAL, hard.fresh.TRIAL, hard.fresh.old.TRIAL)
            for x in read(p)["cases"]}
    bank = []
    for i, (before, row) in enumerate(zip(old, rows), 1):
        name = row["slug"]
        check(name == before["slug"] and row["task"].strip() not in seen, "old or mispaired task")
        seen.add(row["task"].strip())
        check(row["contexts"] == {a: digest(texts[a][name]) for a in "SHT"}, "changed context")
        bank.append(dict(i=i, q=row["task"], r=row["criteria"],
                         good=row["positive"], bad=row["negative"]))
        answers, scores = row["answers"], row["scores"]
        check(set(answers) == set(ARMS) and set(scores) == set(ARMS) | {"pos", "neg"}, "arms")
        for flag in ["pos", "neg"]:
            grade(scores[flag])
        for a in ARMS:
            check(vector(answers[a]) and vector(scores[a]), "incomplete round")
            for bit in scores[a]:
                grade(bit)
    check(signature(bank) == plan["bank"], "altered test or reference")
    replay(data, texts)
    check(signature(data) == EVIDENCE, "frozen records changed")
    return old, rows


def reason(row):
    """Partition by the first obstacle. Keep all five raw criterion counts visible."""
    if outcomes([row], "PS")[0] == "ลดลง":
        return "ถอยหลัง"
    if max(mean(row, "P"), mean(row, "S")) > 4.2:
        return "ติดเพดาน"
    if mean(row, "T") < 3:
        return "ต่ำกว่า 3"
    if not all(v[0] == "1" for v in row["scores"]["T"]):
        return "พลาดข้อหลัก"
    if mean(row, "T") - max(mean(row, "P"), mean(row, "S")) < 0.8 - 1e-9:
        return "ห่างไม่ถึง 0.8"
    return "ผันผวน"


def hold(rows):
    return [r["slug"] for r in rows if outcomes([r], "PCSH")[0] in {"ลดลง", "ตรวจไม่ได้"}]


def route(rows):
    held = hold(rows)
    if not held:
        return "ใช้ข้อความทดลองในไฟล์นี้ได้เมื่อผู้ใช้ขอลองฉบับตรวจซ้ำ"
    return ("**ให้กลับไปใช้รุ่นโจทย์ยากก่อนหน้าสำหรับ " + " ".join(f"`{n}`" for n in held) +
            "** เพราะคะแนนลดลงอย่างน้อยหนึ่งคู่หรือผู้ตรวจไม่ผ่านตัวควบคุม "
            "เปิด [รุ่นโจทย์ยากก่อนหน้า](./hard-checks.md) ทำตามข้อจำกัดต้นไฟล์ อ่านวิธีตอบร่วมและบทนั้นจากไฟล์เดียวกัน "
            "เก็บข้อความของบทเหล่านี้ด้านล่างไว้สำหรับตรวจสอบการทดลองเท่านั้น")


def lesson_table(old, explanations):
    counts = Counter(map(reason, old))
    overview = " · ".join(f"{label} {n} บท" for label, n in counts.most_common())
    lines = [
        "## ทำไม 33 บทเดิมยังไม่ชนะ",
        "",
        overview,
        "",
        "คัดจากผลเสริมของ [โจทย์ยากชุดก่อน](./hard-checks.md) ซึ่งมีห้าคำตอบต่อแบบและจับคู่ P S H ได้ครบห้ารอบ "
        "รอบเดิมมีเพียงสี่รอบต่อชุดที่ครบทั้งห้ากลุ่ม จึงใช้ผลเสริมวิเคราะห์จุดอ่อนเท่านั้น ตัดเฉพาะ python-coach ที่ผ่านทั้ง P และ S ในผลเสริมออก จัดแต่ละบทตามอุปสรรคแรกตามลำดับนี้ "
        "คะแนนถอยหลัง → คู่เทียบเกิน 4.2 จนไม่มีช่องให้ชนะ → คะแนนต่ำกว่า 3 → "
        "พลาดคำตัดสินหลักอย่างน้อยหนึ่งครั้ง → ผลต่างต่ำกว่า 0.8 → ผลต่างไม่พ้นความผันผวน",
        "",
        "ตัวเลขห้าช่องแสดงจำนวนครั้งที่ H ผ่านแต่ละเกณฑ์จากห้าครั้งในข้อเก่า "
        "ข้อสังเกตอิงสิ่งที่ปรากฏในคำตอบ สาเหตุภายในโมเดลยังระบุไม่ได้ "
        "กดชื่อบทเพื่ออ่านวิธีตรวจใหม่ที่นำไปทดสอบ",
        "",
        "| บท | P / S / H ผลเสริมชุดก่อน | ผ่านเกณฑ์ 1–5 กี่ครั้ง | อุปสรรคแรก | จุดที่ใช้ปรับโจทย์หรือวิธีตอบ |",
        "|---|---|---|---|---|",
    ]
    for row in old:
        name = row["slug"]
        marks = " / ".join(f"{mean(row, a):.1f}" for a in "PST")
        counts = [sum(int(s[i]) for s in row["scores"]["T"]) for i in range(5)]
        values = " · ".join(map(str, counts))
        lines.append(f"| [{name}](../prompts/transfer-checks.md#{name}) | {marks} | {values} | "
                     f"{reason(row)} | {explanations[name]} |")
    return lines


def summary(rows, arms):
    tally = Counter(outcomes(rows, arms))
    return " | ".join(str(tally[k]) for k in LABELS)


def transfer_findings(rows):
    """Describe the matched outcomes without changing which attempts count."""
    gaps = [mean(r, "T") - max(mean(r, a) for a in "PSH") for r in rows]
    room = [r for r in rows if max(mean(r, a) for a in "PSH") <= 4.2]
    grouped = {r["slug"]: r for r in rows}
    above = sum(v > 0 for v in gaps)
    tied = gaps.count(0)
    lines = [
        "## สิ่งที่เห็นจากคำตอบชุดใหม่",
        "",
        f"คะแนนดิบของ T เทียบกับคะแนนสูงสุดใน P S H รายบท สูงกว่า {above} บท "
        f"เท่ากัน {tied} บท ต่ำกว่า {len(rows) - above - tied} บท "
        f"ในจำนวนนี้ T ได้เต็มทุกครั้ง {sum(mean(r, 'T') == 5 for r in rows)} บท "
        "คะแนนดิบเท่ากันไม่ได้ยืนยันว่าคุณภาพเท่ากันในงานอื่น",
        "",
        "บท lab-clinic-business-judgment ผ่านเมื่อเทียบกับ AI เปล่า แต่ S และ H ก็ได้เต็มทุกครั้ง "
        "จึงยังแยกประโยชน์ของคำสั่งใหม่ออกจากคำสั่งเดิมไม่ได้",
        "",
        f"มีเพียง {len(room)} บทที่คะแนนคู่เทียบเปิดช่องให้ชนะพร้อมกันด้วยผลต่างขั้นต่ำ "
        "เกณฑ์ที่ T ตกบ่อยที่สุดในบทเหล่านั้นมีดังนี้ ถ้าเสมอกันแสดงทุกเกณฑ์",
        "",
    ]
    for row in room:
        misses = [sum(bits[i] == "0" for bits in row["scores"]["T"]) for i in range(5)]
        criteria = " · ".join(c for c, count in zip(row["criteria"], misses) if count == max(misses))
        lines.append(f"- **{row['slug']}** พลาด {max(misses)}/{N} ครั้งในแต่ละเกณฑ์ที่ระบุ · {criteria}")
    lines.extend([
        "",
        "### บทที่ให้กลับไปใช้รุ่นโจทย์ยากก่อนหน้า",
        "",
        "คะแนนในตารางวัด T ก่อนสลับกลับทุกบท การเลือกฉบับสำหรับฝึกหลังเห็นผลเป็นการตัดสินใจแยกต่างหาก "
        "ยังไม่ได้ทดสอบเส้นทางแบบผสมเป็นกลุ่มใหม่",
        "",
    ])
    reasons = {
        "explain-simply": "มักบอกเลขหน้าถูก แต่ข้ามเหตุผลว่าด้านหน้าและด้านหลังของใบเดียวกันไม่หันเข้าหากัน หรือให้วิธีลองพับตรวจไม่ครบ",
        "market-research-judgment": "ตัดสินใจถูก แต่ไม่แสดงการเปลี่ยนต่อร้านครบทั้งสองกรณี เกณฑ์ให้คะแนนหลักฐานขั้นกลางด้วย",
        "poct-judgment": "บางรอบจัดเครดิตอบรมให้ใบต่างสาขาในหมวดที่กติกาห้าม จึงสรุปว่าได้สิทธิ์เร็วเกินไป",
    }
    check(set(hold(rows)) == set(reasons), "routing and explanations disagree")
    for slug, note in reasons.items():
        row = grouped[slug]
        lines.append(f"- **{slug}** T {mean(row, 'T'):.1f} เทียบกับ H {mean(row, 'H'):.1f} · {note}")
    lines.extend([
        "",
        "ข้อจำกัดของชุดโจทย์ · ใน grill-my-plan คำว่า “ร้านพิมพ์สำรองสองร้าน” "
        "อาจทำให้ตีความว่าให้เลือกแค่สองร้าน ขณะที่เกณฑ์ถามยอดสูงสุดจากทั้งสามร้าน "
        "และใน market-research-judgment ผู้ตอบอาจได้ยอดรวมถูกโดยละขั้นกลาง "
        "จึงไม่ควรตีความทุกคะแนนที่เสียว่าเลือกคำตอบผิด เก็บเกณฑ์และคะแนนเดิมไว้ตรวจสอบ",
        "",
    ])
    return lines


def report(data):
    old, rows = validate(data)
    check(route(rows) in LIVE.read_text(encoding="utf-8"), "stale experiment routing")
    labels = [
        ("AI เปล่า", "P"), ("คำสั่งให้รอบคอบ", "C"),
        ("ฉบับสั้นเดิม", "S"), ("รุ่นโจทย์ยากรอบก่อน", "H"),
        ("AI เปล่าและฉบับสั้นเดิม", "PS"),
        ("AI เปล่าและรุ่นโจทย์ยากรอบก่อน", "PH"),
        ("AI เปล่าและรุ่นเดิมทั้งสอง", "PSH"), ("ทุกกลุ่มเทียบ", "PCSH"),
    ]
    totals = [f"| {label} | {summary(rows, arm)} |" for label, arm in labels]
    joint = outcomes(rows, "PSH")
    wins = [r["slug"] for r, v in zip(rows, joint) if v == "ผ่าน"]
    means = " · ".join(f"{a} **{hard.avg(rows, a):.2f}**" for a in ARMS)
    lower = [r["slug"] for r, v in zip(rows, joint) if v == "ลดลง"]
    detail = []
    for row, result in zip(rows, joint):
        slug = row["slug"]
        points = [f"{mean(row, a):.1f}" for a in ARMS]
        calls = [compare(row["scores"], a) for a in "PCSH"]
        detail.append("| " + " | ".join([slug, *points, *calls, result]) + " |")
    blocked = sum(max(mean(row, a) for a in "PSH") > 4.2 for row in rows)
    partial = len(data["inventory"]) - N
    return "\n".join([
        "# MT Score UP · ผลตรวจซ้ำ 33 บท",
        "",
        f"**ผ่านพร้อมกันเมื่อเทียบ AI เปล่าและรุ่นเดิมทั้งสอง {len(wins)}/33 บท** "
        f"ยังไม่ชัด {joint.count('ยังไม่ชัด')} บท ลดลงอย่างน้อยหนึ่งคู่ {len(lower)} บท "
        f"และตรวจไม่ได้ {joint.count('ตรวจไม่ได้')} บท",
        "",
        f"บทที่ผ่านพร้อมกัน · {', '.join(wins) or 'ไม่มี'}",
        "",
        f"บทที่ลดลงอย่างน้อยหนึ่งคู่ · {', '.join(lower) or 'ไม่มี'}",
        "",
        "## ใครตอบโจทย์เดียวกันบ้าง",
        "",
        "- P คือ AI เปล่า และ C เพิ่มคำสั่งให้ใช้ความรอบคอบทั่วไป",
        "- S ใช้ [ฉบับสั้นเดิม](../prompts/quick-checks-v1.md) และ H ใช้ "
        "[ข้อความรุ่นโจทย์ยากที่ทดสอบรอบก่อน](../prompts/hard-checks.md) "
        "โดยใช้ข้อความเดิมตรงตัวแม้บทที่การใช้งานจริงให้กลับไปใช้ S",
        "- T ใช้ [ฉบับตรวจซ้ำ](../prompts/transfer-checks.md) ที่ล็อกก่อนผู้ร่างเปิดโจทย์ใหม่ "
        "ทั้งห้ากลุ่มตอบโจทย์เดียวกันและเรียงเหมือนกันในทุกรอบที่นำมาวัด",
        "",
        f"เฉลี่ยเต็ม 5 คะแนน · {means}",
        "",
        "| เทียบ T กับ | ผ่าน | ยังไม่ชัด | ลดลง | ตรวจไม่ได้ |",
        "|---|---:|---:|---:|---:|",
        *totals,
        "",
        "การชนะหลายกลุ่มต้องผ่านทุกคู่ในข้อเดียวกัน ตรวจไม่ได้หากตัวควบคุมผิดเกณฑ์ "
        "หากมีคู่ที่ลดลงให้นับเป็นลดลง ที่เหลือเป็นยังไม่ชัด",
        "",
        "## คะแนนรายบทบนโจทย์ใหม่",
        "",
        "| บท | P | C | S | H | T | เทียบ P | เทียบ C | เทียบ S | เทียบ H | เทียบ P S H |",
        "|---|---:|---:|---:|---:|---:|---|---|---|---|---|",
        *detail,
        "",
        *transfer_findings(rows),
        *lesson_table(old, data["diagnoses"]),
        "",
        "## ขอบเขตการวัดและวิธีตรวจ",
        "",
        "- โจทย์ใหม่หนึ่งข้อต่อบท มีหลายเงื่อนไขและกรณีเปลี่ยนข้อเท็จจริง "
        "แยกคนออกโจทย์กับคนร่างคำสั่ง ใช้เฉพาะเอกสารและสิทธิ์สมมติในหัวข้องานแล็บ "
        "เกณฑ์ย่อยกับตัวอย่างคำตอบควบคุมถูกล็อกก่อนเก็บคำตอบ และไม่ส่งให้ผู้ตอบ",
        "- การทดลองผ่าน CLI ครั้งแรกขาดคำตอบหลายกลุ่มเมื่อระบบปฏิเสธคำขอบางชุด จึงหยุดก่อนให้คะแนน "
        "และเริ่มการวัดชุดนี้ใหม่ทั้งห้ากลุ่มด้วยบริบทแยกกัน โดยคงโจทย์ คำสั่ง เกณฑ์ และตัวอย่างควบคุมเดิม",
        "- ในการวัดชุดนี้ T รอบที่ห้าเริ่มใหม่หนึ่งครั้งเพราะงานค้างโดยไม่มีไฟล์คำตอบ ส่งไฟล์เดิมทั้งชุดด้วยการตั้งค่าเดิม เก็บเฉพาะผลที่ส่งสำเร็จครั้งแรกของทุกชุด ไม่รับคำแก้ภายหลัง",
        f"- ใช้รอบที่ครบทั้งห้ากลุ่มห้ารอบแรกตามลำดับ {data['rounds']} รวม 825 คำตอบ "
        f"ตัดรอบที่ไม่ครบทั้งรอบ {partial} รอบก่อนให้คะแนน ไม่มีการเติมคำตอบจากคนละรอบ "
        "ใน inventory ตัวอักษรแต่ละตำแหน่งบอกกลุ่มที่ส่งคำตอบครบในรอบนั้น แฮชตรวจเนื้อหาแฟ้มโจทย์และคำตอบที่แปลงเป็น JSON เท่านั้น",
        "- แต่ละกลุ่มมี 33 ข้อในหนึ่งเซสชันต่อรอบ ขอคำตอบภาษาไทยไม่เกิน 90 คำ "
        "ไม่มีการตัดคำอัตโนมัติ คำตอบในเซสชันเดียวกันอาจมีอิทธิพลต่อกัน "
        "กำหนดโมเดลผู้ตอบ gpt-6-luna และผู้ให้คะแนน gpt-6-sol ตามคำสั่งเรียก "
        "กำหนดให้ใช้เครื่องมือเฉพาะอ่านแฟ้มโจทย์และเขียนคำตอบ ไม่มีหลักฐานยืนยันรุ่นย่อยหรือบันทึกการเรียกเครื่องมือครบทุกครั้ง",
        "- ผู้ตรวจชุดแรกส่งผลขาดหนึ่งบท จึงส่งเฉพาะบทที่ตกหล่นให้ผู้ตรวจเดิมตรวจจนครบ คะแนนทั้งหมดมาจากการตรวจครั้งแรกของแต่ละคำตอบ",
        "- สุ่มรหัสคำตอบก่อนตรวจ ผู้ตรวจประเมินเกณฑ์ย่อยห้าข้อแยกกัน "
        "ใส่ตัวอย่างดีและผิดรวม 66 ตัว ตัวอย่างดีต้องผ่านข้อแรกและได้อย่างน้อย 4 "
        "ตัวอย่างผิดต้องตกข้อแรกและได้ไม่เกิน 2 ถ้าไม่ครบให้ระงับคำตัดสินของข้อนั้น",
        "- ใช้ [เกณฑ์เดิม](../scripts/check_quick_checks.py) ผลต่างเฉลี่ยต้องถึงค่าที่สูงกว่า"
        "ระหว่าง 0.8 และสองเท่าของรากที่สองของผลรวมความแปรปรวนตัวอย่างสองกลุ่มหารด้วย 5 "
        "รุ่นใหม่ต้องเฉลี่ยอย่างน้อย 3 และผ่านเกณฑ์ข้อแรกทั้งห้ารอบ ผลต่างติดลบถึงเกณฑ์นับเป็นลดลง",
        f"- มี {blocked} บทที่อย่างน้อยหนึ่งกลุ่มใน P S H ได้เกิน 4.2 "
        "จนแม้ T ได้เต็มก็ผ่านพร้อมกันไม่ได้ ไม่มีการลดเกณฑ์เพื่อชดเชยเพดานคะแนน",
        "- การวัดซ้ำประเมินความสม่ำเสมอบนโจทย์เดิม ไม่ได้ทดสอบทุกกรณีหรือปรับสำหรับการเปรียบเทียบหลายบท "
        "ใช้คัดกรองรุ่นทดลองเท่านั้น บทเต็มและระดับการรับรองคงเดิม",
        "",
        "[คำตอบและคะแนนดิบ](./transfer-checks.json) · "
        "[สคริปต์คำนวณซ้ำและตรวจการจับคู่](../scripts/check_transfer_checks.py)",
        "",
    ])


if __name__ == "__main__":
    REPORT.write_text(report(read(TRIAL)), encoding="utf-8")
