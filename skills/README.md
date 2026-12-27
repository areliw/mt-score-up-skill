# Skills — คลังวิจารณญาณ MT

ให้ AI เริ่มจาก [SKILL.md](../SKILL.md) แล้วเลือกอ่านจาก [ดัชนีสกิล](./INDEX.md) หรือคัดลอกเฉพาะบทที่ต้องการไปวางในแชต

> skill พวกนี้ไม่ได้เพิ่ม "ความรู้" ให้ AI (ตำรามีหมดแล้ว) — มันให้ **"เลือกอะไรเมื่อไหร่ + กับดักที่มือใหม่ไม่รู้"** ซึ่งเป็นส่วนที่ AI ทั่วไปทำพลาดบ่อย

[เริ่มจากสามโจทย์ตัวอย่าง](../prompts/start-here.md) เพื่อฝึกตรวจคำตอบของ AI เรื่องงานซ้ำ การส่งต่องาน และสิทธิ์เผยแพร่

## อ่านหัวไฟล์ก่อนใช้
แต่ละ skill มี frontmatter บอก:
- **type** — `ADVISE` (ให้คำแนะนำ) · `DO` (ต้องรันจริง เช่นคำนวณ) · `CALIBRATION` (ปรับวิธีทำงานของ AI)
- **needs** — `any` (AI ตัวไหนก็ได้) · `code-interpreter` (ต้องรัน Python ได้) · `persistent-memory` (ต้องจำข้ามวันได้)

---

## รายการ

