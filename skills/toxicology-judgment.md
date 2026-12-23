---
skill: toxicology-judgment
title: ตัวช่วยตัดสินใจงานพิษวิทยา/นิติพิษวิทยา (Toxicology Judgment)
type: ADVISE
needs: any
author: "Phanuphong Tameesak - MT Score UP!"
last_edited: 2026-12-24
status: draft
disclaimer: "skill นี้เป็นเครื่องช่วยคิดเพื่อการศึกษาสำหรับงาน clinical/forensic toxicology เท่านั้น ไม่ใช่คำสั่งทางการหรือตัวตัดสินใจแทนผู้ป่วย/ผู้เชี่ยวชาญ การให้ antidote/chelator ผิด = อันตรายถึงชีวิต ผล screen-positive ต้อง confirm ก่อนเสมอ ทุกการตัดสินใจต้องทำตาม protocol ของหน่วยงาน + ยืนยันกับแพทย์/ศูนย์พิษวิทยา (รามาธิบดี สายด่วน 1367) ก่อนปฏิบัติจริง · ผู้นำไปใช้รับผิดชอบการตัดสินใจที่นำไปใช้จริง · ผู้สร้างไม่รับผิดต่อความเสียหายจากการนำไปใช้"
---

# ตัวช่วยตัดสินใจงานพิษวิทยา/นิติพิษวิทยา

ตัวช่วยตัดสินใจในงานพิษวิทยา/นิติพิษวิทยา (clinical + forensic tox lab) — เน้น "ตัดสินใจอะไร + พลาดตรงไหนแล้วอันตราย" ไม่ใช่ท่องตาราง LD50/ชื่อยา

> **VERDICT: อย่ารายงาน "positive" จาก screen เดี่ยว — confirm ด้วย GC-MS/LC-MS ก่อนเสมอ.** #1 trap: ให้ antidote/chelator ผิดคู่ = ตาย (Na-EDTA แทน Ca-EDTA, BAL กับ Cd, 2-PAM เดี่ยวไม่มี atropine). MUST-DO: clarify clinical-vs-forensic + สาร + acute/chronic + เป้าหมาย(screen/confirm/quantify) ก่อนแนะนำ. ช่วยคิดเท่านั้น — แพทย์/ศูนย์พิษวิทยา (สายด่วน 1367) ยืนยันก่อนลงมือ.

> **verify-first:** decision-support ไม่ใช่คำตอบสุดท้าย — เช็คข้อเท็จจริงก่อนเชื่อ (คู่กับ `anti-hallucination`) · ขั้นกระทบคนไข้ = MT/แพทย์ยืนยันก่อนลงมือ

> 🇹🇭 **ปรึกษาด่วน (ไทย):** **ศูนย์พิษวิทยา รามาธิบดี — สายด่วน 1367** (24 ชม.) สำหรับ antidote/management/identification ของสารพิษ · งาน forensic: chain-of-custody ยึดระเบียบ **นิติเวช/ตำรวจ** เพื่อให้ผลใช้ในศาลได้

> ⚠️ **ขอบเขต:** ตัวเลขในสกิล = teaching illustration — ค่าตัดสินจริงยึด **ref/baseline แลบคุณ + SOP** เสมอ · logic เน้น **ผู้ใหญ่**; เด็ก/ทารก/ตั้งครรภ์ (dose/antidote/chelator) ยึด **protocol เฉพาะทาง + ปรึกษาแพทย์/ศูนย์พิษวิทยา 1367**

> 🛑 **RED FLAGS — เจอข้อใด = หยุด ยืนยันกับแพทย์/ศูนย์พิษวิทยา 1367 ก่อน อย่าเชื่อ AI เดี่ยว:** จะให้ antidote/chelator (OP/โลหะ/methanol) · cholinergic crisis แยก OP-vs-carbamate ไม่ได้ · เด็ก/ตั้งครรภ์ · forensic/ตัวอย่างใช้ในศาล · screen-positive กำลังจะรายงานโดยไม่ confirm · critical level (paracetamol/methanol/lithium). — ผิด = ถึงชีวิต

