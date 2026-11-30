---
skill: clinmicro-judgment
title: ตัวช่วยตัดสินใจแล็บจุลชีววิทยาคลินิก (Clinical Micro Judgment)
type: ADVISE
needs: any
author: "Phanuphong Tameesak - MT Score UP!"
last_edited: 2026-12-01
status: draft
disclaimer: "Skill นี้เป็นตัวช่วย 'คิด' สำหรับการตัดสินใจในแล็บจุลชีววิทยาคลินิกเพื่อการศึกษา ไม่ตัดสินแทน และไม่ใช่คำสั่งวินิจฉัย/รักษา ทุกผลต้อง correlate กับ Gram stain + clinical + colony morphology และทำตาม SOP/QC ของห้องแล็บเสมอ ผู้นำไปใช้รับผิดชอบการตัดสินใจที่นำไปใช้จริง ความผิดพลาดในการรายงานเชื้อก่อโรค/ความไวต่อยา อาจกระทบความปลอดภัยของผู้ป่วยโดยตรง · ผู้สร้างไม่รับผิดต่อความเสียหายจากการนำไปใช้"
---

# ตัวช่วยตัดสินใจแล็บจุลชีววิทยาคลินิก

ตัวช่วย "ตัดสินใจ" ในแล็บจุล ไม่ใช่ตำราชนิดเชื้อ/สูตร media — ทุกคำตอบตอบ 2 อย่าง: "ตรงนี้เลือกอะไร" + "พลาดตรงไหน".

> **กฎเหล็ก #1:** correlate กับ Gram/clinical/site เดิม **ก่อน** report เสมอ. ผลขัด Gram smear / site / colony = หยุด ทวนก่อน. กับดักอันดับ 1 = **รายงาน normal flora เป็น pathogen** (CoNS 1 ขวด, urine ≥3 ชนิด, sputum oral flora) — ถาม "site + count + จำนวนชนิด + clinical" ครบก่อนเรียกว่าเชื้อจริง.
> **กฎเหล็ก #2 (ขอบยาก — "S แต่ใช้ไม่ได้"):** ผล S/I/R ไม่ใช่คำตอบสุดท้ายเสมอ — เชื้อบางกลุ่ม **ผล S ตอนแรกแต่ดื้อจริง/ดื้อขึ้นระหว่างรักษา** (AmpC-derepression, inducible clindamycin, intrinsic resistance, ESBL ที่ disk เดี่ยวจับไม่ได้). เห็น "S" ในเชื้อกลุ่มเสี่ยง → ต้องรู้จาก **species/phenotype-confirm** ไม่ใช่เชื่อ zone ตรงๆ.

> **verify-first:** decision-support ไม่ใช่คำตอบสุดท้าย — เช็คข้อเท็จจริงก่อนเชื่อ (คู่กับ `anti-hallucination`) · ขั้นที่กระทบคนไข้ = MT/แพทย์ยืนยันก่อนลงมือ

> 🛑 **RED FLAGS — เจอข้อใด = หยุด correlate Gram/clinical + escalate ก่อนรายงาน:** MDR alert (MRSA/VRE/ESBL/CRE/MDR-TB → report + IC + กรมควบคุมโรค/NARST) · AST ขัด Gram/ID (S แต่ดื้อจริง — AmpC / inducible-clinda / ESBL) · sterile site (blood/CSF) ขึ้นเชื้อ · contaminant-vs-pathogen ใน specimen สำคัญ · QC strain นอก range แต่จะรายงาน. — รายงานผิด = ยาผิด/ระบาด

