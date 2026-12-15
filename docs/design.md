# design.md — JFET Analyzer (Lab 05)

## Problem Statement
นักศึกษาวิศวกรรมไฟฟ้าต้องการเครื่องมือเล็ก ๆ สำหรับคำนวณและตรวจคำตอบเรื่อง N-channel JFET DC แบบ Self-Bias โดยเฉพาะ Transfer Characteristic และ Q-point เพื่อให้เห็นความสัมพันธ์ของพารามิเตอร์ (IDSS, VP, VDD, RD, RS) และลดข้อผิดพลาดเรื่องหน่วย/การเลือกรากที่ไม่อยู่ในช่วงทางฟิสิกส์ โปรแกรมต้องแสดงผลที่ตรวจสอบย้อนกลับได้ และเตือนเมื่ออยู่นอกขอบเขตแบบจำลอง Shockley

## Scope (Lab 5)
- N-channel JFET 1 ตัว
- DC Transfer Characteristic (Shockley) + DC Self-Bias Q-point
- อินเทอร์เฟซหลักตามโจทย์: Python CLI + กราฟ 1 รูป (`matplotlib`)
- อินเทอร์เฟซเพิ่ม (ตามคำขอผู้ใช้): Flask web UI (`src/web_app.py`) ที่เรียกโมเดล/solver เดิม (ไม่คัดลอกสมการ, ไม่ใช้ SPICE)
- ไม่ทำ: AC analysis, MOSFET, transient, SPICE

## Functional Requirements (FR)
- **FR-01 (Transfer point):** โปรแกรมรับ `IDSS (mA)`, `VP (V, VP<0)`, `VGS (V)` แล้วคืนค่า `ID (mA)` และสถานะ (`VALID`/`CUTOFF`) ตามสมการ Shockley ในช่วง `VP <= VGS <= 0`
- **FR-02 (Transfer curve):** โปรแกรมสร้างชุดข้อมูลหลายจุดตั้งแต่ `VGS=VP` ถึง `0 V` และพล็อตกราฟ `ID (mA)` vs `VGS (V)` พร้อมชื่อแกนและหน่วย
- **FR-03 (Self-bias Q-point):** โปรแกรมรับ `VDD (V)`, `RD (kΩ)`, `RS (kΩ)`, `IDSS (mA)`, `VP (V)` แล้วคำนวณ `IDQ, VGSQ, VDSQ` โดยใช้ `VGS = -ID*RS` และเลือกเฉพาะรากที่ physical (`VP <= VGS <= 0`)
- **FR-04 (Model validity check):** โปรแกรมตรวจเงื่อนไข saturation `VDS >= VGS - VP` และแสดง `WARNING` เมื่อไม่ผ่าน (ไม่แสดงเป็นผลสำเร็จที่น่าเชื่อถือ)
- **FR-05 (Validated Q-point on plot):** กราฟ Transfer ต้องทำเครื่องหมายจุด Q ที่ `(VGSQ, IDQ)` จาก solver พร้อมข้อความแสดงค่าและสถานะ (`SATURATION`/`WARNING`) และต้องไม่แสดงจุด Q เมื่อไม่มี physical root (แสดงข้อความแจ้งแทน)

## Non-functional Requirements (NFR)
- **NFR-01 (Units clarity):** ทุก input/output ต้องระบุหน่วยชัดเจน (mA, V, kΩ) และคำนวณแบบสอดคล้องกัน (mA*kΩ = V)
- **NFR-02 (Fail safely / no false success):** เมื่อพารามิเตอร์หรือช่วงโมเดลไม่ถูกต้อง โปรแกรมต้องแจ้ง error/warning ที่เข้าใจได้ และไม่ claim ว่าเป็น Q-point ที่ถูกต้อง
- **NFR-03 (Reproducible):** รันซ้ำด้วยคำสั่งใน README ได้บนเครื่องที่มี Python + matplotlib

## Acceptance Criteria
- **AC-01:** `IDSS=8 mA, VP=-4 V, VGS=0 V` -> `ID = 8.0 mA` (VALID)
- **AC-02:** `IDSS=8 mA, VP=-4 V, VGS=-4 V` -> `ID = 0.0 mA` (CUTOFF)
- **AC-03:** `IDSS=8 mA, VP=-4 V, VGS=-2 V` -> `ID = 2.0 mA` (VALID)
- **AC-04 (Self-bias normal):** `VDD=15 V, RD=2 kΩ, RS=1 kΩ, IDSS=8 mA, VP=-4 V` -> ได้ `IDQ=2.0 mA, VGSQ=-2.0 V, VDSQ=9.0 V` และสถานะผ่าน saturation (`VDS >= VGS-VP` = 2 V)
- **AC-05 (Warning case):** เปลี่ยนเฉพาะ `VDD=6 V` (ค่าอื่นเหมือน AC-04) -> โปรแกรมต้องแสดง `WARNING` เพราะ `VDSQ=0 V < VGSQ-VP=2 V`
- **AC-06 (Invalid input/model limit):** `VP>=0` หรือ `VGS>0` -> โปรแกรมแจ้ง error ระบุขอบเขตโมเดล (ไม่คำนวณต่อแบบผิดเงื่อนไข)
- **AC-07 (Q-point on plot):** ค่าจาก AC-04 -> กราฟมีจุด Q ที่ `(VGSQ=-2.0 V, IDQ=2.0 mA)` พร้อมข้อความ `SATURATION`; ค่าจาก AC-05 -> ข้อความบนกราฟเป็น `WARNING` (และเว็บแสดง caption ของจุด Q ด้วย)

