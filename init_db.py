import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rumor_tracking.db')


def init_database():
	if os.path.exists(DB_PATH):
		os.remove(DB_PATH)

	conn = sqlite3.connect(DB_PATH)
	conn.execute("PRAGMA foreign_keys = ON")
	cursor = conn.cursor()

	# สร้าง table users
	cursor.execute("""
		CREATE TABLE users (
			user_id	 INTEGER PRIMARY KEY,
			name		TEXT NOT NULL,
			role		TEXT NOT NULL CHECK(role IN ('user', 'verifier'))
		)
	""")

	# สร้าง table rumours (rumour_id เลข 8 หลัก ไม่ขึ้นต้นด้วย 0)
	cursor.execute("""
		CREATE TABLE rumours (
			rumour_id		 INTEGER PRIMARY KEY CHECK(rumour_id >= 10000000 AND rumour_id <= 99999999),
			title			 TEXT NOT NULL,
			source			TEXT NOT NULL,
			created_date	  TEXT NOT NULL,
			credibility_score REAL NOT NULL CHECK(credibility_score >= 0 AND credibility_score <= 100),
			status			TEXT NOT NULL DEFAULT 'normal' CHECK(status IN ('normal', 'panic')),
			verification	  TEXT CHECK(verification IN ('true', 'false', NULL))
		)
	""")

	# สร้าง table reports (UNIQUE reporter_id + rumour_id กัน user รายงานซ้ำ)
	cursor.execute("""
		CREATE TABLE reports (
			report_id	INTEGER PRIMARY KEY AUTOINCREMENT,
			reporter_id  INTEGER NOT NULL,
			rumour_id	INTEGER NOT NULL,
			report_date  TEXT NOT NULL,
			report_type  TEXT NOT NULL CHECK(report_type IN ('distortion', 'incitement', 'misinformation')),
			FOREIGN KEY (reporter_id) REFERENCES users(user_id),
			FOREIGN KEY (rumour_id) REFERENCES rumours(rumour_id),
			UNIQUE(reporter_id, rumour_id)
		)
	""")

	# ข้อมูลจำลอง users 12 คน (AI ล้วน 😭)
	users = [
		(1, 'สมชาย ใจดี', 'user'),
		(2, 'สมหญิง รักสงบ', 'user'),
		(3, 'วิชัย ตรวจจริง', 'verifier'),
		(4, 'ประภา สว่าง', 'user'),
		(5, 'กมล แก้วใส', 'user'),
		(6, 'นภา ท้องฟ้า', 'user'),
		(7, 'อนันต์ ยิ่งใหญ่', 'verifier'),
		(8, 'จิรา เพียรทำ', 'user'),
		(9, 'ธนา มั่งมี', 'user'),
		(10, 'ปิยะ รักเรียน', 'user'),
		(11, 'ศิริ มงคล', 'user'),
		(12, 'พิมพ์ สวยงาม', 'user'),
	]
	cursor.executemany("INSERT INTO users VALUES (?, ?, ?)", users)

	# ข้อมูลจำลอง rumours 10 ข่าว (มีทั้ง panic และ normal)
	rumours = [
		(10000001, 'น้ำประปาจะหยุดไหลทั่วกรุงเทพ 3 วัน', 'Facebook', '2025-01-10', 15.0, 'panic', None),
		(10000002, 'พบสารปนเปื้อนในน้ำดื่มยี่ห้อดัง', 'Twitter', '2025-01-12', 25.0, 'panic', 'false'),
		(10000003, 'รัฐบาลจะเก็บภาษีอากาศหายใจ', 'LINE', '2025-01-15', 5.0, 'normal', None),
		(10000004, 'สัญญาณ 5G ทำให้เกิดโรคระบาด', 'Facebook', '2025-01-18', 10.0, 'panic', 'false'),
		(10000005, 'แผ่นดินไหวขนาด 8.0 จะเกิดในไทยสัปดาห์หน้า', 'Twitter', '2025-01-20', 8.0, 'normal', None),
		(10000006, 'ธนาคารแห่งประเทศไทยจะยกเลิกเงินบาท', 'LINE', '2025-02-01', 3.0, 'normal', None),
		(10000007, 'อาหารเสริมชนิดใหม่รักษามะเร็งได้', 'Facebook', '2025-02-05', 12.0, 'normal', 'false'),
		(10000008, 'น้ำมันจะลดราคาเหลือลิตรละ 10 บาท', 'Twitter', '2025-02-08', 20.0, 'normal', None),
		(10000009, 'ค้นพบวัคซีนป้องกันไข้หวัดใหญ่สายพันธุ์ใหม่', 'กระทรวงสาธารณสุข', '2025-02-10', 75.0, 'normal', 'true'),
		(10000010, 'ห้างสรรพสินค้าดังจะปิดตัว 50 สาขา', 'LINE', '2025-02-12', 30.0, 'panic', None),
	]
	cursor.executemany("INSERT INTO rumours VALUES (?, ?, ?, ?, ?, ?, ?)", rumours)

	# ข้อมูลจำลอง reports
	reports = [
		(1, 10000001, '2025-01-11', 'misinformation'),
		(2, 10000001, '2025-01-11', 'incitement'),
		(4, 10000001, '2025-01-12', 'misinformation'),
		(5, 10000001, '2025-01-12', 'distortion'),
		(6, 10000001, '2025-01-13', 'incitement'),
		(8, 10000001, '2025-01-13', 'misinformation'),
		(1, 10000002, '2025-01-13', 'misinformation'),
		(2, 10000002, '2025-01-13', 'distortion'),
		(4, 10000002, '2025-01-14', 'misinformation'),
		(5, 10000002, '2025-01-14', 'incitement'),
		(9, 10000002, '2025-01-15', 'misinformation'),
		(1, 10000003, '2025-01-16', 'distortion'),
		(6, 10000003, '2025-01-17', 'misinformation'),
		(1, 10000004, '2025-01-19', 'misinformation'),
		(2, 10000004, '2025-01-19', 'misinformation'),
		(4, 10000004, '2025-01-20', 'incitement'),
		(5, 10000004, '2025-01-20', 'misinformation'),
		(6, 10000004, '2025-01-21', 'distortion'),
		(8, 10000004, '2025-01-21', 'misinformation'),
		(9, 10000004, '2025-01-22', 'incitement'),
		(2, 10000005, '2025-01-21', 'incitement'),
		(10, 10000005, '2025-01-22', 'distortion'),
		(11, 10000005, '2025-01-22', 'misinformation'),
		(1, 10000007, '2025-02-06', 'misinformation'),
		(2, 10000007, '2025-02-06', 'distortion'),
		(5, 10000007, '2025-02-07', 'misinformation'),
		(10, 10000007, '2025-02-07', 'misinformation'),
		(4, 10000009, '2025-02-11', 'distortion'),
		(1, 10000010, '2025-02-13', 'incitement'),
		(2, 10000010, '2025-02-13', 'distortion'),
		(5, 10000010, '2025-02-14', 'misinformation'),
		(8, 10000010, '2025-02-14', 'incitement'),
		(9, 10000010, '2025-02-15', 'distortion'),
		(11, 10000010, '2025-02-15', 'misinformation'),
	]
	cursor.executemany("INSERT INTO reports (reporter_id, rumour_id, report_date, report_type) VALUES (?, ?, ?, ?)", reports)

	conn.commit()
	conn.close()
	print(f"สร้าง DB เรียบร้อย: {DB_PATH}")
	print(f"  users: {len(users)}, rumours: {len(rumours)}, reports: {len(reports)}")


if __name__ == '__main__':
	init_database()