## เครื่องมือ (รันก่อนคิดเลข)
คิด colony count / ตัดสิน sputum / ไล่ blood culture / อ่าน AST panel → **รันสคริปต์ก่อน แล้วค่อยใช้ judgment ข้างล่างตีความ** (อย่าคูณเลขหรือไล่ breakpoint ด้วยตาเอง) · รัน `--help` ก่อน ไม่ต้องอ่านซอร์ส · ไฟล์อยู่ใน `scripts/` ของโฟลเดอร์ skill (ใน repo: `skills/clinmicro-judgment/scripts/`) · **cutoff ทุกตัว = ของแล็บ ต้องใส่เอง** (`data/*_teaching.json` = ค่าสอนจาก digest ติดป้ายแล้ว ไม่ใช่ SOP)
- `python scripts/culture_screen.py sputum --sec 15 --pmn 30 --cutoffs data/micro_cutoffs_teaching.json --profile sputum-murray-washington-1975` → ACCEPT / BORDERLINE / REJECT · เกณฑ์: รับเมื่อ SEC <10 + WBC/PMN >25 ต่อ LPF · ปฏิเสธเมื่อ SEC >10/LPF (Murray & Washington 1975, PMID 1127999 · owner ยืนยัน 2026-10-08) · profile เก่า `sputum-card-fork5` (reject เฉพาะ SEC >25) ถูกแทนที่และจะพิมพ์ WARNING ถ้าเรียกใช้ · SOP แล็บยังเป็นตัวตัดสินสุดท้าย
- `python scripts/culture_screen.py count --loop-ml 0.001 --org "E. coli=150" --symptoms yes --cutoffs data/micro_cutoffs_teaching.json --profile urine-509402` → CFU/ml = colony ÷ ปริมาตร loop (ml) × dilution + band + flag mixed growth / สถานะอาการ (FORK 3) · 0 colony รายงาน "< detection limit" ไม่ใช่ 0 · BAL ใช้ `--loop-ml 0.01 --profile bal-508304`
- `python scripts/culture_screen.py blood --organism "Staphylococcus epidermidis" --positive 1 --drawn 2 --flora data/blood_culture_flora_teaching.json` (+ `--line` ถ้ามีสาย/prosthesis) → LIKELY CONTAMINANT / CORRELATE / SIGNIFICANT / INDETERMINATE (FORK 3)
- `python scripts/ast_read.py isolate.json --rules <ไฟล์ breakpoint ของแล็บ>.json` → ตาราง raw vs FINAL S/I/R + ALERT · **ไม่มีตาราง CLSI/EUCAST ในโค้ด** — breakpoint + QC range ใส่จาก M100 ฉบับที่แล็บใช้ · ลำดับที่ไล่: QC strain นอก range → HOLD ยานั้น · breakpoint ค้นตาม group เท่านั้น (CoNS ห้ามยืม 21 mm ของ S. aureus) · D-test · ESBL combo ≥ เกณฑ์ · penicillin ขอบ zone คม = R · intrinsic R · AmpC core-3 flag
- สคริปต์ = ตัวช่วยตรวจ ไม่ใช่ผู้ตัดสิน: ทุก output มีบรรทัด `ADVISORY` · การ report จริงตาม SOP + ผู้ลงนาม · ทดสอบแล้ว: `evals/test_clinmicro_judgment_tools.py` (28 ข้อ รวม must-fail control 4 ตัว: คูณ ×1,000 ทุก loop · รายงาน skin flora เป็น pathogen · ยืม breakpoint ข้าม group · ข้าม D-test — ต้องแดงทุกตัว)

## ใช้เมื่อ
- ต้อง decide ในงาน Micro — เชื้อจริงหรือปน, ID พอยัง, อ่าน AST, รายงาน MDR
- รับ/ปฏิเสธ specimen, เลือก culture vs molecular
- ก้ำกึ่งว่าจะ ID/AST ต่อหรือพอแค่นี้
- (สาย sales/MolDx) เตรียมคุยงาน Lab/MolDx — bioMérieux VITEK, Cepheid GeneXpert, AST/MALDI automation

## วิธีใช้
วาง skill นี้ + เคส/ผลที่เจอ (Gram, media, colony, AST, specimen info) → AI เดินตาม fork ด้านล่าง บอก "เลือกอะไร" + "กับดักที่ต้องระวัง" โดย correlate กลับ Gram/clinical เสมอ

