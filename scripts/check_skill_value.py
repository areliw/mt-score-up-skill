"""Replay paired decision outcomes from the frozen five-round study, offline."""
from __future__ import annotations

from dataclasses import dataclass
from statistics import median

import check_transfer_checks as original
from check_quick_checks import ROOT, check, controls, grade, vector

OUT = ROOT / "eval/skill-value.md"


@dataclass(frozen=True)
class Change:
    rescue: int
    harm: int
    both: int
    neither: int
    more: int
    less: int

    @property
    def n(self):
        return self.rescue + self.harm + self.both + self.neither

    @property
    def net(self):
        return self.rescue - self.harm


def compare_rows(rows, baseline, arm):
    bins = {"01": 0, "10": 0, "11": 0, "00": 0}
    more = less = 0
    for row in rows:
        scores = row["scores"]
        check(controls(scores), "cannot report a case with failed grading controls")
        left, right = scores[baseline], scores[arm]
        check(vector(left) and vector(right), "expected matched sets of five")
        for before, after in zip(left, right, strict=True):
            grade(before)
            grade(after)
            bins[before[0] + after[0]] += 1
            for x, y in zip(before[1:], after[1:], strict=True):
                more += x < y
                less += x > y
    return Change(bins["01"], bins["10"], bins["11"], bins["00"], more, less)


def breakdown(row):
    flags = []
    for arm in "CSHT":
        d = compare_rows([row], "P", arm)
        flags.append(f"{d.rescue} / {d.harm}" if d.rescue or d.harm else "—")
    # Expose what a net-zero summary would hide.
    t = compare_rows([row], "P", "T")
    result = "มีข้อหลักถอย" if t.harm else "มีข้อหลักดีขึ้น" if t.rescue else "ข้อหลักไม่เปลี่ยน"
    return "| " + " | ".join([row["slug"], *flags, f"{t.more} / {t.less}", result]) + " |"


