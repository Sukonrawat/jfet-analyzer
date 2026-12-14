# Implementation Plan (small steps) — JFET Analyzer

(เขียนตามแนว writing-plans: แบ่งงานเล็ก ตรวจทีละขั้น)

1. **Lock scope/docs first**
   - ยืนยัน `docs/ideas.md` (Before AI + AI Review) และ `docs/design.md` (FR/NFR/AC/contract/diagram + approved)
2. **Transfer model (Step 5)**
   - เขียน `src/jfet_model.py`: validate params, Shockley `ID(VGS)`, curve points VP→0
   - เขียน `src/plot_transfer.py`: สร้าง `outputs/transfer_curve.png` (แกนมีหน่วย)
   - รันจริง: `python3 src/plot_transfer.py` ตรวจ J1-J3
3. **Self-bias solver (Step 6)**
   - เขียน `src/self_bias.py`: quadratic + เลือกราก physical (`VP<=VGS<=0`) + ตรวจ `VDS>=VGS-VP`
   - เขียน `src/main.py`: demo J4/J5
   - รันจริง: `python3 src/main.py` ตรวจ J4-J5/J6
4. **Web interface (ตามที่ผู้ใช้ร้องขอ เพิ่มบนโมเดลเดิม)**
   - เพิ่ม `src/web_app.py` + `templates/index.html` + `static/style.css`
   - เว็บเรียก `jfet_model.py`/`self_bias.py` โดยไม่คัดลอกสมการ
   - รันทดสอบด้วย Flask test client (J4/J5/J6) และรันเซิร์ฟเวอร์จริง
5. **Verification + docs**
   - บันทึกผลจริงลง `docs/validation.md` (J1-J6)
   - อัปเดต `README.md` คำสั่งรัน CLI + เว็บ
6. **Commit/Push**
   - `git add` เฉพาะไฟล์โปรเจกต์, commit, push ไป GitHub
