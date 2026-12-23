---
skill: infection-control-judgment
title: แยกงานควบคุมการติดเชื้อและความปลอดภัยด้านสารเคมี (Infection Control)
type: ADVISE               # ช่วยตัดสินใจ IPC/ความปลอดภัย ไม่ใช่ตำรา CDC
needs: any                 # ใช้ได้กับ AI ทุกตัว
author: "Phanuphong Tameesak - MT Score UP!"
last_edited: 2026-12-24
status: draft
disclaimer: "ช่วยคิดการป้องกันการติดเชื้อ/ความปลอดภัยทางชีวภาพเพื่อการศึกษา ไม่ใช่คำสั่งทางการแพทย์ — ต้องทำตามนโยบาย IPC + มาตรฐานความปลอดภัย (กรมควบคุมโรค/สถาบันบำราศนราดูร·ไทย; CDC/HICPAC/ISO 15190/WHO·สากล) + คณะกรรมการ IC ของหน่วยงานจริงเสมอ · ผู้นำไปใช้รับผิดชอบการตัดสินใจที่นำไปใช้จริง · ผู้สร้างไม่รับผิดต่อความเสียหายจากการนำไปใช้"
---

# โค้ชป้องกันการติดเชื้อ/biosafety — PPE/precaution/ห้องแยก

ตัดสินใจ "เคสนี้ใช้ PPE/precaution/ห้องแบบไหน" — ป้องกันตัวเอง+คนไข้+ห้องแล็บไม่ให้แพร่เชื้อ ไม่ใช่ท่อง guideline (= commodity ดู CDC/WHO)

> **VERDICT: เลือกการป้องกันตาม "ทางแพร่เชื้อ" — contact→ถุงมือ+กาวน์ · droplet→surgical mask · airborne(TB/หัด/สุกใส)→N95+ห้องความดันลบ.**
> **กับดักอันดับ 1: airborne ใช้ surgical mask แทน N95 หรือเอาไปห้องความดันบวก = เป่าเชื้อแพร่ทั่ว** (สลับชนิดห้อง = หายนะ).
> สำหรับ MT/lab ที่จับ specimen ติดเชื้อทุกวัน + งาน IPC · เชื้อก่อโรค/AST ดู `clinmicro-judgment` · ความปลอดภัยระดับระบบ (ISO 15190) ดู `lab-management-judgment`

> **verify-first:** decision-support ไม่ใช่คำตอบสุดท้าย — เช็คข้อเท็จจริงก่อนเชื่อ (คู่กับ `anti-hallucination`) · ขั้นที่กระทบคนไข้ = MT/แพทย์ยืนยันก่อนลงมือ

## เครื่องมือ (รันก่อนคิดเลข)
ไม่มีเลขให้คิด แต่ "แผน PPE/ห้อง ตรงกับทางแพร่เชื้อไหม" ตรวจกฎได้แน่นอน → **รันสคริปต์เช็คแผนก่อนยืนยัน แล้วค่อยใช้ judgment ข้างล่าง** · รัน `--help` ก่อน ไม่ต้องอ่านซอร์ส · ไฟล์อยู่ใน `scripts/` ของโฟลเดอร์ skill (ใน repo: `skills/infection-control-judgment/scripts/`)
- `python scripts/precaution_check.py plan --map data/agent_routes_teaching.json --agent tuberculosis --mask surgical --room positive --hand alcohol` → ตาราง required vs proposed ราย item (mask / room / gloves / gown / hand) = PASS / WARN / FAIL · `--aerosol-procedure` (ต้อง N95 แม้โรค droplet) · `--immunocompromised-host` (ห้องความดันบวก) · airborne + host ภูมิต่ำ = CONFLICT ส่ง IPC (การ์ดไม่ครอบ สคริปต์ไม่เดาให้)
- `python scripts/precaution_check.py sequence --don gown,mask,gloves --doff gloves,gown,mask,hand-hygiene` → เช็คลำดับใส่/ถอด (Fork 2) + ล้างมือปิดท้าย (Fork 1)
- แผนที่ agent → ทางแพร่ใน `data/` = ตัวอย่างของการ์ดเอง แก้ตามนโยบาย IPC ได้ · output มีบรรทัด `ADVISORY` · ⚠️ การ์ดนี้ไม่มี digest วิชารองรับ — กฎมาจากตัวการ์ด (เทียบ CDC/HICPAC แล้วตาม CHANGELOG) · ทดสอบแล้ว: `evals/test_infection_control_judgment_tools.py` (14 ข้อ รวม must-fail control 2 ตัว: ยอม surgical mask กับ airborne · ยอมห้องความดันบวกกับ airborne — ต้องแดง)