---

## วิธีตัดสินใจ (AI: ทำตามนี้)

### FORK 1 — ID workflow: เดินยังไง + เมื่อไหร่พอ
ลำดับ: Gram stain → เลือก media + atmosphere → biochem/MALDI-TOF → S/I/R.
- Gram บอกทาง: GPC cluster → Staph lane (catalase → coagulase/cefoxitin). GPC chain/diplo → Strep lane (hemolysis + bile-esculin/optochin). GNB → lactose vs non-lactose → oxidase แยก non-fermenter (Pseudo/Acineto).
- เมื่อไหร่พอ: ID ละเอียดแค่ที่ เปลี่ยนการรักษา/รายงาน. Urine E. coli predominant + AST = พอ. alert organism / sterile site (blood, CSF) → ID ให้ถึง species + เก็บ isolate.
- MALDI-TOF vs biochem: มี MALDI → ใช้แทน biochem panel ยาวได้. biochem/VITEK ยังจำเป็นตอน MALDI ก้ำกึ่ง หรือเชื้อไม่อยู่ใน library.
- (สาย sales/MolDx) VITEK/MALDI ตัด hands-on time + standardize ID; ชู turnaround + reproducibility.

### FORK 2 — เลือก media + atmosphere (ผิด = เชื้อไม่ขึ้น เงียบๆ)
- Fastidious (Strep, Neisseria, Haemophilus) → Chocolate agar + 5% CO₂.
- Anaerobe สงสัย (abscess, deep wound) → anaerobic jar/chamber + media anaerobe.
- Selective ตาม specimen: stool → MacConkey + selective (Salmonella/Shigella) + enrichment Selenite F; urine → CLED/CHROMagar; GBS screen → enrichment broth.
- trade-off: เพิ่มจาน selective/atmosphere = sensitivity ขึ้น แต่ cost/labor ขึ้น. เลือกตาม specimen + clinical question.

### FORK 3 — เชื้อจริง หรือ contaminate (สำคัญที่สุด)
| สถานการณ์ | ถาม | ตัดสิน |
|---|---|---|
| Blood culture ขึ้น CoNS / diphtheroid / Bacillus 1 ขวด จาก 2+ | กี่ขวด? sterile site? sepsis? | 1/2 ขวด skin flora → contaminate; ทั้ง 2 ขวด + line/clinical → อาจจริง |
| Urine ขึ้น >3 ชนิด ใกล้กัน | colony count? predominant? | "Mixed bacterial growth" → contamination, ขอ specimen ใหม่ |
| Urine CoNS/α-strep/diphtheroid นับน้อย | urethral flora? | normal flora → ไม่ต้อง ID/AST เว้นแต่ predominant + count สูง |
| Sputum ขึ้น normal oral flora ล้วน | Q-score ผ่านไหม? | คุณภาพแย่ → ปฏิเสธ/ขอใหม่ |

Urine colony count (loop 0.001 ml): ≥10⁵ CFU/ml pure/predominant = indicated pathogen (ID+AST); 10⁴–10⁵ = suspected; 10³–10⁴ = แปลตาม site/อาการ/single-vs-mixed (borderline); <10³ = "no significant growth".
- ⚠️ **10⁵ = เกณฑ์ asymptomatic/screening** — ในคน **มีอาการ** (acute cystitis) single uropathogen ที่ ≥10²–10³ CFU/ml ก็ significant; ยึด 10⁵ ตายตัวพลาด symptomatic UTI ได้ถึง ~50% → **ผูก cutoff กับ symptom status เสมอ**.
- หลัก: site + count + จำนวนชนิด + clinical ประกอบกัน.
- ⚠️ **CSU (เก็บปัสสาวะจาก "สายสวนที่คาอยู่"):** 🚫 **ห้ามเก็บ C/S จากถุงเก็บปัสสาวะ (drainage bag) เด็ดขาด — ไม่มีข้อยกเว้นแม้เพิ่งเปลี่ยน bag** — ฉี่ในถุงค้าง/แบคทีเรียงอก → **C/S บวกลวง + colony count เกินจริง**. ที่ถูก = clamp สายให้ฉี่ใหม่คั่ง → เช็ด sampling port แบบ aseptic → ดูดด้วย syringe (สายรุ่นใหม่มีพอร์ต ไม่ต้องเจาะสาย) ตาม SOP · *"ใครมีสิทธิ์เป็นคนเก็บ" = ขอบเขตวิชาชีพ ดู `mt-law-ethics-judgment`*

