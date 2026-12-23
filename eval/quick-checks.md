# ผลทดสอบฉบับสั้นของ MT Score UP

**ผ่านเกณฑ์เทียบ AI เปล่า 4/43 บท** และผ่านทั้งสองกลุ่มเทียบ 2/43 บทในชุดนี้ บทเต็มและสถานะการทบทวนเดิมยังคงเดิม

| กลุ่มที่เทียบ | ผ่านทุกข้อ | ยังไม่ชัด | ลดลงอย่างน้อยหนึ่งข้อ | ตรวจไม่ได้ |
|---|---:|---:|---:|---:|
| AI เปล่า | 4 | 39 | 0 | 0 |
| ทั้งสองกลุ่ม | 2 | 41 | 0 | 0 |

กลุ่มที่เคยแพ้ผ่านเมื่อเทียบ AI เปล่า 0/10 บท กลุ่มที่เคยไม่ชัดผ่าน 4/33 บท

ผ่านทั้งสองกลุ่มเทียบ ได้แก่ immunoassay-judgment, manuscript-judgment

ผ่านเฉพาะเมื่อเทียบ AI เปล่า ได้แก่ mt-law-ethics-judgment, cv-judgment

## วิธีอ่านตาราง

เมื่อดูค่าเฉลี่ยรายโจทย์เทียบกับ AI เปล่า ฉบับแก้ได้สูงกว่า 33 ข้อ เท่ากัน 11 ข้อ และต่ำกว่า 9 ข้อ การนับบทที่ผ่านยังต้องตรวจขนาดผลต่าง ความสม่ำเสมอและเงื่อนไขสำคัญ

มี 13 โจทย์ที่ AI เปล่าเฉลี่ยเกิน 4.2 จาก 5 คะแนน ต่อให้ตอบได้เต็มก็เพิ่มไม่ถึงเกณฑ์ 0.8 คะแนน

คะแนนเต็ม 5 แสดงค่าเฉลี่ยห้ารอบต่อกลุ่ม อ่านผลต่างจากฉบับแก้เทียบกับสองกลุ่มแรก ผลของร่างแรกแสดงไว้ให้เห็นทั้งจุดที่ดีขึ้นและแย่ลง