## เครื่องมือ (รันก่อนคิดเลข)
จับคู่ยาแก้พิษ/chelator, คิด % ChE ลด, เช็คเวลาเจาะ TDM หรือชนิดหลอด → **รันสคริปต์ก่อน แล้วค่อยใช้ fork ข้างล่างตีความ** (อย่าจำคู่เอง) · รัน `--help` ก่อน ไม่ต้องอ่านซอร์ส · ไฟล์อยู่ใน `scripts/` ของโฟลเดอร์ skill (ใน repo: `skills/toxicology-judgment/scripts/`)
- `python scripts/antidote_check.py --agent lead --give Na-EDTA` (ใส่ `--give` ได้หลายตัว) → แต่ละคู่ได้สถานะตามตาราง Fork 3–4: `MATCHES CARD` / `CONDITIONAL` / `FORBIDDEN BY CARD` / `WRONG PAIR` / `NOT IN CARD TABLE` + เตือนเมื่อขาดตัวคู่ (2-PAM ไม่มี atropine, cholinergic ที่ยังแยก OP ไม่ได้แต่ไม่มี 2-PAM) · พิมพ์ "EDTA" เฉยๆ = `AMBIGUOUS` (เกลือคือกับดัก) · `--co-suspected` ทำให้ nitrite ใน cyanide = ห้าม · คู่ที่ไม่มีในตาราง **ไม่เคยถูกบอกว่า OK** → ถาม 1367 · ไม่มีขนาดยา
- `python scripts/tox_calc.py che --current 2500 --baseline 6000 --type plasma` (% ลดจาก baseline ของคนไข้เอง; >50% = ระดับ OP ตาม Fork 5; ไม่มี baseline ต้องใส่ `--ref-low` ของแล็บ — ช่วง 3,500–8,000 ในการ์ดไม่ถูกฝังในสคริปต์) · `tdm --half-life --since-start [--interval --since-last-dose --trough-window <ของ SOP> --order trough]` (ถึง steady state หรือยัง = 1−0.5^(t/t½), เกณฑ์ default 5 half-lives; ใช้ t½ ของคนไข้) · `specimen --analyte phenytoin --tube gel` (phenytoin ห้าม gel · tacrolimus/cyclosporine ต้อง whole blood · สารระเหย/CN ต้อง whole blood ปิดสนิท)
- อ่าน output: บรรทัด `VERDICT` (`STOP` / `CHECK` / consistent) หรือ `reading` · สคริปต์ = ตัวช่วยตรวจ ไม่ใช่ผู้สั่งยา: ทุก output มีบรรทัด RED FLAG/`ADVISORY` → แพทย์/ศูนย์พิษวิทยา 1367 ตัดสิน · ทดสอบแล้ว: `evals/test_toxicology_tools.py` (21 ข้อ รวม must-fail control 2 ตัว: ยอมให้ Na-EDTA กับ Pb และอ่าน "% ที่เหลือ" เป็น "% ที่ลด" — ต้องแดง)

## เลือกบทตามสิ่งที่ต้องทวน

คำถามเรื่องหลักการใช้ยาและคำศัพท์ทางเภสัชวิทยาในบทเรียนทั่วไป ให้ไปที่ [pharmacology-judgment](../skills/pharmacology-judgment.md) คำถามเรื่องขอบเขตเอกสารพิษวิทยาหรือข้อจำกัดของการแปลรายงานให้ใช้บทนี้

หากชื่อสารเดียวกันอยู่ได้ทั้งสองบริบท ให้ดูว่าผู้ใช้ต้องส่งงานชนิดใด ถ้ายังแยกไม่ได้ให้ถามเรื่องจุดประสงค์ก่อน อย่าตีความจากชื่อสารอย่างเดียว

## ใช้เมื่อ
- "screen แล้วต้อง confirm มั้ย?" · "positive รายงานเลยได้ไหม?"
- "antidote ตัวนี้ให้อะไร?" · OP / carbamate / paraquat / โลหะหนัก poisoning
- "เก็บ specimen อะไร / เจาะตอนไหน?" · TDM trough vs peak
- forensic case → chain of custody / ใช้ในศาลได้ไหม

## วิธีใช้
วาง skill + บอกเคส (สารที่สงสัย / clinical-forensic / specimen / เป้าหมาย screen-confirm-quantify) → AI เดิน decision fork + เตือนกับดักอันตราย + ชี้ขั้นที่ต้อง confirm/ยืนยันกับแพทย์

---

## วิธีตัดสินใจ (AI: ทำตามนี้)