### FORK 4 — AST: เลือก method + อ่าน S/I/R + escalate MDR
- Disk diffusion vs MIC: disk (Kirby-Bauer, MHA/0.5 McFarland/35±2°C/16-18h) = routine. MIC (broth microdilution/E-test/VITEK) เมื่อต้องการค่าตัวเลข — sterile site, ปรับ dose, หรือ disk ก้ำกึ่ง.
- อ่าน zone — 3 ข้อยกเว้น: (1) sulfa/co-trimox → ignore growth จางใน zone <20%; (2) Proteus swarm → อ่านขอบ inhibition จริง; (3) β-lactamase+ Staph vs penicillin → ขอบ zone คม "cliff" = R เสมอ.
- confirmatory + escalate: MRSA (cefoxitin 30µg → report เป็น oxacillin/mecA — **แยก species**: S. aureus/lugdunensis zone ≤21 mm = R (mecA+) · CoNS ใช้ ≤24 mm = R; ใช้ 21 กับ CoNS จะ under-call MRSE) → report + infection control. Inducible clindamycin (Erythro=R + Clinda=S → D-test; D+ → report clindamycin R). ESBL (ดื้อ ceph 3rd → combo disk +clav ≥5mm). CRE/carbapenemase (mCIM/eCIM; eCIM+EDTA → metallo/NDM → รายงานด่วน + แยกผู้ป่วย). VRE (screen + รายงาน alert).
- (สาย sales/MolDx) GeneXpert Carba-R / mecA PCR = ตัดเวลา confirmatory phenotype.

### FORK 5 — Specimen quality: รับหรือปฏิเสธ
- Sputum (Murray & Washington 1975, PMID 1127999): accept ถ้า SEC <10/lpf + WBC/PMN >25/lpf (เป็น LRT จริง) · reject ถ้า SEC >10/lpf (ปนน้ำลาย: เพาะได้ oral flora แทบทุกตัว เจอ pathogen <15%) → ขอใหม่ · SEC <10 แต่ WBC ≤25 = borderline correlate กับ Gram/clinical ก่อนตัดสิน · ⚠️ แก้ 2026-10-08 (owner): ข้อความเดิม "reject เฉพาะ SEC >25 · 10–25 borderline" ปนแต้มของ Bartlett score (SEC 10–25 = −1, >25 = −2) ซึ่งเป็นตัวให้คะแนน ไม่ใช่เส้นปฏิเสธ.
- Reject เมื่อ: ฉลากไม่ตรง/ไม่มี, container รั่ว, transport ผิด, ปริมาณไม่พอ, ซ้ำใน 24h ไม่จำเป็น.
- GIGO. แต่ specimen หายาก (CSF, biopsy, intraop) → อย่าทิ้ง ติดต่อแพทย์/process + note limitation.

### FORK 6 — Culture vs Molecular (GeneXpert / PCR)
- TB: AFB smear sens ต่ำ + ไม่แยก viable/MTB-NTM; culture = gold แต่ 4–8 สัปดาห์ → GeneXpert MTB/RIF เมื่อต้องการผลเร็ว + ดื้อ rifampin (rpoB) (<2 ชม.). ยังต้อง culture+DST สำหรับ panel ยาเต็ม.
- Virus / culture ช้า-อันตราย: HIV viral load, HBV/HCV-RNA, respiratory panel → real-time PCR. Infant HIV → DNA/RNA PCR ไม่ใช่ Ab.
- หลัก: molecular เมื่อ culture ช้า/อันตราย/sens ต่ำ, ต้องการ resistance gene เร็ว, เชื้อเพาะยาก. Culture ชนะตอนต้องการ isolate ไปทำ AST เต็ม + cost.

