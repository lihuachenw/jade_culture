from datetime import datetime
from app import db

class AnswerRecord(db.Model):
    """答题记录模型"""
    __tablename__ = "answer_records"

    # 字段定义
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    question_id = db.Column(db.Integer, db.ForeignKey("questions.id"), nullable=False, index=True)
    user_answer = db.Column(db.String(10), nullable=False)  # 用户答案
    is_correct = db.Column(db.Boolean, nullable=False, index=True)  # 是否正确
    answer_time = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    level = db.Column(db.String(20), default="level1", index=True)  # 所属关卡

    # 魔法方法
    def __repr__(self):
        return f"<AnswerRecord {self.id} (User: {self.user_id}, Q: {self.question_id})>"