### 🩸 งานแล็บ (Lab bench)
- **bloodbank-judgment** — ตัดสินใจหน้างานธนาคารเลือด **ฝั่งผู้รับ** (CLERICAL ก่อน · ABO discrepancy 8 เคส · antibody ID · crossmatch IS/AHG/electronic · เมื่อไหร่ irradiate · transfusion reaction) — patient-safety สูงสุด
- **blood-donor-component-judgment** — ฝั่ง **ผู้บริจาค/ผลิต/QC** (ไม่ใช่ฝั่งผู้รับ = `bloodbank`): donor eligibility (defer ปกป้อง 2 ทาง · เลขเกณฑ์ verify SOP) · whole blood vs apheresis + citrate/ECV · donor reaction (vasovagal/delayed faint) · component prep timing (FFP vs FP24 · platelet ห้ามแช่เย็น) · component QC (fail=สงสัยทั้ง batch) · storage/รับ unit คืน · TTI reactive→confirm ก่อนแจ้ง donor (window period) · post-donation/look-back/recall — คู่ donor-side ของ `bloodbank-judgment`
- **hematology-judgment** — อ่าน CBC/smear/coag (review smear เมื่อไหร่ · anemia ตาม MCV · blast=urgent · thal vs IDA · PT/aPTT + mixing test · platelet จริงหรือ pseudo)
- **clinchem-judgment** — accept/reject QC run (Westgard) · interference HIL กระทบ analyte ไหน · critical value · recalibrate vs troubleshoot · dilute/repeat/report · **เครื่องหลักล่ม/โหลดถล่ม → triage STAT + backup/ส่งต่อ** (operational continuity)
- **chemistry-interpretation-judgment** — แปลผล organ-system (ค่าออกมาแล้วแปลว่าอะไร): tumor marker ใช้/ไม่ใช้ · renal (eGFR/cystatin/Jaffe) · LFT pattern (AST:ALT, DB/TB) · cardiac timing (troponin/CK-MB) · acid-base + anion gap · interference (HIL/paraprotein/drug) — *MT ไม่วินิจฉัย*
- **clinmicro-judgment** — เชื้อจริง vs contaminate · ID workflow + เมื่อไหร่พอ · อ่าน AST (ESBL/MRSA/inducible-clinda/CRE) · เลือก media/atmosphere · culture vs molecular
- **applied-microbiology-judgment** — จุลชีววิทยาประยุกต์ (อาหาร/อุตสาหกรรม/สิ่งแวดล้อม คนละเลน clinical): ถนอมอาหาร · food pathogen screen≠confirm · culture-dependent vs metagenomics vs polyphasic · bioremediation · probiotic/prebiotic/FMT
- **immunoassay-judgment** — เลือก format (sandwich/competitive/CLIA/lateral flow) · อ่าน HBV/HIV/syphilis/ANA panel · prozone/hook/window/confirm
- **molecular-judgment** — เลือก method detect variant (RFLP/ASO/HRM/Sanger/NGS) · real-time chemistry · แปล Ct/melt valid-invalid · กัน contamination/false-neg · HLA typing · pharmacogenomics
- **pathology-judgment** — อ่าน pattern: benign/malignant (5 แกน) · cell injury reversible/irreversible · necrosis type · acute/chronic อักเสบ · grading/staging · dysplasia→cancer (basement membrane) · granuloma/hypersensitivity
- **histotech-cytology-judgment** — งาน histo/cyto ระดับ *process* (ไม่ใช่อ่านผล — MT ไม่วินิจฉัย): specimen adequacy (flag/แนะนำ recollect) · fixation/cold-ischemia/decalc กระทบ IHC-molecular (ER/PR/HER2) ทำซ้ำบนเนื้อเดิมไม่ได้ · air-dried vs wet-fixed ให้ตรง stain · artifact vs ของจริง (re-cut/re-stain) · control fail = invalid ≠ negative — คู่ process ของ `pathology-judgment`
- **parasitology-judgment** — เลือก concentration/stain ตามเป้า · malaria thick vs thin + ตรวจซ้ำ · single-stool false-neg · artifact vs parasite
- **toxicology-judgment** — screen vs confirm · antidote tree (OP/carbamate/paraquat/โลหะ) · chelator คู่โลหะ · RBC-AChE vs plasma ChE · TDM timing · chain of custody
- **clinical-correlation-judgment** — อ่านผลแล็บข้ามแขนง (hema+chem+micro+immuno+BB) → ร้อยเป็นภาพเดียว ตั้ง DDx/ชี้ทางให้แพทย์ (pivotal value → DDx → rule-out → cause-effect chain) · *MT ไม่วินิจฉัย*
- **pharmacology-judgment** — ยาเบื้องต้นมุม MT: ADME (ตับ/ไตเสื่อม→พิษ) · แพ้ยา vs ผลข้างเคียง (SJS/TEN) · ยาตีกัน (ยา-ยา/อาหาร/โรค) · ใช้ยาถูก (ห้ามบด EC/SR) · TDM (peak/trough) · anticoag↔coag · pharmacogenomics — *MT ไม่สั่งจ่ายยา*
- **infection-control-judgment** — ป้องกันการติดเชื้อ/biosafety **+ chemical/occupational safety**: hand hygiene (alcohol vs สบู่ C.diff spore) · N95 vs surgical · transmission precaution (contact/droplet/airborne) · ห้องความดันลบ/บวก · post-exposure · BSL · **สารเคมี (formalin/xylene → fume hood ไม่ใช่ BSC) · spill/ของเสียเคมี**
- **urinalysis-judgment** — โค้ชยูริน + body-fluid microscopy: ให้ strip ↔ micro ↔ clinical ตรงกัน — เน้น ตัดสินว่า cast/crystal/cell อันไหนสำคัญ + กับดัก strip false +/− ไม่ใช่ท่องตารางสี
- **preanalytical-judgment** — ด่าน pre-analytical/phlebotomy: ลำดับเจาะ · เลือกหลอด · ระบุตัวผู้ป่วย · ขนส่ง/เก็บรักษา ให้ตัวอย่างเชื่อได้ก่อนถึงเครื่อง — เน้น จุดที่พลาดแล้วผลเพี้ยนเงียบ
- **result-release-judgment** — ด่าน post-analytical/ปล่อยผล: delta-check เด้ง→แยกเปลี่ยนจริง/artifact/สลับตัวอย่าง · autoverify stop-rule · critical value (read-back+log+escalate) · corrected/amended report — เน้น ด่านสุดท้ายที่ผิดแล้วถึงคนไข้ตรงๆ
- **poct-judgment** — โค้ช POCT: ทำให้ "แล็บนอกแล็บ" เชื่อได้เท่าแล็บกลาง — QC/connectivity/ผู้ใช้นอกสายแล็บ · เมื่อไหร่ต้อง confirm แล็บกลาง
- **flow-cytometry-judgment** — โค้ช flow cytometry: gate ให้ถูก · อ่าน pattern · correlate clinical — เน้น กับดัก compensation/artifact + เมื่อไหร่ผลเชื่อไม่ได้

