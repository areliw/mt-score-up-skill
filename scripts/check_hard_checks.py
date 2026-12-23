"""Verify and summarize the synthetic hard panel without changing full-card ratings."""
from __future__ import annotations

import json
import random
import re
from collections import Counter

import check_fresh_checks as fresh
from check_fresh_checks import mean, outcomes, signature
from check_quick_checks import (
    LABELS, N, ROOT, check, compare, digest, grade, nonblank, vector,
)

ARMS = "PCSVT"
TRIAL = ROOT / "eval" / "hard-checks.json"
REPORT = TRIAL.with_suffix(".md")
LIVE = ROOT / "prompts" / "hard-checks.md"
CANDIDATE = "501bd803257cb5c5e3cb38325a6a5579ac9674231ebfa642cb7c1580f4d27b78"
BANKS = (
    "26e5f3528c280c0fbb43aaddd42b033e2eb3ba2456ec4b729a8bbd09619e0d04",
    "4e7a566a35c90ac7dada185ebde280733b9ac0e9c529c29a49691c0a596b9eb9",
)
# Set after replay of the locally archived responses and blind grading permutations.
ROUNDS = [[1, 5, 7, 9], [1, 4, 5, 6]]
EVIDENCE = "58682391ba71804661391e8a66890a8688ea501f2bb04d6400dca9bdee8c92e1"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def previous():
    _, panel = fresh.validate(read(fresh.TRIAL))
    return [row for row in panel if compare(row["scores"], "P") != "ผ่าน"]


def prompt_texts():
    """Recover exactly what the generator saw. Keep the two prior baselines distinct."""
    texts = {}
    for arm, path, split in [
        ("S", fresh.old.NOTES, "## ใช้กับทุกข้อ\n"),
        ("T", LIVE, "## วิธีตอบร่วม\n"),
    ]:
        shared, sections = path.read_text(encoding="utf-8").split(split)[1].split(
            "## เลือกตามชื่อบท\n")
        texts[arm] = unpack(shared, sections, candidate=arm == "T")
    section = fresh.LIVE.read_text(encoding="utf-8").split("\n## ")[1]
    _, intro, *parts = section.split("\n### ")
    texts["V"] = unpack(intro.split("\n", 1)[1], "### " + "\n### ".join(parts))
    check({k: digest(v) for k, v in texts["S"].items()} == fresh.old.contexts(), "short version")
    check({k: digest(v) for k, v in texts["V"].items()} == fresh.prompts(), "last trial")
    return texts


def unpack(header, sections, *, candidate=False):
    notes = {}
    for part in sections.strip().split("### ")[1:]:
        slug, note = part.split("\n", 1)
        check(nonblank(note) and slug not in notes, "empty or duplicate note")
        notes[slug] = note.strip()
    if candidate:
        check(signature(dict(header=header.strip(), notes=notes)) == CANDIDATE, "changed draft")
    return {slug: header.strip() + "\n" + text for slug, text in notes.items()}


def packed(rows):
    return "\n".join(json.dumps(r, ensure_ascii=False) for r in rows)


def decoded_grades(text):
    """Decode anonymous binary grades independently of the experiment runner."""
    found = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        case, sep, pairs = line.partition("|")
        case = case.strip()
        check(sep and case not in found, "duplicate or malformed judge row")
        found[case] = {}
        for key, value in re.findall(r"(\d+)\s*=\s*([01]{5})\b", pairs):
            check(key not in found[case], "duplicate anonymous grade")
            found[case][key] = value
    return found


def check_rounds(rounds, inventory):
    check(len(rounds) == len(inventory) > 0, "rounds and inventory must correspond")
    for selected, log in zip(rounds, inventory):
        check(len(selected) == N and all(type(r) is int and r > 0 for r in selected)
              and sorted(set(selected)) == selected, "invalid round selection")
        complete = [r for r, arms in enumerate(log, 1) if arms == ARMS]
        check(complete[:N] == selected, "earlier complete rounds omitted")