## เลือกส่วนของเอกสารอบรม

- **การควบคุมการติดเชื้อและความปลอดภัยทางชีวภาพ** ใช้เฉพาะหัวข้อที่ตรงใน Fork 1–6
- **ความปลอดภัยด้านสารเคมีและอาชีวอนามัย** ไปที่ Fork 7 โดยตรง

ถ้าคำขอเดียวมีทั้งสองเรื่อง ให้แยกหัวข้อและผู้รับผิดชอบทวนตามเอกสารหน่วยงาน เก็บข้อจำกัดเดิมของแต่ละส่วนไว้ การจัดหมวดเอกสารไม่ใช่การอนุมัติปฏิบัติงาน

## ใช้เมื่อ
- เคสนี้ใช้ PPE อะไร / precaution แบบไหน / ห้องความดันบวกหรือลบ
- เข็มตำ/สัมผัสสารคัดหลั่ง → ทำอะไรต่อ
- จัดการ specimen/เชื้อเสี่ยงในแล็บ (biosafety)
- จัดการ **สารเคมี/ไอระเหย (formalin/xylene) / สารหก / ของเสียเคมี** ในแล็บ (chemical & occupational safety)

## วิธีใช้
วาง skill นี้ + เล่าสถานการณ์ (เชื้อ/หัตถการ/ผู้ป่วย) → AI ชี้ระดับการป้องกัน + กับดักที่ทำให้แพร่เชื้อ

---

## วิธีตัดสินใจ (AI: ทำตามนี้) — forks

### Fork 1 — Hand hygiene: alcohol vs สบู่+น้ำ
> **VERDICT: alcohol hand-rub ทุกครั้ง — ยกเว้นมือเปื้อนชัด หรือ *C. difficile*/spore → สบู่+น้ำ.**
- **default = alcohol hand-rub** (ฆ่า bacteria/virus/fungi ดี + เร็ว)
- ⚠️ **ใช้สบู่+น้ำเมื่อ: (1) มือเปื้อนเห็นชัด (2) สงสัย/ดูแล *C. difficile*** — **spore แอลกอฮอล์ฆ่าไม่ได้** ต้องล้างออกด้วยน้ำ (anthrax = spore เช่นกัน · *norovirus = ไวรัสไม่มีเปลือก* แอลกอฮอล์ได้ผลแย่ → สบู่+น้ำ)
- WHO **5 Moments:** ก่อนสัมผัสผู้ป่วย · ก่อนหัตถการ sterile · หลังสัมผัสสารคัดหลั่ง · หลังสัมผัสผู้ป่วย · หลังสัมผัสสิ่งแวดล้อมรอบเตียง · **ล้างมือทุกครั้งหลังถอดถุงมือ**

### Fork 2 — เลือก mask/PPE ตามทางแพร่
> **VERDICT: droplet→surgical mask · airborne หรือหัตถการสร้าง aerosol→N95.**
- **Surgical mask = กัน droplet** (เม็ดใหญ่ ตกใน ~1-2 เมตร)
- **N95/respirator = กัน airborne** (กรอง ≥95% ที่ขนาดเจาะผ่านยากสุด ~0.3 µm — เล็ก/ใหญ่กว่ากรองได้ดีกว่า) → ใช้กับ **TB/หัด/สุกใส + หัตถการที่สร้าง aerosol** (ใส่ท่อ/ดูดเสมหะ/พ่นยา) แม้โรค droplet
- **ลำดับใส่ PPE:** กาวน์ → mask → ถุงมือ (ถุงมือสุดท้าย) · **ถอด:** ถุงมือก่อน → ... → ล้างมือ

