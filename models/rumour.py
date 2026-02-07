from models.database import get_db

PANIC_THRESHOLD = 5  # ถ้ารายงานถึง 5 ครั้ง เปลี่ยนเป็น panic


class Rumour:
	@staticmethod
	def get_all(sort_by='report_count'):
		db = get_db()
		if sort_by == 'credibility':
			order = "r.credibility_score DESC"
		else:
			order = "report_count DESC"
		query = f"""
			SELECT r.*, COALESCE(cnt.report_count, 0) AS report_count
			FROM rumours r
			LEFT JOIN (
				SELECT rumour_id, COUNT(*) AS report_count
				FROM reports
				GROUP BY rumour_id
			) cnt ON r.rumour_id = cnt.rumour_id
			ORDER BY {order}
		"""
		rumours = db.execute(query).fetchall()
		db.close()
		return rumours

	@staticmethod
	def get_by_id(rumour_id):
		db = get_db()
		rumour = db.execute("""
			SELECT r.*, COALESCE(cnt.report_count, 0) AS report_count
			FROM rumours r
			LEFT JOIN (
				SELECT rumour_id, COUNT(*) AS report_count
				FROM reports
				GROUP BY rumour_id
			) cnt ON r.rumour_id = cnt.rumour_id
			WHERE r.rumour_id = ?
		""", (rumour_id,)).fetchone()
		db.close()
		return rumour

	@staticmethod
	def get_panic_rumours():
		db = get_db()
		rumours = db.execute("""
			SELECT r.*, COALESCE(cnt.report_count, 0) AS report_count
			FROM rumours r
			LEFT JOIN (
				SELECT rumour_id, COUNT(*) AS report_count
				FROM reports
				GROUP BY rumour_id
			) cnt ON r.rumour_id = cnt.rumour_id
			WHERE r.status = 'panic'
			ORDER BY report_count DESC
		""").fetchall()
		db.close()
		return rumours

	@staticmethod
	def get_verified_rumours():
		db = get_db()
		rumours = db.execute("""
			SELECT r.*, COALESCE(cnt.report_count, 0) AS report_count
			FROM rumours r
			LEFT JOIN (
				SELECT rumour_id, COUNT(*) AS report_count
				FROM reports
				GROUP BY rumour_id
			) cnt ON r.rumour_id = cnt.rumour_id
			WHERE r.verification IS NOT NULL
			ORDER BY r.rumour_id
		""").fetchall()
		db.close()
		return rumours

	@staticmethod
	def update_status(rumour_id):
		db = get_db()
		count = db.execute(
			"SELECT COUNT(*) as cnt FROM reports WHERE rumour_id = ?", (rumour_id,)
		).fetchone()['cnt']
		if count >= PANIC_THRESHOLD:
			db.execute("UPDATE rumours SET status = 'panic' WHERE rumour_id = ? AND status = 'normal'",
						(rumour_id,))
			db.commit()
		db.close()

	@staticmethod
	def verify(rumour_id, verification):
		db = get_db()
		db.execute("UPDATE rumours SET verification = ? WHERE rumour_id = ?",
					(verification, rumour_id))
		db.commit()
		db.close()

	@staticmethod
	def create(rumour_id, title, source, credibility_score):
		db = get_db()
		db.execute("""
			INSERT INTO rumours (rumour_id, title, source, created_date, credibility_score, status)
			VALUES (?, ?, ?, date('now'), ?, 'normal')
		""", (rumour_id, title, source, credibility_score))
		db.commit()
		db.close()