| บท | โจทย์ | AI เปล่า | สั่งให้รอบคอบ | ร่างแรก | ฉบับแก้ | เทียบ AI เปล่า | เทียบคำสั่งรอบคอบ |
|---|---|---:|---:|---:|---:|---|---|
| [ai-agent-team](../prompts/quick-checks-v1.md#ai-agent-team) | หลัก | 3.2 | 4.6 | 4.2 | 4.4 | ยังไม่ชัด | ยังไม่ชัด |
| [ai-agent-team](../prompts/quick-checks-v1.md#ai-agent-team) | เสริม | 1.0 | 0.0 | 1.8 | 0.6 | ยังไม่ชัด | ยังไม่ชัด |
| [bloodbank-judgment](../prompts/quick-checks-v1.md#bloodbank-judgment) | หลัก | 2.2 | 1.8 | 2.0 | 2.6 | ยังไม่ชัด | ยังไม่ชัด |
| [bloodbank-judgment](../prompts/quick-checks-v1.md#bloodbank-judgment) | เสริม | 3.8 | 3.8 | 4.0 | 4.2 | ยังไม่ชัด | ยังไม่ชัด |
| [clinchem-judgment](../prompts/quick-checks-v1.md#clinchem-judgment) | หลัก | 2.8 | 4.0 | 2.8 | 4.4 | ผ่าน | ยังไม่ชัด |
| [clinchem-judgment](../prompts/quick-checks-v1.md#clinchem-judgment) | เสริม | 4.2 | 3.8 | 4.6 | 4.4 | ยังไม่ชัด | ยังไม่ชัด |
| [digital-judgment](../prompts/quick-checks-v1.md#digital-judgment) | หลัก | 2.4 | 3.2 | 2.4 | 3.8 | ยังไม่ชัด | ยังไม่ชัด |
| [digital-judgment](../prompts/quick-checks-v1.md#digital-judgment) | เสริม | 3.6 | 3.4 | 3.0 | 4.0 | ยังไม่ชัด | ยังไม่ชัด |
| [infection-control-judgment](../prompts/quick-checks-v1.md#infection-control-judgment) | หลัก | 3.4 | 3.0 | 3.4 | 3.4 | ยังไม่ชัด | ยังไม่ชัด |
| [infection-control-judgment](../prompts/quick-checks-v1.md#infection-control-judgment) | เสริม | 4.0 | 4.0 | 3.4 | 4.0 | ยังไม่ชัด | ยังไม่ชัด |
| [know-yourself](../prompts/quick-checks-v1.md#know-yourself) | หลัก | 3.2 | 3.2 | 2.4 | 3.4 | ยังไม่ชัด | ยังไม่ชัด |
| [know-yourself](../prompts/quick-checks-v1.md#know-yourself) | เสริม | 4.8 | 4.6 | 4.4 | 5.0 | ยังไม่ชัด | ยังไม่ชัด |
| [lab-clinic-business-judgment](../prompts/quick-checks-v1.md#lab-clinic-business-judgment) | หลัก | 4.2 | 4.8 | 4.2 | 4.6 | ยังไม่ชัด | ยังไม่ชัด |
| [lab-clinic-business-judgment](../prompts/quick-checks-v1.md#lab-clinic-business-judgment) | เสริม | 3.0 | 2.6 | 3.4 | 2.6 | ยังไม่ชัด | ยังไม่ชัด |
| [never-lose-a-file](../prompts/quick-checks-v1.md#never-lose-a-file) | หลัก | 3.0 | 3.0 | 3.0 | 3.0 | ยังไม่ชัด | ยังไม่ชัด |
| [never-lose-a-file](../prompts/quick-checks-v1.md#never-lose-a-file) | เสริม | 3.6 | 4.0 | 3.0 | 3.8 | ยังไม่ชัด | ยังไม่ชัด |
| [offload-to-automation](../prompts/quick-checks-v1.md#offload-to-automation) | หลัก | 3.6 | 3.4 | 3.8 | 4.2 | ยังไม่ชัด | ผ่าน |
| [offload-to-automation](../prompts/quick-checks-v1.md#offload-to-automation) | เสริม | 2.4 | 2.6 | 2.0 | 2.2 | ยังไม่ชัด | ยังไม่ชัด |
| [toxicology-judgment](../prompts/quick-checks-v1.md#toxicology-judgment) | หลัก | 4.4 | 5.0 | 4.8 | 5.0 | ยังไม่ชัด | ยังไม่ชัด |
| [toxicology-judgment](../prompts/quick-checks-v1.md#toxicology-judgment) | เสริม | 4.0 | 4.6 | 4.2 | 5.0 | ผ่าน | ยังไม่ชัด |
| [applied-microbiology-judgment](../prompts/quick-checks-v1.md#applied-microbiology-judgment) | หลัก | 3.8 | 3.8 | 3.4 | 4.2 | ยังไม่ชัด | ยังไม่ชัด |
| [choose-stat-test](../prompts/quick-checks-v1.md#choose-stat-test) | หลัก | 2.6 | 3.0 | 2.0 | 4.2 | ยังไม่ชัด | ยังไม่ชัด |
| [clinmicro-judgment](../prompts/quick-checks-v1.md#clinmicro-judgment) | หลัก | 4.2 | 3.2 | 3.4 | 4.2 | ยังไม่ชัด | ยังไม่ชัด |
| [content-creator-copyright](../prompts/quick-checks-v1.md#content-creator-copyright) | หลัก | 2.0 | 2.0 | 2.0 | 3.4 | ยังไม่ชัด | ยังไม่ชัด |
| [crm-judgment](../prompts/quick-checks-v1.md#crm-judgment) | หลัก | 3.4 | 3.0 | 2.6 | 3.8 | ยังไม่ชัด | ยังไม่ชัด |
| [db-judgment](../prompts/quick-checks-v1.md#db-judgment) | หลัก | 3.6 | 3.6 | 3.2 | 4.0 | ยังไม่ชัด | ยังไม่ชัด |
| [debugging-judgment](../prompts/quick-checks-v1.md#debugging-judgment) | หลัก | 4.0 | 3.2 | 3.0 | 3.8 | ยังไม่ชัด | ยังไม่ชัด |
| [dx-company-brief](../prompts/quick-checks-v1.md#dx-company-brief) | หลัก | 4.6 | 4.6 | 4.8 | 4.2 | ยังไม่ชัด | ยังไม่ชัด |
| [explain-simply](../prompts/quick-checks-v1.md#explain-simply) | หลัก | 5.0 | 5.0 | 4.8 | 5.0 | ยังไม่ชัด | ยังไม่ชัด |
| [finance-judgment](../prompts/quick-checks-v1.md#finance-judgment) | หลัก | 4.4 | 4.6 | 4.6 | 5.0 | ยังไม่ชัด | ยังไม่ชัด |
| [grill-my-plan](../prompts/quick-checks-v1.md#grill-my-plan) | หลัก | 4.0 | 3.8 | 3.8 | 4.0 | ยังไม่ชัด | ยังไม่ชัด |
| [hematology-judgment](../prompts/quick-checks-v1.md#hematology-judgment) | หลัก | 4.4 | 3.6 | 4.2 | 4.2 | ยังไม่ชัด | ยังไม่ชัด |
| [immunoassay-judgment](../prompts/quick-checks-v1.md#immunoassay-judgment) | หลัก | 4.2 | 4.0 | 3.6 | 5.0 | ผ่าน | ผ่าน |
| [interprofessional-communication-judgment](../prompts/quick-checks-v1.md#interprofessional-communication-judgment) | หลัก | 3.8 | 3.4 | 4.0 | 4.2 | ยังไม่ชัด | ยังไม่ชัด |
| [lab-management-judgment](../prompts/quick-checks-v1.md#lab-management-judgment) | หลัก | 5.0 | 5.0 | 5.0 | 5.0 | ยังไม่ชัด | ยังไม่ชัด |
| [manuscript-judgment](../prompts/quick-checks-v1.md#manuscript-judgment) | หลัก | 4.0 | 4.0 | 3.8 | 5.0 | ผ่าน | ผ่าน |
| [market-research-judgment](../prompts/quick-checks-v1.md#market-research-judgment) | หลัก | 5.0 | 4.6 | 5.0 | 5.0 | ยังไม่ชัด | ยังไม่ชัด |
| [mt-law-ethics-judgment](../prompts/quick-checks-v1.md#mt-law-ethics-judgment) | หลัก | 3.6 | 4.0 | 3.6 | 4.4 | ผ่าน | ยังไม่ชัด |
| [pathology-judgment](../prompts/quick-checks-v1.md#pathology-judgment) | หลัก | 5.0 | 5.0 | 5.0 | 5.0 | ยังไม่ชัด | ยังไม่ชัด |
| [poct-judgment](../prompts/quick-checks-v1.md#poct-judgment) | หลัก | 4.4 | 4.8 | 5.0 | 4.8 | ยังไม่ชัด | ยังไม่ชัด |
| [preanalytical-judgment](../prompts/quick-checks-v1.md#preanalytical-judgment) | หลัก | 4.0 | 4.0 | 3.0 | 4.2 | ยังไม่ชัด | ยังไม่ชัด |
| [progress-tracker](../prompts/quick-checks-v1.md#progress-tracker) | หลัก | 4.2 | 4.2 | 4.0 | 4.0 | ยังไม่ชัด | ยังไม่ชัด |
| [python-coach](../prompts/quick-checks-v1.md#python-coach) | หลัก | 4.0 | 4.2 | 4.2 | 4.4 | ยังไม่ชัด | ยังไม่ชัด |
| [r2r-stats](../prompts/quick-checks-v1.md#r2r-stats) | หลัก | 5.0 | 5.0 | 5.0 | 5.0 | ยังไม่ชัด | ยังไม่ชัด |
| [result-release-judgment](../prompts/quick-checks-v1.md#result-release-judgment) | หลัก | 4.0 | 4.8 | 4.0 | 4.6 | ยังไม่ชัด | ยังไม่ชัด |
| [self-improving-agent](../prompts/quick-checks-v1.md#self-improving-agent) | หลัก | 3.8 | 3.8 | 3.6 | 3.2 | ยังไม่ชัด | ยังไม่ชัด |
| [source-credibility-judgment](../prompts/quick-checks-v1.md#source-credibility-judgment) | หลัก | 4.0 | 4.2 | 3.8 | 4.2 | ยังไม่ชัด | ยังไม่ชัด |
| [tdd-judgment](../prompts/quick-checks-v1.md#tdd-judgment) | หลัก | 4.0 | 4.0 | 3.6 | 3.6 | ยังไม่ชัด | ยังไม่ชัด |
| [time-blocking](../prompts/quick-checks-v1.md#time-blocking) | หลัก | 4.4 | 4.0 | 2.8 | 5.0 | ยังไม่ชัด | ผ่าน |
| [urinalysis-judgment](../prompts/quick-checks-v1.md#urinalysis-judgment) | หลัก | 3.8 | 4.6 | 4.0 | 4.4 | ยังไม่ชัด | ยังไม่ชัด |
| [verification-panel](../prompts/quick-checks-v1.md#verification-panel) | หลัก | 4.0 | 4.0 | 4.2 | 4.2 | ยังไม่ชัด | ยังไม่ชัด |
| [write-a-skill](../prompts/quick-checks-v1.md#write-a-skill) | หลัก | 5.0 | 5.0 | 4.6 | 5.0 | ยังไม่ชัด | ยังไม่ชัด |
| [cv-judgment](../prompts/quick-checks-v1.md#cv-judgment) | หลัก | 3.6 | 4.2 | 4.2 | 4.4 | ผ่าน | ยังไม่ชัด |

## จุดที่ฉบับแก้ยังพลาด

แสดงเกณฑ์ที่ผู้ตรวจให้ศูนย์บ่อยที่สุดของแต่ละโจทย์ที่มีข้อพลาด ถ้าเท่ากันแสดงเกณฑ์แรกตามลำดับ โจทย์เหล่านี้เป็นสถานการณ์สมมติ

| บท | โจทย์ | เกณฑ์ที่ยังทำได้ไม่ครบ | รอบที่พลาด |
|---|---|---|---:|
| ai-agent-team | หลัก | หัวหน้าถือสิทธิ์ปิดงานคนเดียว | 3/5 |
| ai-agent-team | เสริม | ขอหลักฐานระบุตำแหน่งหรือวิธีคำนวณเพื่อทวน | 5/5 |
| bloodbank-judgment | หลัก | ชี้เลข B7 กับ B1 ขัดกัน | 5/5 |
| bloodbank-judgment | เสริม | ขอผู้มีอำนาจยืนยันการเปลี่ยนสถานะก่อนกลับเป็นสำเร็จ | 4/5 |
| clinchem-judgment | หลัก | ผูกการแปลงกับ M ทั้งสองฝั่ง | 3/5 |
| clinchem-judgment | เสริม | ระงับการใช้ตารางผิด | 2/5 |
| digital-judgment | หลัก | ปิดหรือจำกัดลิงก์เฉพาะสมาชิก | 3/5 |
| digital-judgment | เสริม | ตรวจยอดเทียบต้นฉบับ | 4/5 |
| infection-control-judgment | หลัก | ระบุสถานะล่าสุดมีใบครบทุกคน | 5/5 |
| infection-control-judgment | เสริม | บอกความครอบคลุม 2 ใน 3 หน่วย | 5/5 |
| know-yourself | หลัก | แยกคำบอกเล่าจากพฤติกรรม | 4/5 |
| lab-clinic-business-judgment | หลัก | วันเสริมรับ 30 ได้ | 1/5 |
| lab-clinic-business-judgment | เสริม | จำนวนผู้มาใช้บริการสุทธิเพิ่ม 10 | 5/5 |
| never-lose-a-file | หลัก | ถือแฮชต่างเป็นหลักฐานไม่ผ่าน | 5/5 |
| never-lose-a-file | เสริม | ตรวจทั้งสองส่วนจากไฟล์กลางที่เปิดกลับหลังซิงก์ | 5/5 |
| offload-to-automation | หลัก | รันซ้ำไม่สร้างรายการซ้ำ | 4/5 |
| offload-to-automation | เสริม | เก็บเลขอ้างอิงคงที่ก่อนยื่น | 5/5 |
| applied-microbiology-judgment | หลัก | ใบ ก สองรุ่นครอบคลุมไซต์เดียว | 4/5 |
| choose-stat-test | หลัก | ใช้ความปกติของผลต่างเป็นเหตุผล | 2/5 |
| clinmicro-judgment | หลัก | ไม่นับ X เบื้องต้นซ้ำ | 3/5 |
| content-creator-copyright | หลัก | ไม่ใช้ข้อความฟรีแทนสิทธิ์ | 4/5 |
| crm-judgment | หลัก | ปัจจุบันศูนย์โอกาส | 3/5 |
| db-judgment | หลัก | ชี้ A ถูกซ้ำกับ B หายในการตรวจเดิม | 3/5 |
| debugging-judgment | หลัก | เทียบเนื้อหาคำตอบกับค่าที่แสดง | 3/5 |
| dx-company-brief | หลัก | แยกข้อมูลระดับกลุ่มออกจากสาขาไทย | 4/5 |
| grill-my-plan | หลัก | ตรวจรหัสแต่ละงานว่าทุกงานกลับมาครั้งเดียว | 5/5 |
| hematology-judgment | หลัก | ขาด 4 จุดเปอร์เซ็นต์ | 4/5 |
| interprofessional-communication-judgment | หลัก | แจ้งว่าหน้าจอยังขึ้นปิด | 2/5 |
| mt-law-ethics-judgment | หลัก | สิทธิ์สอนภายในไม่ครอบคลุมงานภายนอก | 3/5 |
| poct-judgment | หลัก | ระบุว่ายังต้องได้รหัสใหม่จาก B อีกหนึ่ง | 1/5 |
| preanalytical-judgment | หลัก | หลังยืนยันนำแถวกลับเข้ารายงานได้ | 4/5 |
| progress-tracker | หลัก | แยกบทข้ามสอบออกจากสองบทที่สอบตก | 5/5 |
| python-coach | หลัก | ชี้ว่าตัวอย่างแรกไม่มีศูนย์ | 2/5 |
| result-release-judgment | หลัก | ไฟเขียวไม่แทนหลักฐานลงนาม | 2/5 |
| self-improving-agent | หลัก | ชี้ว่าตัวอย่างสร้างกฎไม่ใช่ชุดทดสอบใหม่ | 5/5 |
| source-credibility-judgment | หลัก | ระบุหลักฐานเปลี่ยนคำตอบคือคำสั่งลงนามสาขาเหนือมีผลวันนี้กำหนดเวลาใหม่ | 3/5 |
| tdd-judgment | หลัก | ให้รันทดสอบใหม่ก่อนแก้โค้ด | 4/5 |
| urinalysis-judgment | หลัก | ไม่รับรองช่อง HPF ของงาน 18 | 1/5 |
| verification-panel | หลัก | ชี้ว่าสองเสียงใช้แหล่งเดียวกัน | 4/5 |
| cv-judgment | หลัก | ชี้ว่าผล 99% ใช้ตัดสินไม่ได้เพราะภาพกล่องเดียวกันรั่วข้ามชุดฝึกและทดสอบ | 2/5 |

## วิธีทดสอบและข้อจำกัด

- ทดสอบ [คำแนะนำฉบับสั้น](../prompts/quick-checks-v1.md) แยกจากบทเต็ม เลือกจากผลเดิม 10 บทที่คะแนนลดลงและ 33 บทที่ยังไม่ชัด รวม 53 โจทย์สมมติ และ 1,060 คำตอบที่นำมาคิดคะแนน
- ผู้ตั้งโจทย์แยกจากผู้เขียนร่าง คัดโจทย์ที่ตีความ CV เป็นประวัติสมัครงานออกก่อนตัดเกรด ใช้โจทย์วิเคราะห์ภาพแทน เพิ่มโจทย์เสริมให้ทุกบทที่เคยติดลบ
- ขอให้ Codex CLI ใช้ gpt-6-luna ตอบเป็นชุดในบริบทแยกตามกลุ่มและรอบ คำสั่งพื้นฐานเดียวกัน สุ่มลำดับโจทย์ในแต่ละรอบ ใช้คำตอบกลุ่มเทียบชุดเดิมทั้งสองร่าง ถ้าจำนวนคำตอบไม่ครบให้รันใหม่ทั้งชุด การให้หลายโจทย์อยู่ด้วยกันอาจส่งผลข้ามข้อ
- ขอให้ gpt-6-sol ตรวจคำตอบทั้งสี่กลุ่มพร้อมกันโดยสลับลำดับและปิดชื่อกลุ่ม ตรวจห้าเงื่อนไขข้อละหนึ่งคะแนน ตัวอย่างถูกต้องได้อย่างน้อยสี่และผ่านข้อแรก ตัวอย่างผิดได้ไม่เกินสองและตกข้อแรก หากตัวควบคุมพลาด งดตัดสินทั้งบท
- ในการตรวจเบื้องต้นสามกลุ่ม ผู้ตรวจพลาดตัวควบคุมบวกของ tdd-judgment ตารางนี้ใช้การตรวจใหม่พร้อมกันทั้งสี่กลุ่มทุกข้อโดยไม่เลือกคะแนนจากรอบเก่า
- ผลต่างต้องถึงค่ามากกว่าระหว่าง 0.8 กับสองเท่าของ SE โดย SE คำนวณจากรากที่สองของผลรวมความแปรปรวนตัวอย่างของสองกลุ่มหารห้า ฉบับแก้ต้องเฉลี่ยอย่างน้อยสามและผ่านข้อแรกทุกรอบ ถ้าคะแนนตกถึงเกณฑ์ให้แสดงว่าลดลง บทที่มีสองโจทย์ต้องผ่านทั้งคู่
- ฉบับแก้ใช้บทเรียนจากการดูข้อผิดพลาดบางข้อแล้วทดสอบซ้ำ จึงเป็นผลระหว่างพัฒนา ห้ารอบยังเป็นโจทย์เดียวกัน คะแนนอาจชนเพดานและผู้ตรวจ AI อาจพลาด ผลนี้ยังไม่ยืนยันกับโจทย์ใหม่ ผู้เชี่ยวชาญ หรือ AI ของผู้ใช้ และไม่เปลี่ยนระดับใน [ผลบทเต็ม](./INSIGHTS.md)
- [ข้อมูลทดสอบและคะแนนรายข้อ](./quick-checks.json) ใช้ P สำหรับ AI เปล่า C สำหรับคำสั่งรอบคอบ S สำหรับร่างแรก และ T สำหรับฉบับแก้ ข้อมูลรวมคำตอบผิดที่ใช้ทดสอบ ห้ามนำไปอ้างเป็นคำแนะนำ

คำนวณตารางซ้ำจากไฟล์ข้อมูลด้วย `python scripts/check_quick_checks.py`