ก่อนแนะนำ ให้ clarify 4 อย่างก่อนเสมอ:
1. clinical หรือ forensic? — forensic = ทุกขั้นต้องมี chain of custody + confirm (ใช้ในศาล); clinical = เร็ว เพื่อรักษา
2. สารอะไร / สงสัยกลุ่มไหน (opioid / ATS / OP / โลหะ / volatile…) — กำหนด specimen + วิธี + antidote
3. acute หรือ chronic + เวลาที่สัมผัส — เลือก specimen (blood/urine/hair) + marker (RBC vs plasma ChE)
4. เป้าหมาย: screen / confirm / quantify (TDM, BAC) — คนละวิธี คนละ tube

### Fork 1 — Screen vs Confirm (กฎเหล็ก)
> verdict: screen-positive → CONFIRM (GC-MS/LC-MS) ก่อนรายงานเสมอ. screen เดี่ยว = แค่ "สงสัย".
- Screen (immunoassay: EMIT/FPIA/KIMS, color test, latex agglutination) = เร็ว ถูก ไว แต่ cross-react → false positive
- Confirm (GC-MS / LC-MS/MS = gold standard; TLC/HPLC รองลงมา) = จำเพาะ ระบุตัวสารชัด
- กฎ: positive จาก screen → ต้อง CONFIRM ด้วย GC-MS/LC-MS ก่อนรายงาน "positive" เสมอ โดยเฉพาะ forensic/ทางกฎหมาย
- cross-react ที่ต้องระวัง: amphetamine screen ↔ ephedrine/pseudoephedrine/phenylpropanolamine/ranitidine/chloroquine · opiate immunoassay ↔ poppy seed/codeine
- 6-MAM (6-monoacetylmorphine) = marker จำเพาะ heroin (แยก heroin จาก morphine/codeine) — ใช้ตอน confirm

### Fork 2 — เลือก specimen (ตามสาร + ช่วงเวลา)
> verdict: volatile→whole blood ปิดสนิท · acute level→blood · ใช้ล่าสุด(วัน)→urine · ย้อนหลังสัปดาห์-เดือน→hair.
| ต้องการ | เลือก specimen | เหตุผล |
|---|---|---|
| alcohol / toluene / volatile | whole blood (+ GC-headspace) | ระเหย, ปิดสนิท |
| acute drug level / สดๆ | blood (morphine, MA, sedative, ChE) | สะท้อนระดับ ณ เวลานั้น |
| ใช้/สัมผัสล่าสุด (วัน) | urine (morphine, MA, THC-COOH) | ปริมาณมาก metabolite |
| ย้อนหลังหลายสัปดาห์-เดือน | hair (>50 เส้น/2g ตัดชิดโคน), เล็บ | timeline ยาว |
| heroin โดยจำเพาะ | tracheal swab + 6-MAM | marker จำเพาะ |
| โลหะหนัก | blood 10 ml / urine 200 ml | ปริมาณขั้นต่ำต่างชนิด |

THC ตรวจ metabolite THC-COOH ใน urine — ไม่ใช่ THC สด

### Fork 3 — Antidote (decision tree — ผิด = ตาย)
> verdict: OP→atropine+2-PAM · opioid→naloxone · methanol→fomepizole±HD · paraquat→ห้าม O₂ มาก. แยกสารไม่ได้ → ให้แบบ OP จน rule out (แพทย์สั่ง).
- OP (organophosphate) → SLUDGE + muscarinic + nicotinic → Atropine (block muscarinic) + 2-PAM/Pralidoxime (reactivate AChE) — 2-PAM ต้องให้ก่อน "aging" ไม่งั้นไม่ได้ผล
- Carbamate → คล้าย OP แต่ reversible (carbamylation, ฟื้นเอง ~24-48 ชม.) → **Atropine เป็นหลัก** · 2-PAM มักไม่จำเป็น (หลักฐาน "อาจแย่ลง" มาจาก carbaryl เก่า ยังถกเถียง) · ⚠️ **ถ้าแยก OP กับ carbamate ไม่ได้ (unknown cholinergic crisis) → flag ว่าควรให้ 2-PAM ก่อนจน rule out OP (แพทย์/ศูนย์พิษวิทยาเป็นผู้สั่ง)** — พลาด OP อันตรายกว่า (2-PAM ต้องทันก่อน aging) · **ให้คู่ atropine เสมอ — 2-PAM เดี่ยวอาจแย่ลง**
- Paraquat → ไม่มี antidote จำเพาะ; redox cycling → lung fibrosis · Fuller's earth 30% + hemoperfusion <10 ชม. · ห้ามให้ O₂ มาก (เร่ง radical)
- Opioid (miosis + resp depression + coma) → Naloxone IV
- Methanol → **fomepizole/ethanol = block ADH (กัน formate เกิด)** (fomepizole ตัวเลือกแรก, ethanol ถ้าไม่มี) + NaHCO₃ (แก้ acidosis) ± **hemodialysis = remove methanol+formate** (กันตาบอด) — ⚠️ fomepizole ไม่ได้แทน HD: ถ้า acidosis รุนแรง/มีอาการตา/ระดับสูง ยังต้อง HD อยู่บ่อย
- Cyanide → จับ cytochrome → ชุด antidote (nitrite/thiosulfate/hydroxocobalamin) · **hydroxocobalamin = ตัวเลือกแรก/ปลอดภัยเมื่อสงสัย CO ร่วม (nitrite ทำ metHb เพิ่มพิษใน smoke inhalation)**
- Warfarin/coumarin rodenticide → Vitamin K
- โลหะหนัก → chelator ตามโลหะ (Fork 4)

