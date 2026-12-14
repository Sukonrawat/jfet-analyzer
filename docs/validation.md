# validation.md — JFET Analyzer (Lab 05)

## วิธีตรวจ
- รันโปรแกรมจริงด้วย Python 3.14 + matplotlib 3.11.2
- คำนวณอ้างอิงด้วยสมการ Shockley / สมการวงจร self-bias (คำนวณมือ/เครื่องคิดเลข)
- บันทึกผลตามจริง (ถ้าผิดต้องแก้แล้วรันใหม่)

คำสั่งที่ใช้:
```bash
python3 src/main.py
python3 src/plot_transfer.py
```

## กรณีทดสอบ (อย่างน้อย 4 กรณี)

| Case | Input | Expected (อ้างอิง) | Observed (จากโปรแกรมจริง) | PASS/FAIL |
|---|---|---|---|---|
| J1 Transfer | `IDSS=8 mA, VP=-4 V, VGS=0 V` | `ID = IDSS*(1-VGS/VP)^2 = 8*(1-0)^2 = 8.0 mA` | `VGS=0 V -> ID=8.000 mA (VALID)` | PASS |
| J2 Transfer (cutoff) | `IDSS=8 mA, VP=-4 V, VGS=-4 V (=VP)` | ที่ pinch-off/cutoff: `ID = 0.0 mA` | `VGS=-4 V -> ID=0.000 mA (CUTOFF)` | PASS |
| J3 Transfer | `IDSS=8 mA, VP=-4 V, VGS=-2 V` | `ID = 8*(1-(-2/-4))^2 = 8*(0.5)^2 = 2.0 mA` | `VGS=-2 V -> ID=2.000 mA (VALID)` | PASS |
| J4 Self-bias (normal) | `VDD=15 V, RD=2 kΩ, RS=1 kΩ, IDSS=8 mA, VP=-4 V` | ได้ราก physical `IDQ=2 mA, VGSQ=-2 V, VDSQ=9 V` และผ่าน `VDS >= VGS-VP` | `IDQ=2.000 mA, VGSQ=-2.000 V, VDSQ=9.000 V, Status: SATURATION` | PASS |
| J5 Self-bias (warning) | เปลี่ยนเฉพาะ `VDD=6 V` (ที่เหลือเหมือน J4) | สมการให้จุดเดียวกันทาง DC (`IDQ=2 mA, VGSQ=-2 V`) แต่ `VDSQ=0 V < VGS-VP=2 V` => ต้องเตือน | `IDQ=2.000 mA, VGSQ=-2.000 V, VDSQ=0.000 V, Status: WARNING, Message: ... not a reliable Q-point` | PASS |
| J6 Invalid input | (a) `VP=+4 V` (ผิดสัญลักษณ์ N-channel), (b) `VGS=+1 V` | ต้อง reject พร้อมข้อความขอบเขตโมเดล (ไม่คำนวณต่อ) | (a) `ValueError: VP must be < 0 V ...` (b) `ValueError: VGS > 0 is outside this lab's N-channel Shockley model scope` | PASS |

## การคำนวณอ้างอิง (แสดงแทนค่า)

### Transfer (J3) — Shockley
สูตร: `ID = IDSS * (1 - VGS/VP)^2` (ใช้เมื่อ `VP <= VGS <= 0`, N-channel)

แทนค่า: `IDSS=8 mA, VP=-4 V, VGS=-2 V`
- `VGS/VP = (-2)/(-4) = 0.5`
- `1 - VGS/VP = 0.5`
- `(0.5)^2 = 0.25`
- `ID = 8 * 0.25 = 2.0 mA`

ตรงกับโปรแกรม: `2.000 mA` (PASS)

### Self-bias (J4) — เลือกรากที่ถูกต้อง (physical root)
สมการวงจร (DC, `IG≈0`, gate ลงกราวด์ผ่าน RG):
- `VG ≈ 0`
- `VS = ID*RS`
- `VGS = VG - VS = -ID*RS`
- `VDS = VDD - ID*(RD+RS)`

แทน `RS=1 kΩ`, `VGS = -ID*1 = -ID` (หน่วย mA*kΩ = V)

แทนเข้า Shockley: `ID = IDSS*(1 - VGS/VP)^2 = 8*(1 - (-ID)/(-4))^2 = 8*(1 - ID/4)^2`

แก้สมการ:
- `ID/8 = (1 - ID/4)^2 = 1 - ID/2 + ID^2/16`
- คูณ 16 ทั้งสองข้าง: `2ID = 16 - 8ID + ID^2`
- จัดรูป: `ID^2 - 10ID + 16 = 0`
- แยกตัวประกอบ: `(ID - 2)(ID - 8) = 0`
- รากที่ได้: `ID = 2 mA` หรือ `ID = 8 mA`