def check_draws(data):
    """Keep complete matches first. Supplementary draws never count as complete."""
    check(len(data["inventory"]) == len(data["rounds"]) == len(data["draws"]) == 2,
          "expected two banks")
    for log, actual, draws in zip(data["inventory"], data["rounds"], data["draws"]):
        check(len(log) == 11 and all(v == "".join(a for a in ARMS if a in v) for v in log),
              "invalid inventory")
        common = [i for i, v in enumerate(log, 1) if v == ARMS][:N]
        check(common == actual and common, "wrong fully matched rounds")
        matched = [i for i, v in enumerate(log, 1) if set("PST") <= set(v) and i not in common]
        order = common + matched
        check(set(draws) == set(ARMS), "missing arm")
        for a in ARMS:
            priority = [i for i in order if a in log[i - 1]]
            others = [i for i, v in enumerate(log, 1) if a in v and i not in order]
            expected = (priority + others)[:N]
            check(draws[a] == expected and len(set(draws[a])) == N, "incorrect draw")
        if len(common) == N:
            check_rounds([common], [log])


def replay(data, texts):
    """Recreate every input, including anonymous answer order, without network access."""
    runs = {}

    def record(tag, model, prompt, response):
        runs[tag] = dict(model=model, prompt_key=digest(model + "medium" + prompt),
                         reply_key=signature(response))

    for batch, offset in enumerate([0, 17], start=1):
        cases = data["cases"][offset:offset + 17]
        for arm in ARMS:
            for index, rep in enumerate(data["draws"][batch - 1][arm]):
                rng = random.Random(489003 + batch * 101 + rep)
                shuffled = list(cases)
                rng.shuffle(shuffled)
                ids = rng.sample(range(111, 999), len(shuffled))
                inputs = []
                for code, case in zip(ids, shuffled):
                    row = dict(id=str(code), q=case["task"])
                    if arm != "P":
                        row["context"] = data["generic"] if arm == "C" else texts[arm][case["slug"]]
                    inputs.append(row)
                response = {str(k): v["answers"][arm][index] for k, v in zip(ids, shuffled)}
                record(f"{arm}{batch}{rep}", "gpt-6-luna",
                       data["answer_prompt"] + "\n" + packed(inputs), response)

        for k, start in enumerate(range(0, 17, 6)):
            group = cases[start:start + 6]
            seed = sum(offset + start + j + 1 for j in range(len(group)))
            rng = random.Random(51499 + seed)
            inputs = []
            expected = {}
            for item in group:
                answers = [item["positive"], item["negative"]]
                for arm in ARMS:
                    answers.extend(item["answers"][arm])
                scores = item["scores"]
                bits = [scores["pos"], scores["neg"]]
                for arm in ARMS:
                    bits.extend(scores[arm])
                paired = list(zip(answers, bits))
                rng.shuffle(paired)
                answers, bits = zip(*paired)
                code = "T" + str(rng.randrange(1000, 9899))
                ids = rng.sample(range(10, 99), len(answers))
                check(code not in expected, "anonymous case collision")
                expected[code] = dict(zip(map(str, ids), bits))
                inputs.append(dict(id=code, q=item["task"], r=item["criteria"],
                                   a=dict(zip(map(str, ids), answers))))
            rng.shuffle(inputs)
            check(decoded_grades(data["blind_grades"][f"G{batch}{k}"]) == expected,
                  "blind response differs from decoded grades")
            record(f"G{batch}{k}", "gpt-6-sol", data["grader_prompt"] + "\n" + packed(inputs),
                   data["blind_grades"][f"G{batch}{k}"])
    check(runs == data["runs"], "run manifest or input changed")


def validate(data):
    old = previous()
    cases = data["cases"]
    check(len(cases) == len(old) == 34 and data["schema"] == 1, "panel size or schema")
    prior = read(fresh.old.TRIAL)
    check(data["generic"] == prior["generic"] and data["answer_prompt"] ==
          prior["plain_prompt"].replace("45 Thai words", "80 Thai words"), "controls")
    texts = prompt_texts()
    check(list(texts["T"]) == [r["slug"] for r in old], "wrong subjects")
    seen = {r["task"].strip() for r in prior["cases"] + read(fresh.TRIAL)["cases"]}
    banks = [[], []]
    for idx, item in enumerate(cases):
        slug = item["slug"]
        batch, pos = divmod(idx, 17)
        check(slug == old[idx]["slug"] and item["group"] == f"G{batch + 1}{pos // 6}", "order")
        check(item["task"].strip() not in seen and vector(item["criteria"]), "repeated or invalid case")
        seen.add(item["task"].strip())
        banks[batch].append(dict(i=idx + 1, q=item["task"], r=item["criteria"],
                                 good=item["positive"], bad=item["negative"]))
        for arm, key in [("S", "previous_sha256"), ("V", "prior_trial_sha256"),
                         ("T", "context_sha256")]:
            check(item[key] == digest(texts[arm][slug]), "wrong context")
        scores, answers = item["scores"], item["answers"]
        check(set(scores) == set(ARMS) | {"pos", "neg"} and set(answers) == set(ARMS), "arms")
        grade(scores["pos"])
        grade(scores["neg"])
        for arm in ARMS:
            check(vector(scores[arm]) and vector(answers[arm]), "incomplete arm")
            for bits in scores[arm]:
                grade(bits)
    check(tuple(map(signature, banks)) == BANKS, "questions or scoring criteria changed")
    check_draws(data)
    check(len(data["runs"]) == len({m["prompt_key"] for m in data["runs"].values()}) == 56,
          "duplicate or missing runs")
    check(data["rounds"] == ROUNDS, "changed selection")
    replay(data, texts)
    check(signature(data) == EVIDENCE, "frozen run evidence changed")
    return old, cases