## Input / Output Contract

### Input (หน่วยและขอบเขต)
| ชื่อ | ความหมาย | หน่วย | ขอบเขต/เงื่อนไข |
|---|---|---:|---|
| `IDSS` | Drain current at VGS=0 | mA | `> 0` |
| `VP` | Pinch-off / VGS(off) | V | `< 0` (N-channel ตามสัญลักษณ์งานนี้) |
| `VGS` | Gate-source voltage (transfer) | V | ใช้โมเดลเมื่อ `VP <= VGS <= 0`; `VGS>0` = invalid scope; `VGS<=VP` = cutoff |
| `VDD` | Supply voltage | V | `> 0` |
| `RD` | Drain resistor | kΩ | `>= 0` |
| `RS` | Source resistor | kΩ | `> 0` (self-bias ต้องมี RS) |

### Output
- Transfer: `{vgs_v, id_ma, status}` และกราฟ `ID (mA)` vs `VGS (V)`
- Self-bias: `{idq_ma, vgsq_v, vdsq_v, vd_v, vs_v, status, message}`
- สถานะที่เป็นไปได้: `VALID`, `CUTOFF`, `SATURATION`, `WARNING`, `NO_PHYSICAL_ROOT`, หรือ error message สำหรับ input ผิด

### กรณีที่ให้คำตอบไม่ได้อย่างน่าเชื่อถือ
- input นอกหน่วย/นอกช่วง (เช่น `VP>=0`, `VGS>0`, `RS<=0`)
- ไม่มีรากที่ physical ในช่วง `VP <= VGS <= 0`
- คำนวณจุดได้แต่ไม่ผ่านเงื่อนไข saturation (`VDS < VGS-VP`) -> ต้องเป็น `WARNING`

## Architecture / Data Flow

```mermaid
flowchart LR
    A[User Input\nCLI / main.py] --> B[Validate Inputs\nunits + ranges]
    W[User Input\nWeb UI / web_app.py] --> B
    B -->|valid| C[Transfer Model\njfet_model.py\nShockley ID(VGS)]
    B -->|valid| D[Self-Bias Solver\nself_bias.py\nquadratic + physical root]
    C --> E[Transfer Plot\nplot_transfer.py\nID vs VGS + units]
    D -->|Q-point + status| E
    E --> P[outputs/transfer_curve.png\nจุด Q ทำเครื่องหมาย + ตรวจสถานะ]
    D --> F[Q-point Result\nIDQ VGSQ VDSQ + Status]
    B -->|invalid| G[Error Message]
    D -->|fails saturation/root| H[WARNING / NO_PHYSICAL_ROOT]
```

### หน้าที่โมดูล
- `src/jfet_model.py`: รับพารามิเตอร์ JFET และ VGS -> ตรวจช่วง -> คืน `ID` (mA) และสถานะ; สร้างจุดข้อมูลกราฟ
- `src/plot_transfer.py`: เรียก transfer model และ solver เพื่อสร้างกราฟที่ทำเครื่องหมายจุด Q พร้อมสถานะ และบันทึก PNG
- `src/self_bias.py`: รับค่า self-bias -> แก้สมการ -> คัดราก physical -> ตรวจ `VDS >= VGS-VP` -> คืน Q-point หรือ warning
- `src/main.py`: ตัวอย่าง CLI ที่เรียกทั้ง transfer และ self-bias แล้วพิมพ์ผล
- `src/web_app.py` + `templates/index.html` + `static/style.css`: ชั้นแสดงผล Flask ที่เรียกโมเดล/solver เดิม (ไม่คัดลอกสมการ) แสดงตารางกราฟและ caption จุด Q
- `tests/`: ตรวจจุด Q บนกราฟและข้อความในเว็บด้วย stdlib `unittest`
- `docs/validation.md`: บันทึกผลคำนวณอ้างอิงเทียบผลโปรแกรม

## Design Decision (สั้น)
เลือกโครงสร้างแยก `model / solver / presentation` เพราะทำให้ตรวจสมการได้ทีละส่วน (transfer ก่อน แล้วค่อย self-bias) และลดโอกาสปน logic คำนวณกับการพิมพ์ผล เลือก quadratic solver สำหรับ self-bias เพราะสมการมีรูปปิดชัดเจน แต่ยังบังคับคัดเฉพาะรากที่ `VP <= VGS <= 0` และตรวจ saturation ทุกครั้ง

## Design reviewed and approved by me
Design reviewed and approved by me: ฉันตรวจแล้วว่า input/output มีหน่วยครบ, กรณี warning/error แยกจากผลสำเร็จ, และโมดูล transfer/self-bias สอดคล้องกับโจทย์ Lab 5 ก่อนเริ่มเขียนโค้ด ต่อมาเมื่อผู้ใช้ขอเพิ่ม web UI และจุด Q บนกราฟ ฉันทบทวนDiagram/FR-05/AC-07 อีกครั้งและอนุมัติให้ใช้โมเดล/solver เดิมโดยไม่คัดลอกสมการ