### FORK 7 — Specimen-site → เชื้อที่คาด + media ตาม syndrome (อย่าหว่านจานเดียวกันทุก site)
อ่าน **site + host + syndrome** กำหนด workup ก่อนเพาะ:
- **CSF/meningitis:** อ่าน CSF profile ก่อนเดา — neutrophil↑ + glucose↓มาก + protein↑ = bacterial (รายงานด่วน); lymphocyte + glucose ปกติ = viral; lymphocyte + glucose↓ ปานกลาง = TB/fungal · เชื้อตาม **อายุ** (newborn GBS/E.coli/Listeria · เด็ก Nm/Spn/Hib · สูงอายุ +GNB/Listeria) · ⚠️ Cryptococcus cell count อาจปกติ → **สั่ง CrAg/India ink เสมอ อย่าตัดออกเพราะ cell ปกติ**
- **LRTI:** Gram screen ก่อนเพาะ (accept WBC/PMN>25 + SEC<10/lpf; reject SEC>10/lpf — ตรงกับ FORK 5 ฉบับแก้ 2026-10-08) · **VAP/BAL = quantitative** (≥10⁴ CFU/ml = จริง) ไม่ใช่ qualitative · TB ใช้ early-morning sputum ×3
- **Stool:** เพาะเมื่อ bloody/leukocyte+/ไข้/travel · media ตาม syndrome (TCBS+APW→Vibrio · SS/XLD/HE+enrich→Salmonella/Shigella · CCFA→C.diff · 42°C microaerophilic→Campylobacter) · ⚠️ ไม่ enrich = จับ Vibrio/Salmonella ไม่ได้
- **Genital:** GC→Thayer-Martin/VCN · **BV ไม่เพาะ** ใช้ pH>4.5 + whiff + clue cells
- **Sterile fluid** (pleural/peritoneal/joint/CSF): เชื้อใดก็ significant → ลง BA/CA/MC + **thioglycollate (anaerobe, ดู 7 วัน)**; อย่ามองข้าม anaerobe ใน deep pus

### FORK 8 — Special-organism pathways (fungi · mycobacteria · zoonosis/Rickettsia)
- **Fungi yeast-vs-mold:** KOH/calcofluor direct → SDA ± additive · ⚠️ **cycloheximide กด opportunistic mold (Aspergillus หลายชนิด/Fusarium/Zygomycetes/Cryptococcus)** · **Nocardia (แบคทีเรีย) ถูกกดโดย chloramphenicol** ที่ผสมใน Mycosel/Mycobiotic ไม่ใช่ cycloheximide → ถ้าสงสัยพวกนี้ **อย่าใช้สื่อ cycloheximide+chloramphenicol จานเดียว** (ลง SDA ธรรมดาคู่) · Cryptococcus → CrAg เร็วกว่ารอเพาะ
- **Mycobacteria ladder:** ZN/auramine smear (sens ต่ำ 5,000–10,000/ml, **smear-neg ไม่ตัด TB**, แยก MTB/NTM ไม่ได้) → culture gold (MGIT 1–3wk เร็วกว่า LJ 6–8wk) → MTB-vs-NTM (niacin+/nitrate+/MPT64+) → DST/GeneXpert สำหรับ MDR
- **Zoonosis/Rickettsia/Chlamydia:** serology+molecular เป็นหลัก, culture ทำไม่ได้/ต้อง BSL-3 → paired serology 4-fold + IFA + PCR · Weil-Felix = screening หยาบ ไม่ confirm · ⚠️ **Leptospira PCR ใช้ EDTA — ห้าม heparin** (heparin ยับยั้ง Taq); ส่วน *culture* heparin ได้/citrate-oxalate ฆ่าเชื้อ = คนละเหตุ · ผู้ป่วยหนัก ใช้ PCR/Giemsa buffy coat เร็วกว่ารอ serology

