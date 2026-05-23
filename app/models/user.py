import hashlib
import secrets
import sqlite3

from app.models.db import get_connection

# 密码加密方法
def _hash_password(password:str,salt:bytes) -> str:
	dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
	return dk.hex()

# 用户对象类
class UserRepository:
	# 创建用户方法
	@staticmethod
	def create_user(username:str,password:str) -> bool:
		salt = secrets.token_bytes(16)
		password_hash = _hash_password(password,salt)

		try:
			with get_connection() as conn:
				conn.execute("insert into users(username,password_hash,salt) values(?,?,?)",(username,password_hash,salt.hex()),)
			return True
		except sqlite3.IntegrityError:
			return False

	# 通过用户名检索用户信息的方法
	@staticmethod
	def get_user_by_username(username:str):
		with get_connection() as conn:
			row = conn.execute("select id,username,password_hash,salt from users where username = ?",(username,)).fetchone()
		return row
	
	# 验证用户名和密码的方法
	@staticmethod
	def verify_user(username:str,password:str) -> bool:
		row = UserRepository.get_user_by_username(username)
		if not row:
			return False

		salt = bytes.fromhex(row["salt"])
		return _hash_password(password,salt) == row["password_hash"]

	# 分页获取用户列表
	@staticmethod
	def get_users_list(page: int, limit: int):
		offset = (page - 1) * limit
		with get_connection() as conn:
			rows = conn.execute("SELECT id, username, create_at FROM users ORDER BY id DESC LIMIT ? OFFSET ?", (limit, offset)).fetchall()
			total = conn.execute("SELECT COUNT(1) as cnt FROM users").fetchone()["cnt"]
		return [dict(row) for row in rows], total

	# 删除单用户
	@staticmethod
	def delete_user(user_id: int) -> bool:
		with get_connection() as conn:
			conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
		return True

	# 批量删除用户
	@staticmethod
	def delete_users(user_ids: list) -> bool:
		if not user_ids: 
			return False
		placeholders = ",".join("?" * len(user_ids))
		with get_connection() as conn:
			conn.execute(f"DELETE FROM users WHERE id IN ({placeholders})", user_ids)
		return True

	# 修改用户
	@staticmethod
	def update_user(user_id: int, username: str, password: str = None) -> bool:
		try:
			with get_connection() as conn:
				if password:
					salt = secrets.token_bytes(16)
					password_hash = _hash_password(password, salt)
					conn.execute("UPDATE users SET username=?, password_hash=?, salt=? WHERE id=?", 
								 (username, password_hash, salt.hex(), user_id))
				else:
					conn.execute("UPDATE users SET username=? WHERE id=?", (username, user_id))
			return True
		except sqlite3.IntegrityError:
			return False