def render():
    data = original.read(original.TRIAL)
    _, rows = original.validate(data)
    texts = original.prompts(data["plan"])
    count = len(rows)
    labels = {"P": "AI เปล่า", "C": "สั่งให้รอบคอบ", "S": "ฉบับสั้นเดิม",
              "H": "รุ่นโจทย์ยาก", "T": "ฉบับตรวจซ้ำ"}
    scores = []
    for baseline, arm in ("PC", "PS", "PH", "PT", "CH", "CT", "HT"):
        d = compare_rows(rows, baseline, arm)
        scores.append(f"| {arm} เทียบ {baseline} | {d.rescue} | {d.harm} | {d.net:+} | "
                      f"{d.both} | {d.neither} | {d.more} / {d.less} |")
    sizes = []
    for arm, label in labels.items():
        lens = [len(texts[arm][r["slug"]]) if arm in texts else
                len(data["generic"]) if arm == "C" else 0 for r in rows]
        first = [b[0] for r in rows for b in r["scores"][arm]]
        sizes.append(f"| {arm} · {label} | {first.count('1')}/{len(first)} | "
                     f"{int(median(lens)):,} | {sum(lens) * len(data['rounds']):,} |")
    t, h = (compare_rows(rows, "P", a) for a in "TH")
    harmed = [r["slug"] for r in rows if compare_rows([r], "P", "T").harm]
    rescued = [r["slug"] for r in rows if compare_rows([r], "P", "T").rescue]
    return "\n".join([
        "# เปิดสกิลแล้วตัดสินใจดีขึ้นไหม",
        "",
        f"จาก {count} บท บทละ {len(data['rounds'])} รอบ รวม {t.n} คู่ เมื่อเทียบกับ AI เปล่า "
        f"**รุ่นโจทย์ยากตอบถูกเพิ่ม {h.rescue} คู่ ถอย {h.harm} คู่** "
        f"ส่วน **ฉบับตรวจซ้ำตอบถูกเพิ่ม {t.rescue} คู่ ถอย {t.harm} คู่** "
        "จึงยังไม่มีเหตุผลให้เปลี่ยนทุกงานไปใช้ฉบับตรวจซ้ำ",
        "",
        "## ประโยชน์ที่พบและข้อเสีย",
        "",
        "ดูข้อแรกของเกณฑ์ที่กำหนดไว้ก่อนทดสอบ เป็นตัวแทนคำตัดสินหลักเท่านั้น "
        "ดีขึ้นเมื่อรุ่นที่ทดสอบตอบถูกในคู่ที่ฐานตอบผิด ถอยเมื่อรุ่นที่ทดสอบตอบผิดในคู่ที่ฐานตอบถูก "
        "รายงานทั้งสองทิศแยกกัน เพราะผลเสียแต่ละชนิดอาจรุนแรงต่างกัน "
        "อีกสี่ข้อวัดเงื่อนไขอื่น เช่น หลักฐานหรือคำตัดสินเมื่อข้อมูลเปลี่ยน นับเป็นรายเกณฑ์",
        "",
        "| รุ่น | ผ่านข้อหลัก | มัธยฐานอักขระเสริมต่อข้อ | รวมอักขระเสริมทุกรอบ |",
        "|---|---:|---:|---:|",
        *sizes,
        "",
        "| รุ่นเทียบฐาน | ดีขึ้น | ถอย | สุทธิ | ถูกทั้งคู่ | ผิดทั้งคู่ | เกณฑ์อื่นได้เพิ่ม / เสีย |",
        "|---|---:|---:|---:|---:|---:|---:|",
        *scores,
        "",
        "C ช่วยแยกผลของการเตือนให้รอบคอบออกจากเนื้อหาเฉพาะบท "
        "ถ้าทำได้พอกัน ให้ทดลองใช้คำสั่งที่สั้นกว่าก่อนลงทุนขยายบท "
        "จำนวนอักขระนับข้อความเสริม Unicode ตามที่ส่งในแต่ละข้อ รวมข้อความร่วมที่ส่งซ้ำ "
        "ไม่รวมโจทย์และคำตอบ ไม่มีข้อมูลโทเคนจริง เวลา เงิน หรือความถี่ใช้ จึงยังคำนวณผลตอบแทนทางการเงินไม่ได้",
        "",
        "### ควรทดสอบอะไรต่อเมื่อมีงานจริง",
        "",
        f"- บทที่ T มีคู่ดีขึ้นเทียบ P ได้แก่ {', '.join(rescued)} "
        "ในโจทย์ประสานงาน AI เปล่าบางรอบแจ้งจำนวนสำรองในห้องรวมเกินกติกา "
        "ให้ดูว่าเตือนสั้น ๆ เรื่องผู้รับและข้อมูลที่ส่งได้ก็พอหรือยัง",
        f"- บทที่ T มีคู่ถอยเทียบ P ได้แก่ {', '.join(harmed)} "
        "เช่น ในโจทย์ใบอบรมจำลอง มีการนับใบต่างสาขาในหมวดที่ถูกห้าม "
        "ให้ตรวจเงื่อนไขตัดสิทธิ์ก่อนเลือกแผน",
        "- บทที่ข้อหลักตรงกัน ให้หยุดขยายถ้ายังไม่มีงานที่ผิดซ้ำ งานแก้มือที่ลดลง "
        "หรือความเสี่ยงเฉพาะที่ต้องคุม การเสมอในข้อเดียวไม่พอสำหรับลบบท",
        "",
        "## ผลแยกรายบท",
        "",
        "แต่ละช่องเทียบกับ P แสดงจำนวนคู่ดีขึ้น / ถอย เครื่องหมาย — หมายถึงผลข้อหลักตรงกันทุกครั้ง "
        "รวมกรณีผิดเหมือนกันด้วย คอลัมน์เกณฑ์อื่นเป็นจำนวนข้อที่ได้เพิ่ม / เสียของ T เทียบ P",
        "",
        "| บท | C | S | H | T | เกณฑ์อื่น T | ข้อหลัก T |",
        "|---|---:|---:|---:|---:|---:|---|",
        *(breakdown(row) for row in rows),
        "",
        "## ข้อจำกัด",
        "",
        "วิเคราะห์ย้อนหลังจาก [คำตอบเดิม](./transfer-checks.json) จับคู่ตามบทและรอบใน "
        "[การทดสอบฉบับตรวจซ้ำ](./transfer-checks.md) ใช้ข้อความทดลองตรงตัวก่อนคัดบทที่ถอยออก "
        "การตอบโจทย์เดิมซ้ำไม่ได้สร้างโจทย์อิสระเพิ่ม ผลต่างอาจเกิดจากความผันผวน "
        "ใช้เป็นสัญญาณให้ตรวจสาเหตุ เกณฑ์ยืนยันชัยชนะและสถานะบทเต็มยังคงเดิม "
        "ผลครอบคลุมเฉพาะโจทย์สมมติของชุดนี้ ไม่มีการทดสอบกับผู้ป่วยหรือการใช้งานจริง",
        "",
        "[แนวทางตัดสินใจจัดการสกิล](../docs/skill-registry-spec.md#skill-value) · "
        "[คำนวณซ้ำโดยไม่เรียกโมเดล](../scripts/check_skill_value.py)",
        "",
    ])


if __name__ == "__main__":
    OUT.write_text(render(), encoding="utf8")