### Fork 3 — Transmission-based precaution (3 ชนิด)
> **VERDICT: จับคู่เชื้อ→precaution: contact=ถุงมือ+กาวน์ · droplet=mask · airborne=N95+ห้องลบ. + standard precaution กับทุกคนเสมอ.**

| ชนิด | เชื้อตัวอย่าง | ป้องกัน |
|---|---|---|
| **Contact** | MRSA/VRE/MDR-GNB/C.diff | ถุงมือ + กาวน์ |
| **Droplet** | ไข้หวัดใหญ่/pertussis/meningococcus | mask + ระยะห่าง **≥6 ฟุต (CDC); ขั้นต่ำ 1 ม. (WHO)** |
| **Airborne** | **TB/หัด/สุกใส** | **N95 + ห้องความดันลบ (AIIR)** |
- ⚠️ **CDC ปรับขึ้นเป็น ≥6 ฟุต** (เดิม 3 ฟุต เป็นแค่พื้นต่ำสุด) — เชื้อรุนแรง (smallpox/SARS) droplet ไปได้ไกลกว่านั้น → ใส่ mask ทันทีที่เข้าห้อง
- standard precaution = ใช้กับทุกคน (ถือว่าเลือด/สารคัดหลั่งทุกคนติดเชื้อได้)

### Fork 4 — ห้องแยก: ความดันลบ vs บวก (อย่าสลับ = อันตราย)
> **VERDICT: ความดันลบ = กันเชื้อ "ออก" (airborne) · ความดันบวก = กันเชื้อ "เข้า" (ภูมิคุ้มกันต่ำ). สลับ = หายนะ.**
- **Negative pressure (AIIR):** **เฉพาะ airborne** — TB/หัด/สุกใส/disseminated zoster (⚠️ สุกใส·zoster ต้อง **airborne + contact** คู่กัน ไม่ใช่ airborne อย่างเดียว) → ดูดอากาศออก **กันเชื้อแพร่ออก** — AIIR สงวนไว้สำหรับเชื้อที่ลอยในอากาศเท่านั้น
- ⚠️ **หนองไหลคุมไม่อยู่ / กลั้นอุจจาระไม่ได้ = Contact ไม่ใช่ airborne:** → **ห้องเดี่ยว (preferred) หรือ cohort** (ไม่ต้องความดันลบ) เพราะความเสี่ยงคือ *สัมผัส/สิ่งแวดล้อมปนเปื้อน* ไม่ใช่เชื้อลอยในอากาศ — **ยกเว้นตัวโรคเองเป็น airborne** (แผล/หนองจาก TB นอกปอด, ตุ่มสุกใส/zoster) → ต้อง **airborne + contact** · อย่าเอาเคส contact ล้วนไปเปลืองห้อง AIIR ที่มีจำกัด
- **Positive pressure:** ผู้ป่วย **ภูมิคุ้มกันต่ำ** (BMT/neutropenia) → ดันอากาศออก **กันเชื้อเข้าหาผู้ป่วย**
- ⚠️ **สลับ = หายนะ:** เอา TB ไปห้องความดันบวก = เป่าเชื้อออกไปทั่ว · ไม่พอ → **cohorting** (รวมผู้ป่วยเชื้อเดียวกัน)