def hold(rows):
    return [r["slug"] for r in rows if any(
        compare(r["scores"], a) in {"ลดลง", "ตรวจไม่ได้"} for a in "PCSV")]


def route(rows):
    names = " ".join(f"`{name}`" for name in hold(rows))
    if names:
        return (f"**ให้ใช้ฉบับสั้นเดิมสำหรับ {names}** เพราะผลลดลงเมื่อเทียบอย่างน้อยหนึ่งกลุ่ม "
                "หรือผู้ให้คะแนนไม่ผ่านตัวควบคุม ใช้ทั้งคำสั่งร่วมและวิธีตรวจรายบทจาก "
                "[ฉบับสั้นเดิม](./quick-checks-v1.md) ข้อความของบทเหล่านี้ด้านล่างใช้ตรวจสอบผลเท่านั้น")
    return "ใช้ฉบับทดลองได้ครบตามรายชื่อเมื่อขอลองโจทย์ยาก ยังไม่มีการเปลี่ยนรุ่นเริ่มต้น"


def summary(rows, order):
    counts = Counter(outcomes(rows, order))
    return " | ".join(str(counts[k]) for k in LABELS)


def avg(rows, arm):
    return sum(grade(s) for row in rows for s in row["scores"][arm]) / (N * len(rows))


def ceiling(rows, arm):
    return sum(mean(row, arm) > 4.2 for row in rows)


def table(rows):
    lines = [
        "| บท | P | C | S | V | T | เทียบ P | เทียบ C | เทียบ S | เทียบ V | เทียบ P และ S |",
        "|---|---:|---:|---:|---:|---:|---|---|---|---|---|",
    ]
    for item in rows:
        slug = item["slug"]
        link = f"[{slug}](../prompts/hard-checks.md#{slug})"
        cells = [link] + [f"{mean(item, a):.1f}" for a in ARMS]
        cells.extend(compare(item["scores"], a) for a in "PCSV")
        cells.extend(outcomes([item], "PS"))
        lines.append("| " + " | ".join(cells) + " |")
    return lines


