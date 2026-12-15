# JFET Analyzer (Lab 05)

โปรเจกต์เดี่ยวรายวิชา ENG29 2121 (2/2569) — วิเคราะห์ N-channel JFET แบบ DC
เรื่อง **Transfer Characteristic** และ **Self-Bias Q-point** ด้วย Python

> งานนี้เป็นโปรเจกต์ใหม่ ไม่ได้ต่อจาก BJT Simulator (Lab 2–4)

## สิ่งที่โปรแกรมทำได้
- คำนวณค่า `ID` จากสมการ Shockley: `ID = IDSS * (1 - VGS/VP)^2`
- สร้างกราฟ Transfer Curve (`ID (mA)` vs `VGS (V)`) พร้อมแกนและหน่วย และทำเครื่องหมายจุด Q-point พร้อมสถานะ (`SATURATION` / `WARNING`)
- หาจุดทำงาน Self-Bias (`IDQ`, `VGSQ`, `VDSQ`) และตรวจเงื่อนไข Saturation
- แจ้ง Warning/Error เมื่อค่าอยู่นอกช่วงโมเดล (เช่น `VGS > 0`, `VGS <= VP`, `VDS` ไม่ถึงเงื่อนไข)

## โครงสร้าง
```text
jfet-analyzer/
├── README.md
├── .gitignore
├── src/
│   ├── jfet_model.py    # Transfer model + สร้างข้อมูลกราฟ (Shockley)
│   ├── self_bias.py     # Self-bias solver + region/saturation check
│   ├── plot_transfer.py # สร้างกราฟ + จุด Q-point (เรียก model/solver)
│   ├── main.py          # CLI ตัวอย่างรัน transfer + self-bias
│   └── web_app.py       # Flask web UI (เรียก model/solver เดิม ไม่คัดลอกสมการ)
├── tests/
│   ├── test_plot_transfer.py # ตรวจจุด Q และ annotation บนกราฟ
│   └── test_web_qpoint.py    # ตรวจข้อความ Q-point ในเว็บ
├── templates/
│   └── index.html       # หน้าเว็บแสดง input/result/plot/warning
├── static/
│   └── style.css
├── docs/
│   ├── ideas.md         # ไอเดียก่อนใช้ AI + AI review
│   ├── design.md        # Requirements, contract, diagram
│   ├── plan.md          # แผนทำงานทีละขั้น (writing-plans)
│   └── validation.md    # ตารางตรวจสอบ J1-J6 + web check
└── outputs/
    └── transfer_curve.png
```

## ต้องมีอะไร
- Python 3.10+ (ทดสอบด้วย Python 3.14 บน macOS และ 3.12.7 บน Windows)
- `matplotlib` สำหรับกราฟ, `flask` สำหรับเว็บ (ไม่บังคับใน Lab 5)

> **Windows:** ถ้า `python3` ไม่มี ให้ใช้ `python` แทนทุกคำสั่งด้านล่าง

ตรวจ/ติดตั้ง:
```bash
python3 --version
python3 -c "import matplotlib; print(matplotlib.__version__)"
python3 -m pip install -r requirements.txt
# หรืออย่างน้อย: python3 -m pip install matplotlib flask
```

## วิธีรัน

### 1) เว็บแอป (แนะนำสำหรับใช้งาน/เดโม)
```bash
python3 src/web_app.py
```
แล้วเปิด `http://127.0.0.1:5005`  
เว็บนี้เรียกใช้โมเดลเดียวกับ CLI (`src/jfet_model.py`, `src/self_bias.py`) ไม่มีการคัดลอกสมการซ้ำ

### 2) สร้างกราฟ Transfer Curve (CLI)
```bash
python3 src/plot_transfer.py
```
ผลลัพธ์: สร้างไฟล์ `outputs/transfer_curve.png` (IDSS=8 mA, VP=-4 V)

### 3) รันตัวอย่าง Self-Bias + Transfer summary (CLI)
```bash
python3 src/main.py
```

### 4) รันชุดทดสอบ (stdlib unittest)
```bash
python3 -m unittest discover -s tests -v
```

ตัวอย่าง Input (ใน `src/main.py`):
- Transfer: `IDSS=8 mA, VP=-4 V`
- Self-bias: `VDD=15 V, RD=2 kΩ, RS=1 kΩ, IDSS=8 mA, VP=-4 V`

ตัวอย่าง Output ที่ควรเห็น (ค่ามาจากโมเดล/solver ไม่ได้ hardcode ในหน้าเว็บ):
```text
=== JFET Transfer (N-channel) ===
IDSS=8.0 mA, VP=-4.0 V
VGS=0.0 V -> ID=8.000 mA
VGS=-2.0 V -> ID=2.000 mA
VGS=-4.0 V -> ID=0.000 mA

=== Self-Bias Q-point (J4) ===
IDQ=2.000 mA, VGSQ=-2.000 V, VDSQ=9.000 V
Status: SATURATION (model valid)
```

คำสั่ง `python3 src/plot_transfer.py` จะพิมพ์บรรทัดเพิ่มว่า
`Q-point on plot: VGSQ=-2.000 V, IDQ=2.000 mA, status=SATURATION`
และทำเครื่องหมายจุดนั้นบนกราฟด้วยค่า/สถานะจาก solver

เมื่อเปลี่ยนเป็น `VDD=6 V` (กรณี J5) โปรแกรมจะแสดง Warning ว่าไม่ผ่านเงื่อนไข Saturation

## หมายเหตุทางวิศวกรรม
- ใช้สัญลักษณ์ `VP = VGS(off) < 0` สำหรับ N-channel JFET
- ช่วงที่ใช้ Shockley: `VP <= VGS <= 0`
- `VGS <= VP` ถือเป็น cutoff (`ID ~ 0`)
- `VGS > 0` อยู่นอกขอบเขต Lab นี้ (ไม่ใช้สมการกำลังสองต่อ)
- Self-bias ใช้ `IG ~ 0`, `VG ~ 0`, `VGS = -ID*RS`, `VDS = VDD - ID*(RD+RS)`
- เงื่อนไข Saturation ที่ตรวจ: `VDS >= VGS - VP`
- กราฟเป็นหลักฐานประกอบที่แสดงจุด Q จาก solver พร้อมสถานะ **ไม่ใช้ภาพกราฟแทนการคำนวณอ้างอิง** — ดูสมการและตาราง Expected/Observed ใน `docs/validation.md`

## หลักฐานตรวจสอบ
ดู `docs/validation.md` (กรณี J1-J6) และรูป `outputs/transfer_curve.png`