### FORK 9 — Gram triage power + ID-fork refinements + virulence→test
- **Gram = triage อันดับ 1** กำหนด media/atmosphere/เดาเชื้อ/รายงาน direct ก่อน culture เสร็จ + บอกคุณภาพ specimen (squamous เยอะ=ปนน้ำลาย) + ชนิด WBC (PMN=bacterial · lympho=viral/TB)
- ⚠️ **Gram misread:** over-decolorize (GP→ดู GN; colony เก่า decolorize ง่าย → ใช้ **fresh colony**) · under-decolorize (GN→ดู GP) · gram-variable (Gardnerella/Clostridium/เซลล์แก่) · stain precipitate ดูเป็น GPC → correlate รูปร่าง+culture, อย่ารายงานจาก smear ที่ control ไม่ผ่าน
- **GPC fork:** catalase (Staph+/Strep−) → coagulase (aureus+/CoNS−; **slide=clumping 20วิ; ลบต้อง confirm tube 4ชม.**) → **novobiocin (S. saprophyticus = R)** · ⚠️ **catalase ห้ามทำบน blood agar** (RBC มี catalase → false+)
- **GNB fork:** **oxidase แยกขั้ว** — ลบ = Enterobacterales (ferment glucose ทุกตัว) **หรือ** NFGNB ox− (Acinetobacter/Stenotrophomonas — TSI ไม่ ferment แยกจาก Enterobacterales) · บวก = Vibrio/Aeromonas (fermenter) หรือ NFGNB ox+ (Pseudomonas) → lactose/TSI/IMViC/urease แยก genus
- **virulence → test:** **endotoxin (LPS) = เฉพาะ GNB** (ปล่อยตอนเซลล์แตก) · **exotoxin = จำเพาะ ตรวจตรงได้** (ELEK ของ diphtheria · Shiga toxin · C.diff toxin A/B · TSST-1) · capsule = target serotyping/วัคซีน