### Fork 4 — Chelator ไหนสำหรับโลหะอะไร (ห้ามจับผิดคู่)
> verdict: Pb→Ca-EDTA (ห้าม Na-EDTA) · As/Hg→BAL · Cd→ห้าม BAL · Fe→desferrioxamine.
| โลหะ | chelator แรก | ห้าม / caveat |
|---|---|---|
| Pb (lead) | Ca-EDTA (หรือ BAL/penicillamine) | ห้ามใช้เกลือ Na-EDTA → hypocalcemic tetany |
| As / Hg | BAL (dimercaprol) / DMPS | — |
| Cd (cadmium) | (ประคับประคอง) | BAL ห้ามใช้กับ Cd → เพิ่มพิษไต |
| Cu / Wilson's | Penicillamine | ⚠️ ระวังในคนแพ้ penicillin (cross-react ได้ ไม่ใช่ contraindication เด็ดขาด) |
| Fe เกิน / transfusion | Desferrioxamine | — |
| Nickel carbonyl (acute) | Dithiocarb (DDC) | DOC |

### Fork 5 — RBC-AChE (chronic) vs plasma ChE (acute)
> verdict: acute→plasma ChE (ไว แต่ตับวาย=false low) · chronic/ผลจริงต่อ target→RBC-AChE. OP จริง = ChE ลด >50% จาก baseline.
- Plasma pseudocholinesterase (butyryl-ChE) = สังเคราะห์ที่ตับ ฟื้นเร็ว → ไวต่อ acute แต่ ลดได้จากตับวาย/ทุพโภชนาการ (false low)
- RBC-AChE (true ChE) = ตัวเดียวกับที่ NMJ/CNS → สะท้อนผลต่อ target จริง + chronic/cumulative, ฟื้นช้า
- OP poisoning จริง: ChE ลด >50% จาก baseline · ref ~3,500–8,000 U/L (⚠️ *เลข illustrative — RBC-AChE ขึ้นกับวิธี/เครื่อง ต้องยึดช่วงอ้างอิง + baseline ของแล็บตัวเอง ไม่ใช่ค่ากล่อง — ดู `lab-management-judgment`*)

### Fork 6 — TDM timing (LADME + steady state)
> verdict: เจาะที่ steady state เสมอ · toxicity→trough (ก่อน dose) · efficacy→peak (aminoglycoside).
- เจาะที่ steady state เสมอ
- Trough = เจาะก่อน dose ถัดไป (ต่ำสุด) → ประเมิน toxicity (ใช้บ่อยสุด)
- Peak = หลัง dose → ประเมินประสิทธิภาพ (aminoglycoside)
- specimen: serum preferred · gel separator tube ดูดซับยา (phenytoin) → ใช้ plain tube · tacrolimus + cyclosporine ใช้ whole blood
- ยา narrow-range: phenytoin/phenobarbital/valproate, digoxin, lithium, vancomycin/aminoglycoside, tacrolimus/cyclosporine/sirolimus, theophylline, methotrexate