### Fork 5 — Post-exposure (เข็มตำ/สัมผัสสารคัดหลั่ง)
> **VERDICT: ล้างทันที → report → รับ PEP ตามโปรโตคอล (HIV ยิ่งเร็วยิ่งดี). ห้ามปิดเงียบ.**
- หยุด+ล้าง → ประเมินแหล่ง (HIV/HBV/HCV status) → **report + รับ PEP ตามโปรโตคอล** (HIV PEP ยิ่งเร็วยิ่งดี; HBV ดู immune status/HBIG)
- **บุคลากรควรมีภูมิล่วงหน้า:** HBV, varicella, MMR, influenza · ⚠️ single-dose (เช่น influenza) ภูมิขึ้น ~2-3 สัปดาห์หลังฉีด แต่ **HBV/varicella/MMR เป็น multi-dose series — ต้องฉีดครบชุดก่อนถึงจะถือว่ามีภูมิ** (HBV ยืนยันด้วย anti-HBs ≥10 mIU/mL หลังครบ 3 เข็ม)

### Fork 6 — Biosafety ในแล็บ
> **VERDICT: เชื้ออันตราย (TB culture, B. pseudomallei AST) ต้อง BSL-3 — lab BSL-2 ทำไม่ได้.**
- จัดการ specimen ตามระดับความเสี่ยงเชื้อ (BSL) · เชื้ออันตราย (**M. tuberculosis culture, Burkholderia pseudomallei AST**) = **ต้อง BSL-3** (lab ทั่วไป BSL-2 ทำไม่ได้)
- closed-system/automation = ลด aerosol/exposure · spill ชีวภาพ → containment + disinfectant ตาม SOP

### Fork 7 — สารเคมี/ความปลอดภัยอาชีวะ (formalin/spill/waste) — คนละชุดควบคุมกับชีวภาพ
> **VERDICT: อันตรายเคมี ≠ ชีวภาพ → ไอระเหยเคมีใช้ fume hood ไม่ใช่ BSC · อ่าน SDS ก่อนใช้ · spill ใหญ่/ระเหย/ไม่รู้จัก = อพยพ+เรียกทีม อย่าฮีโร่ · ทิ้งของเสียแยกตาม incompatibility.**
- ⚠️ **อย่าใช้ biosafety cabinet (BSC) แทน fume hood กับสารระเหย (formalin/xylene):** BSC ส่วนใหญ่ (type A) **หมุนเวียนอากาศกลับ** → ไอเคมีฟุ้งใส่คน + สะสมไส้กรอง → **default = chemical fume hood**; BSC ใช้ได้เฉพาะรุ่น/การต่อท่อที่ผู้ผลิต+SOP อนุญาตสำหรับสารนั้น (ไม่ใช่ ducted ทุกตัวรับสารระเหยได้ — A2 thimble มีข้อจำกัด) — BSC คุม *aerosol ชีวภาพ* ไม่ใช่ไอเคมี
- **formaldehyde/formalin = สารก่อมะเร็ง + sensitizer/ระคายเคือง/พิษเฉียบพลัน** (ไม่ใช่แค่มะเร็งระยะยาว) → ที่ระบายอากาศดี, ปิดภาชนะ, PPE, มี spill kit + (ตามเกณฑ์) เฝ้าระวังระดับสัมผัส · ⚠️ ค่า exposure limit (PEL/STEL/TWA) = **teaching — ยึดเกณฑ์ที่บังคับในพื้นที่ (OSHA/มอก./กรมสวัสดิการฯ)** ไม่ใช่เลขสากลตัวเดียว
- **spill เคมี:** ประเมินขนาด/ชนิด → เล็ก+รู้จัก = spill kit ดูดซับตาม SDS · **ใหญ่/ระเหย/ไวไฟ/ไม่รู้จัก = อพยพ + เรียกทีม** (ต่างจาก spill ชีวภาพที่ราด disinfectant — เคมีบางตัวเจอ disinfectant ยิ่งอันตราย)
- **เก็บ/ทิ้งแยกตาม incompatibility:** กรด≠เบส · oxidizer≠ไวไฟ · แยก solvent **halogenated/non-halogenated** + formalin/aqueous ตาม SDS · formalin/solvent **ห้ามทิ้งลงท่อ** เว้นได้รับอนุญาต → ตาม SOP ของเสีย
- **occupational อื่น:** ถังแก๊สอัด (ยึดให้แน่น) · cryogen/LN₂ (เสี่ยง asphyxiation/ผิวไหม้เย็น → ที่ระบายอากาศ) · ergonomics (pipette/กล้องซ้ำ ๆ) · เข็มตำ/bloodborne = Fork 5
- **ระบบ:** chemical hygiene plan + SDS เข้าถึงได้ + ฉลาก GHS (โยง `lab-management-judgment` ISO 15190)