ตรวจช่วงทางฟิสิกส์ (`VP <= VGS <= 0`, คือ `-4 <= VGS <= 0`):
- ถ้า `ID=2 mA` -> `VGS = -2 V` (อยู่ในช่วง -4..0) ✅ เลือกรากนี้
- ถ้า `ID=8 mA` -> `VGS = -8 V` (น้อยกว่า VP = -4 V, ไม่ physical) ❌ ทิ้ง

คำนวณต่อจากรากที่ถูกต้อง (`IDQ=2 mA, VGSQ=-2 V`):
- `VS = IDQ*RS = 2*1 = 2 V`
- `VD = VDD - IDQ*RD = 15 - 2*2 = 11 V`
- `VDSQ = VD - VS = 9 V` (หรือ `15 - 2*(2+1)=9 V`)

ตรวจเงื่อนไข saturation (N-channel): `VDS >= VGS - VP`
- `VGS - VP = (-2) - (-4) = 2 V`
- `VDSQ = 9 V >= 2 V` ✅ ผ่าน (SATURATION)

ตรงกับโปรแกรมทุกค่า: PASS

## ผลรันจริง (หลักฐาน)

### `python3 src/main.py`
```text
=== JFET Transfer (N-channel) ===
IDSS=8.0 mA, VP=-4.0 V
VGS=0 V -> ID=8.000 mA (VALID)
VGS=-1 V -> ID=4.500 mA (VALID)
VGS=-2 V -> ID=2.000 mA (VALID)
VGS=-3 V -> ID=0.500 mA (VALID)
VGS=-4 V -> ID=0.000 mA (CUTOFF)

=== Self-Bias Q-point (J4) ===
Input: VDD=15.0 V, RD=2.0 kOhm, RS=1.0 kOhm, IDSS=8.0 mA, VP=-4.0 V
IDQ=2.000 mA, VGSQ=-2.000 V, VDSQ=9.000 V
VD=11.000 V, VS=2.000 V
Status: SATURATION
Message: Saturation condition satisfied (VDS >= VGS - VP).

=== Self-Bias Warning Case (J5) ===
Input: VDD=6.0 V, RD=2.0 kOhm, RS=1.0 kOhm, IDSS=8.0 mA, VP=-4.0 V
IDQ=2.000 mA, VGSQ=-2.000 V, VDSQ=0.000 V
VD=2.000 V, VS=2.000 V
Status: WARNING
Message: Shockley/saturation assumption not satisfied: VDSQ=0.000 V < VGSQ-VP=2.000 V. Model not applicable (possible ohmic/triode region) — not a reliable Q-point.
```

### `python3 src/plot_transfer.py`
```text
Saved: /Users/sukonrawatsukkeaw/Documents/jfet-analyzer/outputs/transfer_curve.png
Points: 201 (VGS from -4.0 V to 0 V)
Check: VGS=0V -> ID=8.000 mA, VGS=-2V -> ID=2.000 mA, VGS=-4V -> ID=0.000 mA
```

ไฟล์กราฟ: `outputs/transfer_curve.png` (แกนมีหน่วย `VGS (V)`, `ID (mA)`)

## Web UI check (เพิ่มตามคำขอผู้ใช้ — ใช้โมเดล/solver เดิม)
ทดสอบผ่าน Flask test client (`python3` + `PYTHONPATH=src`) วันที่ตรวจจริง:
- `GET /` -> 200 (หน้าเว็บโหลด)
- `POST /analyze` (J4: VDD=15,RD=2,RS=1,IDSS=8,VP=-4,VGS=-2) -> 200 และแสดง `ID=2.000 mA`, `IDQ=2.000 mA`, `VGSQ=-2.000 V`, `VDSQ=9.000 V`, `SATURATION`
- `POST /analyze` (J5: VDD=6) -> 200 และแสดง `VDSQ=0.000 V`, `WARNING`, `not a reliable Q-point`
- `POST /analyze` (J6a VP=+4) -> 200 พร้อมข้อความ error `VP must be < 0 ...`
- `POST /analyze` (J6b VGS=+1) -> 200 พร้อมข้อความ error `VGS > 0 is outside this lab...`

หมายเหตุ: เว็บเป็นชั้นแสดงผล (Flask) ที่เรียก `src/jfet_model.py` และ `src/self_bias.py` โดยไม่คัดลอกสมการ จึงให้ผลตรงกับ CLI/J1-J6

## สรุป
- ผ่านทุกกรณีที่ทดสอบ (J1-J6): ผลคำนวณตรงกับสมการอ้างอิง
- กรณี J5 แสดง WARNING ถูกต้อง (ไม่แสดง false success)
- กรณี input ผิดขอบเขต (J6) ถูก reject ด้วยข้อความชัดเจน
- เว็บ UI แสดงผลตรงกับโมเดลเดียวกัน (ทดสอบ J4/J5/J6 ผ่าน)
