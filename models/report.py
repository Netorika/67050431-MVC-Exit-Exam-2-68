from models.database import get_db


class Report:
	@staticmethod
	def get_by_rumour(rumour_id):
		db = get_db()
		reports = db.execute("""
			SELECT rp.*, u.name AS reporter_name
			FROM reports rp
			JOIN users u ON rp.reporter_id = u.user_id
			WHERE rp.rumour_id = ?
			ORDER BY rp.report_date DESC
		""", (rumour_id,)).fetchall()
		db.close()
		return reports

	@staticmethod
	def has_reported(reporter_id, rumour_id):
		db = get_db()
		row = db.execute(
			"SELECT 1 FROM reports WHERE reporter_id = ? AND rumour_id = ?",
			(reporter_id, rumour_id)
		).fetchone()
		db.close()
		return row is not None

	@staticmethod
	def create(reporter_id, rumour_id, report_type):
		db = get_db()
		db.execute("""
			INSERT INTO reports (reporter_id, rumour_id, report_date, report_type)
			VALUES (?, ?, date('now'), ?)
		""", (reporter_id, rumour_id, report_type))
		db.commit()
		db.close()