def confirmed(data, rows, order):
    """No credit for partial matches, regardless of their scores."""
    result = []
    for i, row in enumerate(rows):
        result.append(outcomes([row], order)[0] if len(data["rounds"][i // 17]) == N
                      else "ตรวจไม่ได้")
    return result


def matched_means(data, rows):
    values = []
    for i, row in enumerate(rows):
        n = len(data["rounds"][i // 17])
        values.append([sum(grade(x) for x in row["scores"][arm][:n]) / n for arm in ARMS])
    return values


def missed(rows):
    return {
        r["slug"]: [j + 1 for j in range(N) if not any(b[j] == "1" for b in r["scores"]["T"])]
        for r in rows if any(all(b[j] == "0" for b in r["scores"]["T"]) for j in range(N))
    }


def review_notes(rows):
    gaps = missed(rows)
    notes = {
        "lab-clinic-business-judgment": "แยกคนที่มาทั้งสองทางออกก่อน แล้วนับคนที่เพิ่มจริงในกลุ่มร่วมเพียงครั้งเดียวต่อทางเลือก",
        "content-creator-copyright": "หาวันแรกที่มีช่องว่างให้ใช้สิทธิ์ แล้วตัดวันสุดท้ายด้วยสิทธิ์ของชิ้นส่วนที่หมดก่อน",
        "debugging-judgment": "แปลงเวลาประทับทุกเครื่องกลับเป็นเวลาอ้างอิงก่อนลบ ถ้านาฬิกาช้าให้บวกเวลาที่ช้าคืน",
        "finance-judgment": "เทียบมูลค่า ณ เวลาเดียวกัน แล้วแสดงจุดที่การบวกยอดข้ามเวลาทำให้อันดับผิด",
        "grill-my-plan": "ลองลำดับการใช้ทรัพยากรร่วม เริ่มเมื่องานพร้อม และบวกงานที่เหลือหลังปล่อยทรัพยากร",
        "preanalytical-judgment": "หาเวลาเริ่มเร็วสุดจากเวลาสิ้นสุดเดิมลบระยะซ้อนสูงสุด ช้าที่สุดคือเวลาสิ้นสุดเดิม แล้วตรวจปลายทั้งคู่",
        "progress-tracker": "ถ้างานเปิดใหม่ ไล่ทุกงานที่พึ่งมันก่อนบวกน้ำหนักซ้ำ แสดงผลต่างกับยอดเมื่อวาน",
        "python-coach": "ลองอ่านกลุ่มทันทีและหลังใช้ตัววนหลักจนหมด แล้วเทียบอีกครั้งเมื่อรหัสเดียวกันอยู่คนละช่วง",
        "tdd-judgment": "ขยับเวลาอ่านข้ามเส้นหมดอายุ ตรวจทั้งค่าที่คืนและจำนวนครั้งที่อ่านต้นทางแยกตามภาษา",
        "time-blocking": "ลองเลื่อนเวลาออกจากสำนักงานให้ช้าที่สุดที่ยังกลับทัน เพื่อนำช่วงรอก่อนออกไปทำงานที่แบ่งได้",
        "verification-panel": "หาจำนวนผ่านทั้งสองหลักสูตรจากยอดผ่านแต่ละหลักสูตรรวมกัน ลบจำนวนคนทั้งหมด แล้วบวกคนที่ตกทั้งคู่",
    }
    check(set(notes) == set(gaps), "review topics no longer match observed misses")
    lines = [
        f"## จุดที่รุ่นโจทย์ยากพลาดครบห้าครั้งใน {len(gaps)} บท",
        "",
        "ใช้ทวนหลังทำแบบฝึก เลขเกณฑ์อ้างถึงลำดับใน `criteria` ของข้อมูลรายคำตอบ "
        "ข้อสังเกตส่วนนี้เขียนหลังตรวจคะแนน จึงยังไม่มีผลวัดว่าช่วยให้ตอบโจทย์ใหม่ดีขึ้น",
        "",
        "| บท | เกณฑ์ที่พลาดทุกครั้ง | วิธีทวน |",
        "|---|---|---|",
    ]
    for slug, criteria in gaps.items():
        lines.append(f"| {slug} | {', '.join(map(str, criteria))} | {notes[slug]} |")
    return lines + [
        "",
        "**ข้อจำกัดของ python-coach** แม้คะแนนรวมผ่านเทียบ P และ S แต่ T พลาดพฤติกรรมของ "
        "`list(groupby(...))` ทุกครั้ง ตัววนกลุ่มใช้แหล่งข้อมูลร่วมกัน "
        "เมื่อตัววนหลักถูกอ่านหมด กลุ่มที่เก็บไว้จึงรวมได้ศูนย์ทุกกลุ่ม "
        "การอ่านทันทีแก้เรื่องกลุ่มหมดอายุ แต่ยังแยกรหัสที่อยู่ไม่ติดกัน "
        "ดู [เทสต์ที่รันตัวอย่างจริง](../tests/test_hard_checks.py)",
        "",
    ]


def report(data):
    old, rows = validate(data)
    check(route(rows) in LIVE.read_text(encoding="utf-8"), "wrong routing")
    joint = confirmed(data, rows, "PS")
    full = 17 * sum(len(v) == N for v in data["rounds"])
    primary = matched_means(data, rows)
    matched_above = sum(t > max(p, s) for p, _, s, _, t in primary)
    matched_tied = sum(t == max(p, s) for p, _, s, _, t in primary)
    matched_below = len(rows) - matched_above - matched_tied
    balanced = sum(17 for picks in data["draws"] if picks["P"] == picks["S"] == picks["T"])
    strict = Counter(joint)
    direct = [r for i, r in enumerate(rows) if len({
        tuple(data["draws"][i // 17][a]) for a in "PST"}) == 1]
    direct_calls = outcomes(direct, "PS")
    direct_counts = Counter(direct_calls)
    direct_names = " ".join(r["slug"] for r, v in zip(direct, direct_calls) if v == "ผ่าน")
    direct_scores = " · ".join(f"{a} {avg(direct, a):.2f}" for a in "PST")
    n_answers = 17 * len(ARMS) * sum(map(len, data["rounds"]))
    paired_scores = " · ".join(f"{a} **{sum(x[j] for x in primary) / len(rows):.2f}**"
                               for j, a in enumerate(ARMS))
    wins = [r["slug"] for r, v in zip(rows, joint) if v == "ผ่าน"]
    named = " ".join(f"`{s}`" for s in wins)
    held = " ".join(f"`{s}`" for s in hold(rows)) or "ไม่มี"
    comparisons = [
        ("AI เปล่า", "P"), ("คำสั่งให้รอบคอบ", "C"), ("ฉบับสั้นเดิม", "S"),
        ("ฉบับทดลองรอบก่อน", "V"), ("AI เปล่าและฉบับสั้นเดิม", "PS"),
        ("AI เปล่าและฉบับทดลองรอบก่อน", "PV"), ("AI เปล่าและรุ่นก่อนทั้งคู่", "PSV"),
        ("ครบทั้งสี่กลุ่มเทียบ", "PCSV"),
    ]
    numbers = [f"| {title} | {summary(rows, order)} |" for title, order in comparisons]
    marks = " · ".join(f"{a} **{avg(rows, a):.2f}**" for a in ARMS)
    blocked = sum(any(mean(row, a) > 4.2 for a in "PS") for row in rows)
    raw = sum(mean(r, "T") > max(mean(r, "P"), mean(r, "S")) for r in rows)
    return "\n".join([
        "# ผลลองโจทย์ยาก 34 บท",
        "",
        "**ยังยืนยันผลหลักไม่ได้ครบ 34 บท**" if full < len(rows) else
        f"**ผ่านเมื่อเทียบทั้ง AI เปล่าและฉบับสั้นเดิม {len(wins)} จาก {len(rows)} บท**",
        "",
        f"เมื่อดูเฉพาะ AI เปล่า (P) ฉบับสั้นเดิม (S) และรุ่นโจทย์ยาก (T) ทั้งสามเห็นโจทย์"
        f"ลำดับเดียวกันห้ารอบใน {len(direct)} บท มี {direct_counts['ผ่าน']} บทที่ T ผ่านเกณฑ์เทียบทั้ง P และ S "
        f"อีก {direct_counts['ยังไม่ชัด']} บทยังไม่ชัด {direct_counts['ลดลง']} บทลดลง และ "
        f"{direct_counts['ตรวจไม่ได้']} บทตรวจไม่ได้ นี่เป็นผลเสริมที่แยกจากการทดสอบครบห้ากลุ่ม",
        "",
        f"คะแนนเฉลี่ยเต็ม 5 เมื่อเทียบสามกลุ่ม · {direct_scores}",
        "",
        f"บทที่ผ่านเทียบทั้ง P และ S ในผลเสริม · {direct_names or 'ไม่มี'}",
        "",
        (f"ผลหลักเทียบครบห้ากลุ่มได้ห้ารอบใน {full} บท มี {strict['ผ่าน']} บทที่ผ่านเกณฑ์ "
         f"และ {strict['ตรวจไม่ได้']} บทที่ตรวจไม่ได้ {named}").rstrip(),
        "",
        "## ผลหลักจากรอบที่จับคู่ครบทุกกลุ่ม",
        "",
        f"กลุ่มบทที่ 1–17 จับคู่ได้ {len(data['rounds'][0])} รอบ กลุ่มบทที่ 18–34 ได้ "
        f"{len(data['rounds'][1])} รอบ รวม {n_answers} คำตอบ เฉลี่ยแบบให้น้ำหนักแต่ละบทเท่ากัน",
        "",
        paired_scores,
        "",
        f"เทียบกับคะแนนที่สูงกว่าระหว่าง AI เปล่าและฉบับสั้นเดิม รุ่นใหม่สูงกว่า {matched_above} "
        f"เท่ากัน {matched_tied} และต่ำกว่า {matched_below} บท ตัวเลขนี้บอกทิศทางคะแนนดิบเท่านั้น",
        "",
        "## ผลเสริมจากห้าคำตอบต่อแบบ",
        "",
        f"ได้คำตอบครบจำนวนสำหรับทุกบท แต่ลำดับโจทย์บางรอบต่างกัน เฉพาะ P S และ T ใช้ลำดับเดียวกัน"
        f"ได้ครบห้ารอบใน {balanced} บท ใช้ผลเสริมเพื่อหาจุดอ่อน ห้ามนับเป็นชัยชนะในผลหลัก",
        "",
        f"ในชุดเสริม T มีคะแนนเฉลี่ยสูงกว่า P และ S พร้อมกัน {raw} บท ตารางด้านล่างใช้เกณฑ์ผลต่าง ความสม่ำเสมอ และตัวควบคุมเดิม",
        "",
        "## รุ่นที่เทียบ",
        "",
        "- P คือ AI เปล่า และ C เพิ่มคำสั่งทั่วไปให้ตอบอย่างรอบคอบ",
        "- S ใช้ [ฉบับสั้นเดิม](../prompts/quick-checks-v1.md) ที่เปิดตามคำขอ “ฉบับสั้น”",
        "- V ใช้ [ข้อความทดลองรอบก่อน](../prompts/quick-checks.md) ตรงตามที่ทดสอบในชุด B "
        "รวมสองบทที่รอบก่อนให้ย้อนกลับไปใช้ S เพื่อให้ตรวจผลของข้อความแต่ละรุ่นได้",
        "- T ใช้ [รุ่นโจทย์ยาก](../prompts/hard-checks.md) ที่ล็อกไว้ก่อนดูข้อสอบและผลตอบ",
        "",
        f"คะแนนเฉลี่ยดิบเต็ม 5 รวมทุกข้อ · {marks}",
        "",
        "| เทียบ T กับ | ผ่าน | ยังไม่ชัด | ลดลง | ตรวจไม่ได้ |",
        "|---|---:|---:|---:|---:|",
        *numbers,
        "",
        "เมื่อนับหลายกลุ่มพร้อมกัน ต้องผ่านทุกคู่ในข้อเดียวกัน หากตรวจไม่ได้ให้นับแยก "
        "หากมีคู่ที่ลดลงให้จัดเป็นลดลง ที่เหลือเป็นยังไม่ชัด",
        "",
        f"**บทที่ให้กลับไปใช้ S เมื่อขอลองโจทย์ยาก** · {held}",
        "",
        "## โจทย์ยากขึ้นแค่ไหน",
        "",
        f"คัดเฉพาะ 34 บทที่ไม่ผ่านเทียบ P ใน [ชุด B](./fresh-checks.md) บนรายชื่อเดียวกัน "
        f"P ได้เฉลี่ย {avg(old, 'P'):.2f} ในครั้งก่อนและ {avg(rows, 'P'):.2f} ครั้งนี้ "
        f"ข้อที่ P เกิน 4.2 มี {ceiling(old, 'P')} และ {ceiling(rows, 'P')} ข้อตามลำดับ "
        f"ในชุดเสริม P หรือ S เกิน 4.2 รวม {blocked} ข้อ จึงมีช่องให้คะแนนเกินเกณฑ์เทียบทั้งคู่ในชุดเสริมได้สูงสุด "
        f"{len(rows) - blocked} ข้อ แม้ T ได้เต็ม",
        "",
        "โจทย์ใหม่ให้ตรวจหลายเงื่อนไขและคำนวณผลอีกครั้งเมื่อข้อเท็จจริงเปลี่ยน "
        "ขยายความยาวคำตอบที่ขอจาก 60 เป็น 80 คำไทยเท่ากันทุกกลุ่ม ไม่ได้ตัดคำอัตโนมัติ "
        "คะแนนข้ามชุดใช้บอกแนวโน้มเท่านั้น เพราะทั้งโจทย์ เกณฑ์ย่อย และความยาวเปลี่ยนพร้อมกัน",
        "",
        "## ผลรายบทจากชุดเสริม",
        "",
        *table(rows),
        "",
        *review_notes(rows),
        "## วิธีตรวจ",
        "",
        "- ผู้สร้างโจทย์แยกจากผู้ร่าง T เห็นชื่อบทและโจทย์เก่าเพื่อเลี่ยงโจทย์ซ้ำ "
        "แต่ละบทมีโจทย์สมมติใหม่หนึ่งข้อพร้อมเงื่อนไขเปลี่ยนและเกณฑ์ย่อยห้าข้อ "
        "บทด้านคลินิกวัดเฉพาะงานเอกสารและสิทธิ์",
        "- gpt-6-luna ตอบสองชุด ชุดละ 17 ข้อ สุ่มลำดับใหม่ในแต่ละรอบที่พยายามเก็บ "
        "ภายในรอบเดียวกันทุกกลุ่มได้รับลำดับเดียวกัน แต่เก็บครบทุกกลุ่มได้ชุดละสี่รอบ "
        "คำตอบที่ห้าในผลเสริมมาจากเลขรอบต่างกันในบางกลุ่ม ปิดเครื่องมือและแยกเซสชัน "
        "รวมคำตอบที่เลือกมาตรวจ 850 คำตอบจาก 50 ชุดที่ครบตามรูปแบบ "
        "ผู้ตอบไม่ได้เห็นเกณฑ์หรือคำตอบควบคุม",
        f"- ผลหลักใช้ห้ารอบแรกที่ได้ครบทั้งห้ากลุ่ม ลำดับรอบที่ใช้จริงคือ {data['rounds'][0]} และ "
        f"{data['rounds'][1]} ตามลำดับ รับเฉพาะชุดที่มีครบ 17 คำตอบต่อกลุ่มและตรวจในลำดับเดียวกัน "
        "หากได้ไม่ถึงห้ารอบ ให้ดูคะแนนดิบโดยไม่ตัดสินผ่าน",
        f"- ระบบปฏิเสธคำขอ {len(data['rejected'])} ครั้ง หมดเวลา {data['timeouts']} ครั้ง และมีชุดตอบผิดรูปแบบ "
        f"{data['format_retries']} ครั้ง จำกัดการเก็บถึงรอบ 11 ต่อชุด เลือกรอบก่อนให้คะแนน "
        "ชุดเสริมเก็บรอบที่ตรงกันทุกกลุ่มก่อน ตามด้วยรอบที่ P S T ครบ แล้วเติมจากรอบแรกสุดที่เหลือ"
        "ของแต่ละกลุ่มจนครบห้า ดูเลขรอบได้ใน `draws` และรายการที่เก็บได้ใน `inventory`",
        "- gpt-6-sol ตรวจคำตอบที่สลับลำดับและแทนชื่อกลุ่มด้วยรหัส "
        "ให้หนึ่งคะแนนต่อเกณฑ์ที่ตอบถูก ตัวอย่างถูกต้องได้อย่างน้อย 4/5 และผ่านข้อแรก "
        "ตัวอย่างผิดต้องได้ไม่เกิน 2/5 และตกข้อแรก หากผิดเงื่อนไขให้รายงานตรวจไม่ได้ทุกคู่ของข้อนั้น",
        "- ใช้ [เกณฑ์เดิม](../scripts/check_quick_checks.py) ผลต่างเฉลี่ยต้องถึงค่าสูงสุดระหว่าง "
        "0.8 กับสองเท่าของรากที่สองของผลรวมความแปรปรวนตัวอย่างสองกลุ่มหารด้วย 5 "
        "T ต้องเฉลี่ยอย่างน้อย 3 และผ่านข้อแรกทั้งห้ารอบ ผลต่างติดลบถึงเกณฑ์ถือว่าลดลง",
        "- การตอบซ้ำวัดความสม่ำเสมอบนข้อเดิม แต่ละข้อในชุดเดียวกันอาจมีอิทธิพลต่อกัน "
        "เกณฑ์นี้ใช้คัดกรอง ไม่มีการปรับสำหรับการเทียบหลายบท ไม่สรุปผลกับทุกโมเดล "
        "ทุกทางเลือกในบทเต็ม หรืองานจริง และไม่เปลี่ยนสถานะรับรองของบทเต็ม",
        "",
        "[ข้อมูลรายคำตอบ คะแนน และตัวควบคุม](./hard-checks.json) · "
        "[ตัวตรวจ](../scripts/check_hard_checks.py) สร้างข้อความทดสอบและลำดับตรวจซ้ำจากข้อมูลที่บันทึก "
        "เทียบรหัสตรวจสอบ แล้วคำนวณตารางใหม่ได้โดยไม่เรียกโมเดล",
        "",
    ])


if __name__ == "__main__":
    REPORT.write_text(report(read(TRIAL)), encoding="utf-8")