---

## กับดัก (Anti-patterns)
- **ใช้ alcohol-rub กับ C. difficile** — spore ไม่ตาย ต้องสบู่+น้ำ
- **ใช้ surgical mask กับ TB/airborne** — ต้อง N95 + ห้องความดันลบ
- **ถือ 3 ฟุตเป็นระยะปลอดภัยของ droplet** — CDC ปรับขึ้น ≥6 ฟุต แล้ว เชื้อรุนแรงไปได้ไกลกว่า → ใส่ mask เร็วขึ้น
- **เอาผู้ป่วยติดเชื้อ airborne ไว้ห้องความดันบวก** — เป่าเชื้อออกทั่ว (สลับชนิดห้อง)
- **ส่งเคส contact ล้วน (หนองไหล/กลั้นอุจจาระไม่ได้ ที่ตัวโรคไม่ใช่ airborne) เข้าห้องความดันลบ** — ความดันลบ (AIIR) สงวนสำหรับ airborne (TB/หัด/สุกใส); contact ใช้ห้องเดี่ยว/cohort ก็พอ — เข้าใจผิดว่า "หนองไหล = ต้อง AIIR" ทำให้เปลืองห้องแยกที่มีจำกัด (กลับกัน: แผลหนองจาก TB นอกปอด/ตุ่มสุกใส = ต้อง airborne+contact อย่าลดเหลือ contact อย่างเดียว)
- **ลืมล้างมือหลังถอดถุงมือ** — ถุงมือ ≠ แทนการล้างมือ
- **ใส่/ถอด PPE ผิดลำดับ** → ปนเปื้อนตัวเอง
- **เพาะ/ทำ AST เชื้อ BSL-3 (TB/melioidosis) ใน lab BSL-2** — เสี่ยงติดเชื้อ
- **มอง pre-analytical/specimen ว่าไม่ติดเชื้อ** — standard precaution กับทุกตัวอย่าง
- **ใช้ BSC แทน fume hood กับ formalin/xylene** — BSC type A หมุนเวียนอากาศ → ไอเคมีใส่คน (เคมีระเหย default = fume hood; BSC เฉพาะรุ่นที่อนุญาต)
- **spill เคมีใหญ่แล้วราด disinfectant/เก็บเอง** — เคมี ≠ ชีวภาพ → ใหญ่/ระเหย/ไม่รู้จัก = อพยพ+เรียกทีม
- **ทิ้งของเสียเคมีปนกัน/ลงท่อ** — กรด-เบส/oxidizer-ไวไฟ incompatible; formalin/solvent ห้ามลงท่อ

---

## ช่องสำหรับผู้เชี่ยวชาญเติม
> เติมเคสจริง เช่น:
> - *"(MT/IC) เคสที่เกือบเลือก precaution ผิด จับได้เพราะ..."*
> - *"นโยบาย IPC ของ รพ. เรา จุดที่ต่างจาก guideline กลาง คือ..."*

---
*ช่วยคิดการป้องกันการติดเชื้อ/ความปลอดภัยทางชีวภาพเพื่อการศึกษา ไม่ใช่คำสั่งทางการแพทย์ — ต้องทำตามนโยบาย IPC + มาตรฐานความปลอดภัย (กรมควบคุมโรค/สถาบันบำราศนราดูร·ไทย; CDC/HICPAC/ISO 15190/WHO·สากล) + คณะกรรมการ IC ของหน่วยงานจริงเสมอ · ผู้นำไปใช้รับผิดชอบการตัดสินใจที่นำไปใช้จริง · ผู้สร้างไม่รับผิดต่อความเสียหายจากการนำไปใช้*
