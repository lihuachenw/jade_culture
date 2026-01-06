from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db

class User(UserMixin, db.Model):
    """用户模型"""
    __tablename__ = "users"

    # 字段定义
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    email = db.Column(db.String(100), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    avatar = db.Column(db.String(255), default="/static/images/avatar_default.jpg")
    bio = db.Column(db.Text, default="This user hasn't written anything yet.")
    role = db.Column(db.Enum("user", "admin"), default="user", nullable=False)  # 角色：普通用户/管理员
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关联关系：用户-答题记录（一对多）
    answer_records = db.relationship("AnswerRecord", backref="user", lazy=True, cascade="all, delete-orphan")
    # 关联关系：用户-收藏（一对多）
    collections = db.relationship("Collection", backref="user", lazy=True, cascade="all, delete-orphan")

    # 方法：设置密码（加密）
    def set_password(self, password: str) -> None:
        """加密并存储密码"""
        self.password_hash = generate_password_hash(password, method="pbkdf2:sha256")

    # 方法：验证密码
    def check_password(self, password: str) -> bool:
        """验证密码是否正确"""
        return check_password_hash(self.password_hash, password)

    # 魔法方法：字符串表示
    def __repr__(self):
        return f"<User {self.username} ({self.id})>"