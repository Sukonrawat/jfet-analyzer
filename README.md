# JFET Analyzer (Lab 05)

โปรเจกต์เดี่ยวรายวิชา ENG29 2121 (2/2569) — วิเคราะห์ N-channel JFET แบบ DC
เรื่อง **Transfer Characteristic** และ **Self-Bias Q-point** ด้วย Python

> งานนี้เป็นโปรเจกต์ใหม่ ไม่ได้ต่อจาก BJT Simulator (Lab 2–4)

## สิ่งที่โปรแกรมทำได้
- คำนวณค่า `ID` จากสมการ Shockley: `ID = IDSS * (1 - VGS/VP)^2`
- สร้างกราฟ Transfer Curve (`ID (mA)` vs `VGS (V)`) พร้อมแกนและหน่วย
- หาจุดทำงาน Self-Bias (`IDQ`, `VGSQ`, `VDSQ`) และตรวจเงื่อนไข Saturation
- แจ้ง Warning/Error เมื่อค่าอยู่นอกช่วงโมเดล (เช่น `VGS > 0`, `VGS <= VP`, `VDS` ไม่ถึงเงื่อนไข)

## โครงสร้าง
```text
jfet-analyzer/
├── README.md
├── .gitignore
├── src/
│   ├── jfet_model.py    # Transfer model + สร้างข้อมูลกราฟ
│   ├── self_bias.py     # Self-bias solver + region check
│   ├── plot_transfer.py # รันแล้วสร้างกราฟ transfer_curve.png
│   └── main.py          # CLI ตัวอย่างรัน transfer + self-bias
├── docs/
│   ├── ideas.md         # ไอเดียก่อนใช้ AI + AI review
│   ├── design.md        # Requirements, contract, diagram
│   └── validation.md    # ตารางตรวจสอบ J1-J6
└── outputs/
    └── transfer_curve.png
```

## ต้องมีอะไร
- Python 3.10+ (ทดสอบด้วย Python 3.14)
- `matplotlib` สำหรับกราฟ

ตรวจ/ติดตั้ง:
```bash
python3 --version
python3 -c "import matplotlib; print(matplotlib.__version__)"
python3 -m pip install matplotlib   # ถ้ายังไม่มี
```

## วิธีรัน

### 1) สร้างกราฟ Transfer Curve
```bash
python3 src/plot_transfer.py
```
ผลลัพธ์: สร้างไฟล์ `outputs/transfer_curve.png` (IDSS=8 mA, VP=-4 V)

### 2) รันตัวอย่าง Self-Bias + Transfer summary
```bash
python3 src/main.py
```

ตัวอย่าง Input (ใน `src/main.py`):
- Transfer: `IDSS=8 mA, VP=-4 V`
- Self-bias: `VDD=15 V, RD=2 kΩ, RS=1 kΩ, IDSS=8 mA, VP=-4 V`

ตัวอย่าง Output ที่ควรเห็น:
```text
=== JFET Transfer (N-channel) ===
IDSS=8.0 mA, VP=-4.0 V
VGS=0.0 V -> ID=8.000 mA
VGS=-2.0 V -> ID=2.000 mA
VGS=-4.0 V -> ID=0.000 mA

=== Self-Bias Q-point ===
IDQ=2.000 mA, VGSQ=-2.000 V, VDSQ=9.000 V
Status: SATURATION (model valid)
```

เมื่อเปลี่ยนเป็น `VDD=6 V` (กรณี J5) โปรแกรมจะแสดง Warning ว่าไม่ผ่านเงื่อนไข Saturation

## หมายเหตุทางวิศวกรรม
- ใช้สัญลักษณ์ `VP = VGS(off) < 0` สำหรับ N-channel JFET
- ช่วงที่ใช้ Shockley: `VP <= VGS <= 0`
- `VGS <= VP` ถือเป็น cutoff (`ID ~ 0`)
- `VGS > 0` อยู่นอกขอบเขต Lab นี้ (ไม่ใช้สมการกำลังสองต่อ)
- Self-bias ใช้ `IG ~ 0`, `VG ~ 0`, `VGS = -ID*RS`, `VDS = VDD - ID*(RD+RS)`
- เงื่อนไข Saturation ที่ตรวจ: `VDS >= VGS - VP`

## หลักฐานตรวจสอบ
ดู `docs/validation.md` (กรณี J1-J6) และรูป `outputs/transfer_curve.png`
