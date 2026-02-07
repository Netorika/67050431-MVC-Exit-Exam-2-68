from models.database import get_db


class User:
	@staticmethod
	def get_all():
		db = get_db()
		users = db.execute("SELECT * FROM users ORDER BY user_id").fetchall()
		db.close()
		return users

	@staticmethod
	def get_by_id(user_id):
		db = get_db()
		user = db.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)).fetchone()
		db.close()
		return user

	@staticmethod
	def get_verifiers():
		db = get_db()
		users = db.execute("SELECT * FROM users WHERE role = 'verifier'").fetchall()
		db.close()
		return users
