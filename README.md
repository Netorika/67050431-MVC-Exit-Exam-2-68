# Rumor Tracking System (ระบบติดตามข่าวลือบนสื่อสังคมออนไลน์) ข้อที่ 1 ครับ

โปรแกรมแบบ MVC (Model–View–Controller) สําหรับระบบติดตามข่าวลือบนสื่อสังคมออนไลน์ (Rumor Tracking System) ซึ่งใช้เพื่อตรวจสอบข่าวลือก่อนจะลุกลามกลายเป็นความตื่นตระหนกใน
สังคม

## วิธีติดตั้ง

```bash
pip install -r requirement.txt
python init_db.py	  
python app.py		  #http://127.0.0.1:5000
```

## โครงสร้างไฟล์ MVC

```
├── app.py						  # รันเซิร์ฟเวอร์ Flask
├── init_db.py					  # สร้างข้อมูลจำลอง สคริปต์สร้างฐานข้อมูลและข้อมูลตัวอย่าง
├── requirements.txt			  # dependencie
│
├── models/						 # ===== MODEL =====
│	├── database.py				 # การเชื่อมต่อ SQLite
│	├── rumour.py				 # Model ข่าวลือ (query, update status, verify)
│	├── report.py				 # Model รายงาน (query, create, ตรวจซ้ำ)
│	└── user.py					 # Model ผู้ใช้งาน (query)
│
├── controllers/				 # ===== CONTROLLER =====
│	└── rumour_controller.py	 # Routes ทั้งหมด + business rule validation
│
└── views/templates/			 # ===== VIEW (3 หน้าแยกกัน) =====
	├── base.html				 # Layout หลัก (navbar, styles)
	├── rumour_list.html		 # หน้ารวมข่าวลือ
	├── rumour_detail.html		 # หน้ารายละเอียดข่าวลือ
	└── summary.html			 # หน้าสรุปผล
```

## MVC

- **Model** (`models/`) — จัดการข้อมูลและ business logic ทั้งหมด เช่น query ข่าวลือ, อัปเดตสถานะ panic
- **View** (`views/templates/`) — Template HTML ใช้สำหรับแสดงผล
- **Controller** (`controllers/rumour_controller.py`) — จัดการ request ของผู้ใช้, เรียก Model จาก DB, ตรวจสอบ business rules แล้วแสดงผลใน View

## DB (3 Tables)

| ตาราง | คำอธิบาย |
|---|---|
| `users` | ผู้ใช้งาน — user_id, name, role (user / verifier) |
| `rumours` | ข่าวลือ — rumour_id (8 หลัก), title, source, created_date, credibility_score, status (normal / panic), verification (true / false / null) |
| `reports` | การรายงาน — report_id, reporter_id, rumour_id, report_date, report_type (distortion / incitement / misinformation) พร้อม UNIQUE(reporter_id, rumour_id) |

## Routes/Actions

| Route | Method | Action |
|---|---|---|
| `/` | GET | หน้ารวมข่าวลือ — แสดงข่าวลือทั้งหมด เรียงตามจำนวนรายงาน หรือ คะแนนความน่าเชื่อถือ |
| `/rumour/<id>` | GET | หน้ารายละเอียดข่าวลือ — รายละเอียด, รายการรายงาน, ฟอร์มรายงาน/ตรวจสอบ |
| `/rumour/<id>/report` | POST | รายงานข่าวลือ — ตรวจสอบซ้ำ + verified แล้วรายงานไม่ได้ + auto panic |
| `/rumour/<id>/verify` | POST | ตรวจสอบข่าวลือ — ยืนยันว่าข้อมูลจริงหรือเท็จ |
| `/summary` | GET | หน้าสรุปผล — แสดงข่าว panic และข่าวที่ตรวจสอบแล้ว |

## Business Rules

1. ผู้ใช้ 1 คนรายงานข่าวลือเดียวกันซ้ำไม่ได้
2. เมื่อจำนวนรายงานถึง 5 ครั้ง สถานะจะเปลี่ยนเป็น "panic" อัตโนมัติ
3. ข่าวลือที่ถูกตรวจสอบแล้ว (verified) จะไม่สามารถถูกรายงานเพิ่มได้
4. การเปลี่ยนแปลงสถานะสะท้อนในหน้าสรุปผลทันที

## ข้อมูลตัวอย่าง

- ผู้ใช้งาน: 12 คน (10 user + 2 verifier)
- ข่าวลือ: 10 ข่าว (4 panic, 6 normal; มีทั้ง verified true, false และยังไม่ตรวจสอบ)
- รายงาน: 34 รายการ
