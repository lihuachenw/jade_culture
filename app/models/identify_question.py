from datetime import datetime
from app import db

class IdentifyQuestion(db.Model):
    """鉴别模拟题目模型（玉石真伪鉴别）"""
    __tablename__ = "identify_questions"

    # 字段定义
    id = db.Column(db.Integer, primary_key=True)
    image_url = db.Column(db.String(255), nullable=False)  # 玉石/仿品图片URL
    is_real = db.Column(db.Boolean, nullable=False, index=True)  # 是否为真品
    reason = db.Column(db.Text, nullable=False)  # 鉴别依据
    knowledge_link = db.Column(db.String(255))  # 关联知识点链接（文章/页面）
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    views = db.Column(db.Integer, default=0)  # 访问量

    # 方法：增加访问量
    def increment_views(self):
        self.views += 1
        db.session.commit()

    # 魔法方法
    def __repr__(self):
        return f"<IdentifyQuestion {self.id} (Real: {self.is_real})>"