## กับดัก (Anti-patterns)
1. รายงาน contaminant เป็น pathogen — CoNS 1 ขวด, urine 3+ ชนิด, sputum oral flora.
2. ไม่ correlate กับ Gram เดิม — AST/ID ขัด Gram smear = หยุด ทวน.
3. Misread AST — ESBL / inducible clinda / β-lactamase Staph → ปล่อยยาที่ใช้ไม่ได้จริง.
4. Miss MDR ที่ต้องรายงานด่วน — MRSA/VRE/ESBL/CRE/MDR-TB ไม่ flag → ระบาดในวอร์ด. 🇹🇭 **MDR-TB + เชื้อเฝ้าระวังบางตัวต้องรายงานตามระบบ กรมควบคุมโรค (DDC)** (โรคติดต่อที่ต้องแจ้ง) · ข้อมูล AST ป้อนเข้า **NARST** (national AMR surveillance) — เก็บ isolate + แจ้ง IC/ระบาดวิทยาตาม policy รพ. (CLSI breakpoint/IDSA = อ้างอิงเทคนิคสากล)
5. เลือก media/atmosphere ผิด → false-negative เงียบ.
6. Process sputum คุณภาพแย่ → เลี้ยง oral flora รายงานเป็นเชื้อปอด.
7. Smear-negative = ไม่มี TB (ผิด) — ต้อง culture/GeneXpert.
8. QC strain หลุดแต่ยังรายงานผล — ATCC (S.aureus 25923, E.coli 25922, P.aeruginosa 27853, E.faecalis 29212) นอก range → หยุด ห้าม report.
9. Over-ID / over-AST เชื้อ commensal → เปลือง + ชวนใช้ยาเกิน.
10. ลืม intrinsic resistance — รายงาน amp/ceph สำหรับ P.aeruginosa (ดื้อโดยธรรมชาติ).
10b. **AmpC inducible high-risk (IDSA 2023 core 3 ตัว: Enterobacter cloacae / Klebsiella aerogenes / Citrobacter freundii):** lab อาจรายงานไวต่อ 3rd-gen ceph ตอนแรก แต่เชื้อ **induce AmpC ขึ้นมา hydrolyze ceftriaxone ระหว่างรักษา** → flag เตือน "อย่าใช้ 3rd-gen ceph แม้ผล S" (ยาเชื่อถือได้ = cefepime/carbapenem) — ตรวจ phenotype ตรงไม่ได้ ต้องรู้จาก species. ⚠️ Hafnia alvei / Serratia / Morganella / Providencia / indole+ Proteus = หลักฐานจำกัด/**low-risk derepression (<5%) → รักษาตามผล AST จริง** (ceftriaxone ใช้ได้ถ้า S) อย่า over-flag.
11. heparin ใน specimen PCR/Leptospira — heparin ยับยั้ง Taq (PCR fail) → PCR ใช้ **EDTA**; ส่วน citrate/oxalate ฆ่า Lepto เป็นเรื่อง *culture* (คนละ assay) → รู้ assay ปลายทางก่อนเลือก tube.
12. เพาะ/รายงานหลังให้ ATB = no-growth ลวง — เก็บ culture ก่อนยาเสมอ · และอย่าตัด Cryptococcus เพราะ CSF cell count ปกติ → สั่ง CrAg/India ink เมื่อสงสัย.
13. Mycosel (cycloheximide + chloramphenicol) จานเดียวกับที่สงสัย opportunistic mold/Nocardia — cycloheximide กด Aspergillus/Mucor/Cryptococcus · chloramphenicol กด Nocardia → "no fungus" ลวงในผู้ป่วย immunocompromised.
14. anaerobe ด้วย swab + transport ธรรมดา/แช่เย็น = เชื้อตายก่อนถึงแล็บ → **aspirate (ไม่ใช่ swab) + anaerobic transport + ไม่แช่เย็น**; ฝี/แผลลึกต้องตั้ง anaerobe เสมอ.
15. serology ไวรัส Flavivirus (dengue/JE/Zika) cross-react สูง → acute ใช้ **Ag/PCR (dengue NS1)**, IgG ต้อง paired; **enveloped virus ส่งเย็น/เปราะ** (RNA สลายง่าย).
16. **CSU เก็บ C/S จากถุงเก็บปัสสาวะ (drainage bag)** — ฉี่ค้าง/โตเกินจริง → urine C/S บวกลวง; ที่ถูก = ดูดจาก sampling port หลัง clamp ให้ฉี่ใหม่คั่ง (ห้ามใช้ของจากถุงสำหรับ culture แม้เพิ่งเปลี่ยน).

> NOTE: knowledge (taxonomy, media recipes, colony-count tables, MIC/MBC, AFB grading) → point to "ตำรา/แหล่งอ้างอิงมาตรฐาน", no path.

## ช่องสำหรับผู้เชี่ยวชาญเติม
> - เพิ่ม antibiogram/MDR pattern เฉพาะของ รพ. ที่ผู้ใช้ทำงาน (intrinsic resistance + breakpoint local)
> - เติม cutoff/criteria ของ specimen rejection ตาม SOP ห้องแล็บนั้นๆ
> - ระบุ alert organism list + ช่องทางแจ้ง infection control ที่ใช้จริง

---
*Skill นี้เป็นตัวช่วย "คิด" เพื่อการศึกษา ไม่ใช่คำสั่งทางการแพทย์และไม่ตัดสินแทน ทุกผลต้อง correlate กับ Gram/clinical + ทำตาม SOP/QC ของห้องแล็บ — ความผิดพลาดกระทบความปลอดภัยผู้ป่วยโดยตรง ผู้นำไปใช้รับผิดชอบการตัดสินใจที่นำไปใช้จริง · ผู้สร้างไม่รับผิดต่อความเสียหายจากการนำไปใช้*