### Fork 7 — Forensic chain of custody
> verdict: chain หลุดแม้ขั้นเดียว = ใช้ในศาลไม่ได้ แม้ผลถูก. forensic = confirm (GC-MS/LC-MS) เสมอ.
- forensic specimen ทุกขั้น: ปิดผนึก + เซ็นชื่อ + log ผู้ถือครองทุกทอด + ป้องกัน tampering
- chain หลุดแม้ขั้นเดียว = หลักฐานใช้ในศาลไม่ได้ (inadmissible) แม้ผลแลบถูก
- forensic = ต้อง confirm (GC-MS/LC-MS) เสมอ
- 💊 **Drug-of-abuse screen — กันสับ/เจือจางตัวอย่าง (โดยเฉพาะงานวินัย/ยืนยันเลิกยา):** ปัสสาวะ window สั้น (~วัน — *drug-dependent มาก*; หยุดไม่กี่วันตรวจไม่เจอ; เส้นผมย้อนได้ ~สัปดาห์-เดือน, Fork 3) + เสี่ยง "สับฉี่"/เจือจาง → ใช้ **observed/witnessed collection + เช็คอุณหภูมิ + validity test (creatinine/specific gravity)** กัน adulteration *(ตาม SOP/กฎหมาย/สิทธิความเป็นส่วนตัว — ไม่ใช่ default ทุกเคส)* · งานที่มีผลทางวินัย/กฎหมาย = chain-of-custody + confirm เสมอ (อย่ารายงานจาก screen เดี่ยว)

## กับดัก (Anti-patterns)
- 🔴 รายงาน "positive" จาก screen โดยไม่ confirm → false positive จาก cross-react — confirm GC-MS/LC-MS ก่อนเสมอ
- 🔴 ให้ antidote ผิด — carbamate ที่ **confirm แล้ว** ไปให้ 2-PAM โดยไม่จำเป็น (แต่ unknown/สงสัย OP = ต้องให้ก่อน rule out) · ลืม atropine+2-PAM ใน OP · naloxone ใน OP
- 🔴 paraquat ให้ O₂ มาก = แย่ลง (เร่ง redox/radical)
- 🔴 TDM เจาะผิดเวลา — เจาะก่อน steady state / peak ตอนควร trough → ปรับ dose ผิด
- 🔴 chain of custody หลุด → ผลถูกแต่ใช้ในศาลไม่ได้
- 🔴 specimen ผิดชนิด — volatile (alcohol/CN) เก็บ tube เปิด/gel = ระเหย/ดูดซับ · tacrolimus ใช้ serum (ควร whole blood) · phenytoin ใน gel tube
- 🔴 plasma ChE false-low จากตับวาย → วินิจฉัย OP เกินจริง — ดู RBC-AChE + baseline
- 🔴 BAL กับ Cd / Na-EDTA กับ Pb → เพิ่มพิษไต / hypocalcemic tetany
- 🔴 corrosive ingestion → ทำให้อาเจียน/neutralize = re-expose หลอดอาหาร/เกิดความร้อน → ห้าม; เจือจางด้วยน้ำ/นม
- 🔴 organochlorine ชัก → ให้ epinephrine = myocardial irritability (ห้าม); ใช้ diazepam/phenobarbital

> NOTE: ความรู้พื้นฐาน (LD50 class, ADME, drug/metal/plant lists, TLC method) → ดู "ตำรา/แหล่งอ้างอิงมาตรฐาน"

## ช่องสำหรับผู้เชี่ยวชาญเติม
> เติม cutoff/ref-range ของ analyzer + protocol confirm ที่ห้องแลบของคุณใช้จริง (เครื่อง/reagent อะไร)
> เติม antidote/chelator stock + dosing protocol + ช่องทางปรึกษาศูนย์พิษวิทยาในพื้นที่ของคุณ
> เติม cross-react list ของ immunoassay kit ที่ใช้จริง + ยา/อาหารท้องถิ่นที่เคยทำให้ false positive

---
*skill นี้เป็นเครื่องช่วยคิดเพื่อการศึกษาสำหรับงาน clinical/forensic toxicology เท่านั้น ไม่ใช่คำสั่งทางการหรือตัวตัดสินใจแทนผู้ป่วย/ผู้เชี่ยวชาญ การให้ antidote/chelator ผิด = อันตรายถึงชีวิต ผล screen-positive ต้อง confirm ก่อนเสมอ ทุกการตัดสินใจต้องทำตาม protocol ของหน่วยงาน + ยืนยันกับแพทย์/ศูนย์พิษวิทยา (รามาธิบดี สายด่วน 1367) ก่อนปฏิบัติจริง · ผู้นำไปใช้รับผิดชอบการตัดสินใจที่นำไปใช้จริง · ผู้สร้างไม่รับผิดต่อความเสียหายจากการนำไปใช้*