### 🔬 งานวิจัย / สถิติ (R2R)
- **r2r-research-proposal** — ปั้นโจทย์วิจัยจากปัญหา → คำถาม → objective + เช็คคู่ objective↔method
- **research-design-judgment** — เลือก study design (descriptive/analytic · cross-sectional/case-control/cohort/RCT) + ชนิดตัวแปร + bias/confounder + gate IRB/ethics
- **research-section-drafting** — ร่างแต่ละส่วนของงานวิจัยจากไอเดีย (ว.19 5 ส่วน / thesis 5 บท / IMRaD) + ด่านกัน AI แต่งผล/อ้างอิง (fabrication firewall)
- **manuscript-judgment** — เขียน proposal/manuscript (IMRaD) ให้ผ่าน reviewer + เกณฑ์ accept/reject + objective=results=conclusion
- **critical-appraisal-judgment** — อ่าน/ประเมินเปเปอร์คนอื่น + lit review: สกัด method/finding · diagnostic-accuracy (sens/spec/PPV vs gold standard) · หา research gap=contribution · เลือก method spine · จับ limitation-to-beat
- **choose-stat-test** — decision tree เลือก statistical test จาก 3 คำถาม (เป้าหมาย × ชนิด outcome × กี่กลุ่ม)
- **sample-size-power** — หาขนาดตัวอย่าง N ด้วย power analysis + สูตร + ตัวอย่างมีเลข
- **r2r-stats** — ผู้ช่วยรัน/แปลผลสถิติ R2R + กับดัก lab (method comparison ≠ validation ฯลฯ) `needs: code-interpreter`
- **literature-review-judgment** — วาง กระบวนการ รีวิวเปเปอร์ "ทั้งกอง" ให้ครบและทำซ้ำได้ — ตั้งคำถาม → ค้น → คัด → สังเคราะห์ → หา gap ไม่ใช่ค้นคำเดียวแล้วเขียนเลย
- **deep-research** — ค้นเรื่องอะไรก็ได้ให้ลึกและเชื่อได้ (โรค วิธี เครื่องมือ ตัดสินใจซื้อ/อาชีพ) — เน้น แตกคำถาม → ค้นหลายมุม → cross-check → cite ไม่ใช่เชื่อผลแรกที่เจอ …
- **pubmed-search-judgment** — วาง query ให้ "เจอครบแต่ไม่จม" บน pubmed.ncbi.nlm.nih.gov — เน้น ตัดสินใจว่าจะค้นยังไง + คัดผลยังไง ไม่ใช่ท่องคำสั่งหรือเชื่อสรุปจาก AI ดิบๆ
- **source-credibility-judgment** — ตัดสินว่า "แหล่ง/คนที่พูดอันนี้" เชื่อได้แค่ไหน ก่อนจะเอาไปอ้าง/ตัดสินใจ — ดูที่ สัญญาณความน่าเชื่อ (ใครพูด · ผ่านการตรวจระดับไหน · มีผลประโยชน์ทับซ้อ…
- **method-validation-stats** — สถิติเฉพาะงาน MT ที่ research-stats ทั่วไปไม่ครอบ: method comparison (Bland-Altman/Deming) · reference interval · diagnostic accuracy (sens/spec/LR) — เน้น เลือกสถิติให้ตรงคำถาม validate ไม่ใช่รัน p-value ลอยๆ

### 🤖 ใช้ AI อย่างคม / ปลอดภัย
- **ai-assistant-calibration** — ปรับ "นิสัยการตอบ" ของ AI ให้คม ตรงสไตล์คุณ `CALIBRATION`
- **ai-agent-team** — ใช้เมื่อมีงานตรวจแยกฝ่ายหรือสิทธิ์ปิดงานต่างกัน `CALIBRATION`
- **self-improving-agent** — ให้ agent จดบทเรียนจากความผิดพลาด เก่งขึ้นข้ามวัน `needs: persistent-memory`
- **ab-test-judgment** — วัด prompt/skill ดีขึ้นจริงไหม ไม่ไล่จับ noise: control + delta-of-deltas · noise floor · weak vs frontier answerer · เมื่อไหร่ตัดสินด้วย review แทนเลข
- **what-skill-do-i-need** — วินิจฉัยว่าคุณต้องการอะไรจริงๆ (skill? tool? ลงมือ? คนจริง?)
- **offload-to-automation** — งานที่ต้องเป๊ะ (เลข/จัดเวร) โยนให้ code AI เป็นคนคุม+ตรวจ `CALIBRATION`
- **anti-hallucination** — กัน + จับ AI มั่วข้อเท็จจริง/ตัวเลข/citation (สำคัญสายแพทย์) `CALIBRATION`
- **progress-tracker** — เปิดเมื่อขอแผงหรือต้องตามงานหลายขั้นข้ามรอบ ข้ามแผงเมื่อสถานะไม่เปลี่ยน `CALIBRATION`
- **prompt-optimizer** — วินิจฉัยว่า prompt ของคุณ "พัง" ตรงไหน แล้วซ่อมให้ AI ตอบตรงเป้า — เน้น แก้สาเหตุที่ใช่ก่อน ไม่ใช่เติมคำสั่งมั่วจนยาวเฟื้อ
- **verification-panel** — ก่อนเชื่อคำตอบสำคัญ ให้ AI ตั้ง "คณะตรวจ 3 มุม" ที่พยายาม หักล้างตัวเอง ไม่ใช่ปรบมือให้ตัวเอง — เน้น เจอจุดพังก่อนส่ง ไม่ใช่ส่งไปแล้วค่อยรู้ว่าพลาด
- **token-budget-judgment** — AI จำได้แค่ "หน้าต่างความจำ" จำกัด — ใส่เกินมันจะลืมต้นแชต/มั่ว/ช้า; สกิลนี้สอนว่าเมื่อไหร่ควรแตกงาน สรุปย่อ หรือเริ่มแชตใหม่ ไม่ใช่ท่องตัวเลข token เ…
- **write-a-skill** — เปลี่ยน "ของในหัวคุณ" — เลือกอะไรเมื่อไหร่ + กับดักที่มือใหม่พลาด — ให้เป็นไฟล์ skill ที่ MT คนอื่นวางในแชต AI แล้วใช้ได้จริง

### 💬 สื่อสาร
- **polite-but-clear** — ปรับข้อความห้วน/แรง → สุภาพ แต่ยังได้ใจความ (ปฏิเสธ/ตักเตือน/แย้งหัวหน้า)
- **explain-simply** — อธิบายเรื่องยากแบบเด็ก ป.3 — ง่ายแต่ห้ามผิด (โดยเฉพาะเรื่องแพทย์)
- **content-creator-judgment** — เลือกหัวข้อคอนเทนต์ให้ความรู้ (มี hook ไหม/จับเทรนด์ตอนไหน) + ไม่ทำให้เพจตาย
- **content-creator-copyright** — เส้นลิขสิทธิ์คอนเทนต์ให้ความรู้: เพลง (คลังแพลตฟอร์ม/CC flavor) · อินโฟกราฟิก (redraw ไม่ลอกดีไซน์) · Content ID claim vs strike · **เครดิต≠อนุญาต · ปลอดภัยแพลตฟอร์มเดียว≠ทุกที่** · PII เคสคนไข้ (de-identified ยังเดาตัวได้)
- **photography-judgment** — ถ่ายภาพ/วิดีโอ + photomicrography: exposure triangle · DOF เพื่อสื่อความหมาย · composition · WB/metering · ถ่ายสไลด์/colony/gel ให้คม-สีตรง · video grammar
- **humanize-ai-writing** — เกลางานที่ AI ร่างให้อ่านเหมือน คนเขียนจริง — ตัด "สัญญาณ AI" ที่อ่านแล้วรู้ทันที โดย คงข้อเท็จจริงและศัพท์เทคนิคให้ครบ ไม่ใช่ขัดให้ลื่นจนเนื้อเพี้ยน
- **writing-judgment** — ช่วยตัดสินว่างานเขียนยาวชิ้นนี้ควร วางโครงแบบไหน + วางน้ำเสียงยังไง ให้ตรงจุดประสงค์และคนอ่าน — ไม่ใช่สั่ง AI เขียนรวดเดียวแล้วได้ของจืดๆ เหมือนกันทุก…
- **report-up-judgment** — แปลงเรื่องเทคนิคในแล็บ → สารที่หัวหน้าแล็บ/ผอ.รพ./ฝ่ายบริหาร/คณะกรรมการ "อ่านปุ๊บรู้ปั๊บ" ว่ากระทบอะไรและต้องตัดสินใจอะไร — โดยไม่บิดข้อเท็จจริง
- **interprofessional-communication-judgment** — ทวนช่วงส่งงานข้ามเวรในแบบฝึกเอกสาร · คุยกับสหวิชาชีพแนวราบด้วย "ภาษาเขา": หมอ=ผลกระทบต่อคนไข้ (ไม่ใช่ภาษา vendor/แล็บ) · พยาบาล=ผูกการ manage คนไข้ + สร้างสัมพันธ์ · ห้องยา/TDM/PGx=ภาษายา + **golden-period** (เจอปัญหารีบแจ้งตามสาย เร็ว>ครบ ก่อนพ้นหน้าต่างที่ยังแก้ง่าย) — คู่แนวราบของ report-up
- **receiving-review-judgment** — รับ feedback (code review/รีวิวเปเปอร์/หัวหน้าติ/codex-CI) ให้เป็น: triage **take/drop/push-back** · เมื่อไหร่แย้ง (ไม่ caved/ไม่ ego) + disagree-and-commit **ยกเว้น correctness/security/legal** · อ่าน nit ที่ชี้ root · feedback จาก AI = **verify ก่อน apply** ไม่เชื่อดิบ
- **interactive-course** — เปลี่ยน AI จาก "เครื่องเทเนื้อหายาว" → ติวเตอร์ที่พาเดินทีละขั้น — อธิบายสั้น → หยุดถามเช็ค → ปรับระดับตามคำตอบ ไม่ใช่ lecture รวดเดียวจบ

### 🧭 ชีวิต / อาชีพ
- **ikigai-finder** — หา ikigai แบบไม่หลอกตัวเอง → จบที่ "1 การทดลอง" ไม่ใช่ลาออกตามฝัน
- **self-development-coach** — โค้ชพัฒนาตัวเองแบบตรงไปตรงมา ไม่ปลอบใจลอยๆ
- **know-yourself** — สัมภาษณ์ตัวเองให้ลึก → master profile ก้อนเดียวที่ slice ไปใช้ได้ (resume/LinkedIn/เตรียมสัมภาษณ์/เปลี่ยนสาย/ป้อน AI ให้รู้จักเรา)
- **mt-career-judgment** — เส้นทางอาชีพ MT (bench→industry/commercial/AI): แผนที่สาย · ladder ฝั่งขาย+โครงรายได้ · skill gap (KOL/English/commercial-craft) · T-shaped Data&AI 3 ระดับ · เป็นเจ้าของแล็บ · diversify สายแล็บข้างเคียง (อาหาร/QC) — จำเพาะที่ method + กัน gatekeeping
- **professional-voice-exit-judgment** — ไม่เห็นด้วยกับมติสภา/นโยบายหน่วยงาน/เปลี่ยนมาตรฐาน-ชื่อปริญญา → เลือก voice/exit/loyalty (อ่านช่องรับฟัง+ทางเลือกจริง ไม่ใช่ reflex ต้นทุน) · ส่ง voice ให้เป็นสัญญาณไม่ใช่โจมตี · (ผู้บริหาร) อ่านเสียงบ่น + lazy-monopoly · governance: ใครตัดสิน vs ใครแบกผล
- **lab-clinic-business-judgment** — เปิด/บริหารคลินิกแล็บ MT เอง: เลือกโมเดล (premium-longevity vs volume-รัฐ vs hybrid) · moat จริง (วิชาชีพ+จดทะเบียน+LIS-HIS ไม่ใช่เครื่อง) · ปิด business-gap ที่ MT ขาด · เข้าระบบรายได้รัฐเมื่อไหร่ · อ่านใจ buyer (สาย sales) · หา unit economics ก่อนลงเงิน
- **digital-judgment** — privacy/PDPA/de-identify/security/ลิขสิทธิ์/ลงทุนออนไลน์ — ตัดสินใจปลอดภัย ไม่โดนหลอก
- **finance-judgment** — การเงิน/ลงทุน/ธุรกิจ (บันไดเงิน · asset ตาม horizon · อ่านงบ/CFO · valuation · หนี้ดี-เลว · go/pivot · จับ scam · เลนส์ econ: opportunity cost/elasticity/real-vs-nominal)
- **financial-statement-judgment** — อ่านงบ 5 ฉบับ + ลำดับอ่าน (audit→CFO→ฐานันดรกำไร→งบดุล→หมายเหตุ) + คุณภาพกำไร + จับ window-dressing (OCI recycling/ตีราคา/FIFO/cookie-jar/งบรวม)
- **mt-law-ethics-judgment** — กฎหมาย/จรรยาบรรณวิชาชีพ MT: ใบอนุญาต+CMTE · ขอบเขตวิชาชีพ (ทำได้/ต้องมีแพทย์/ทำไม่ได้) · ความลับ+PDPA · กฎหมายเครื่องมือแพทย์ (ขาย IVD) · คิดก่อนโพสต์
- **mt-exam-strategy-judgment** — กลยุทธ์ทำข้อสอบใบประกอบฯ MT: blueprint+บริหารเวลา (ทุ่ม 3 สาขาใหญ่ + เก็บ recall/QC ก่อน) · จับ distractor (สลับคู่/ครบ-keyword/ยกเว้น) · study ROI · ชี้สกิลรายสาขา
- **grill-my-plan** — เปลี่ยน AI จาก "ผู้เออออ" เป็น ผู้ซักค้าน ที่พยายามหาจุดอ่อนของแผน ถามทีละกิ่งจนคุณตกผลึก — ใช้ ก่อน ตัดสินใจที่แก้ยาก/แพง/กระทบยาว
- **pomodoro-focus** — จัด sprint โฟกัสเป็นรอบสั้นๆ สลับพัก ให้ทำงานสมอง (อ่านสอบ/thesis/งานเอกสาร) ได้จริงทั้งที่พลังงานเหลือน้อยหลังเวร — เน้น เลือกความยาวรอบให้ตรงชนิดงาน…
- **time-blocking** — วางทุกชั่วโมงที่ตื่นให้มี "หมวด" — เอาเวรที่ fix แล้วเป็นโครง แล้วจัดชั่วโมงว่างด้วยความตั้งใจ ไม่ใช่ปล่อยให้อารมณ์เลือก

### 💼 บริหารแล็บ / ขาย IVD
- **lab-management-judgment** — บริหารแล็บ: accreditation (ISO 15189/LA/HA) · QC strategy (sigma metric/IQCP) · งบ (เครื่อง=ลงทุน vs น้ำยา=ดำเนินงาน) · verification vs validation · inventory/FEFO · **EQA/PT fail → investigate (clerical→peer-group→lot→CAPA)**
- **ivd-sales-judgment** — ขาย IVD/diagnostics: ขายผลลัพธ์บริหารไม่ใช่สเปก · budget-pocket (rental→opex) · sigma-ROI · cost-per-reportable-result · spec-in · after-sales
- **crm-judgment** — คิดแบบลูกค้า (segment/CLV 2×2/CF-CBF/วิกฤต PR) สำหรับ MT สาย sales/คลินิก/แอป
- **marketing-judgment** — กลยุทธ์การตลาด B2B: STP ก่อน 4P · buying center 5 บทบาท · pricing (อย่าตัดราคา/elasticity) · positioning · push vs pull · razor-blade install base
- **sales-psychology-judgment** — จิตวิทยาการขาย/อ่านคน: อ่านแรงจูงใจ (Maslow/McClelland) · คนซื้อด้วย Ideal/Public self · active listening · trust/social proof · เทคนิคโน้มน้าว + เส้นจริยธรรม · เจรจา win-win
- **dx-company-brief** — MT ที่จะย้ายไปสายขาย Dx/medical sales — ก่อนเข้าห้องสัมภาษณ์หรือเข้าหาลูกค้า ต้อง "อ่านบริษัทเป้าหมายขาด" เป็น brief สั้นที่ใช้ได้จริง — เน้น หาข้อมูล…
- **market-research-judgment** — แตกคำถาม "ตลาดนี้น่าทำมั้ย" ให้เป็นคำถามย่อยที่ *ตอบได้จริง* แล้วหา+อ่านข้อมูลให้นำไปตัดสินใจได้ — ไม่ใช่ทำรายงานสวยๆ ไว้โชว์.
- **lead-intelligence-judgment** — MT ที่ย้ายไปสายขาย IVD/diagnostics ต้องหาเองว่า แล็บ/รพ.ไหนคุ้มที่จะวิ่ง แล้วเข้าให้ถูกคน-ถูกจังหวะ — skill นี้ช่วยให้คะแนน lead จากสัญญาณ, จัดลำดับว่…
- **incident-postmortem-judgment** — หลังเกิด incident / NC / near-miss ในแล็บ — ช่วยวางกรอบสอบสวนให้เจอ root cause ตัวจริง แล้วออก CAPA ที่ปิดเหตุได้จริง ไม่ใช่แค่ "เตือนคนให้ระวัง" แล้ว…

### 💻 โค้ด / เทคนิค / data
- **python-coach** — เลือก data structure/วิธี + กับดัก Python (.sort() คืน None, mutable default ฯลฯ)
- **db-judgment** — ตัดสินใจ JOIN/index/normalize + กับดัก SQL (DELETE ไม่มี WHERE, NOT IN+NULL ฯลฯ)
- **ml-judgment** — เลือก paradigm/classifier/metric/validation (6 decision forks) + กับดัก ML (leakage, tune บน test)
- **cv-judgment** — เลือกเทคนิควิเคราะห์ภาพ (preprocess/edge/feature/classical-vs-deep/segment) + เลน blood-smear/cell ML
- **optimization-judgment** — เลือกวิธี optimize (LP vs heuristic vs simulation) + อ่าน shadow price + กับดัก (ลืม constraint)
- **data-project-survival** — พิจารณาเดินหน้าหรือหยุดโครงการ ตรวจข้อมูลรั่วและคำอ้างของผู้ขาย
- **data-science-workflow** — จะทำโปรเจกต์ data science แล้วงงว่า "ตอนนี้อยู่ตรงไหน · ทำอะไรต่อ · เมื่อไหร่ต้องวนกลับ" → โค้ชนี้เป็น แผนที่ phase ทั้งโปรเจกต์ ตอบว่า "อยู่ phase ไห…
- **ml-engineering-workflow** — เลือกโมเดลเสร็จแล้ว ทีนี้จะ train→deploy→monitor ยังไงให้ใช้จริงได้นานโดยไม่พังเงียบ — โค้ชนี้ตอบ "ทำอะไรเมื่อไหร่" กับ "พังตรงไหน" ของงานวิศวกรรมหลัง…
- **debugging-judgment** — โค้ด/สคริปต์พังแล้วงงว่า "ผิดตรงไหน" → skill นี้ช่วย วางลำดับไล่บั๊กให้มีวินัย เพื่อเจอ *สาเหตุจริง* ไม่ใช่เดาแล้วแปะแก้มั่วจนพังเพิ่ม
- **tdd-judgment** — เขียนสคริปต์คำนวณ/parse ผลแล็บแล้วไม่แน่ใจว่า "ต้องเทสต์อะไร เทสต์ตอนไหน" → skill นี้ช่วย เลือกว่าอันไหนคุ้มเทสต์ + จับเทสต์ที่ผ่านแต่ไม่จับบั๊ก ไม่ใช…
- **ai-coding-guardrails** — คุณไม่ต้องเขียนโค้ดเป็นก็คุม AI ได้ — skill นี้ให้ "กฎสั่งงาน" ที่กันไม่ให้ AI เขียนเกินจำเป็น เดาเงียบๆ หรือรื้อของที่ใช้อยู่จนพัง
- **spreadsheet-judgment** — กระทบยอดทะเบียนหลังย้ายระบบ · ใช้ Excel/Sheets กับข้อมูลแล็บให้ถูก + กัน silent error (date auto-convert · เลขกลายเป็นข้อความ · copy เพี้ยน) — เน้น จุดที่ spreadsheet โกหกเงียบๆ
- **mt-databases** — เก็บข้อมูล MT ควรใช้ Sheets vs Access vs SQL เมื่อไหร่ · ออกแบบ structure กันพัง · backup/สิทธิ์เข้าถึง — เน้น เลือกเครื่องมือตามขนาด/ความเสี่ยง ไม่ over-engineer
- **git-workflow-judgment** — git หน้างาน: branch/commit/merge/resolve conflict · main protect + PR flow · กู้งานที่ "หาย" (orphan commit/reflog) · CRLF/CI drift ข้าม platform — ยึด `git diff` เป็นความจริง ไม่เชื่อ "done"

### 🗂️ จัดการ
- **never-lose-a-file** — ระบบจัดไฟล์ให้เป็นระเบียบ แล้วไม่หายอีก
- **phi-data-handling** — จัดการข้อมูลคนไข้/PHI ในงาน MT: จัดระดับข้อมูล · de-identify ให้จริง (ไม่ใช่แค่ลบชื่อ) · PDPA/IRB · ช่องทางแชร์ปลอดภัย — เน้น ตัดสินว่าข้อมูลชุดนี้ทำอะไรได้/ไม่ได้

---

## 🔗 Combos — ใช้สกิลเป็นชุด (พลังจริงอยู่ตอนต่อกัน)

> สกิลเดี่ยวก็ใช้ได้ แต่ของจริงคือ **ต่อกันเป็นสาย** — วางหลายไฟล์พร้อมกันในแชต แล้วบอก AI ว่าจะทำงานแบบไหน

**🩸 อ่านผลแล็บ → correlate + ชี้ทาง (ส่งต่อแพทย์วินิจฉัย)**
`clinical-correlation-judgment` (ร้อยผลข้ามแขนง → ตั้ง DDx/flag) → สกิลแล็บเฉพาะทาง (`hematology`/`clinchem`/`chemistry-interpretation`/`clinmicro`/`immunoassay`/`bloodbank`/`molecular`/`pathology`...) → `anti-hallucination` (กันมั่วค่า/อ้างอิง) → `explain-simply` (สื่อสารผล/อธิบายในขอบเขต)
*confirm lane:* reactive screen → `immunoassay-judgment` + `molecular-judgment` (ยืนยัน) · ⚠️ **MT ตีความ/flag/ส่งต่อ — การวินิจฉัยเป็นหน้าที่แพทย์**

**🔬 ทำวิจัย R2R ครบวงจร**
`critical-appraisal-judgment` (อ่าน lit + หา gap) → `r2r-research-proposal` (โจทย์) → `research-design-judgment` (design+bias+IRB) → `sample-size-power` (N) → `choose-stat-test` (test) → `r2r-stats` (รัน) → `research-section-drafting` (ร่าง 5 ส่วน) → `manuscript-judgment` (เขียน/ตีพิมพ์) + `polite-but-clear` (ตอบ reviewer)

**💻 โปรเจกต์ data/ML**
`data-science-workflow` (วางโครง) → `data-project-survival` (เมื่อประเมินความเสี่ยงหรือผู้ขาย) → `ml-judgment` (เลือกโมเดล/metric) → `cv-judgment` (ถ้าเป็นภาพ) → `python-coach`/`db-judgment` (เขียนจริง) → `offload-to-automation` + `anti-hallucination` (กันพลาด + verify)

**🤖 ใช้ AI ให้คม + ปลอดภัย**
`what-skill-do-i-need` (ขาดอะไร) → `ai-assistant-calibration` (ตั้งนิสัย) → `ai-agent-team` (ตั้งทีม) → `offload-to-automation` + `anti-hallucination` (กันพลาด) → `self-improving-agent` (เก่งขึ้นข้ามวัน)

**💬 ทำคอนเทนต์ / สื่อสาร**
`content-creator-judgment` (เลือกหัวข้อ) → `photography-judgment` (ถ่าย/ตัดต่อให้คม) → `explain-simply` (ทำให้ง่าย) → `anti-hallucination` (อย่ามั่ว) → `polite-but-clear` (ปรับโทน)

**🧭 ตัดสินใจชีวิต / อาชีพ**
`what-skill-do-i-need` → `ikigai-finder` (ทิศทาง) → `self-development-coach` (ลงมือโต) → `finance-judgment` (เงิน/ธุรกิจ) + `financial-statement-judgment` (อ่านงบ) + `digital-judgment` (PDPA/กัน scam) · สาย sales/แล็บ ดูคอมโบ 💼

**💼 บริหารแล็บ / ขาย IVD**
`marketing-judgment` (กลยุทธ์/STP/buying center) → `sales-psychology-judgment` (อ่านคน/โน้มน้าว/เจรจา) → `lab-management-judgment` (เข้าใจ QMS/QC/งบ) → `ivd-sales-judgment` (ปิดดีล) → `crm-judgment` (คิดแบบลูกค้า) + `finance-judgment` (ROI/CPR) + `mt-law-ethics-judgment` (กฎหมายเครื่องมือแพทย์/เคลมไม่เกินจริง) · คู่กับ `clinchem-judgment` (QC bench ↔ strategy)

**🛠️ จัดการงาน / ทรัพยากร**
`never-lose-a-file` (จัดไฟล์) + `optimization-judgment` (จัดเวร/จัดสรร) + `offload-to-automation` (อัตโนมัติ)

> เคล็ด: ไม่รู้จะเริ่ม combo ไหน → เริ่มที่ `what-skill-do-i-need` · แยกคนตรวจเมื่อจำเป็นด้วย `ai-agent-team` · เปิด `progress-tracker` เมื่อขอแผงหรือต้องตามงานหลายขั้นข้ามรอบ

---

## รูปแบบไฟล์ (สำหรับคนอยากเพิ่ม skill)
ทุก skill ใช้โครงเดียวกัน: frontmatter → ใช้เมื่อ → วิธีใช้ → วิธีทำ (AI ทำตาม) → กับดัก (Anti-patterns) → ช่องผู้เชี่ยวชาญเติม → disclaimer
ดูวิธี contribute ที่ [../CONTRIBUTING.md](../CONTRIBUTING.md)
