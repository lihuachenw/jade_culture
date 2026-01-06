from datetime import datetime
from app import db

class Jade(db.Model):
    """玉石信息模型"""
    __tablename__ = "jades"

    # 字段定义
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, index=True)  # 玉石名称
    type = db.Column(db.String(50), nullable=False, index=True)  # 类型：Nephrite/Jadeite/Hetian Jade等
    origin = db.Column(db.String(50), nullable=False)  # 产地：Xinjiang/Myanmar等
    era = db.Column(db.String(50), index=True)  # 所属年代：Qing Dynasty等
    description = db.Column(db.Text, nullable=False)  # 详细描述
    image_url = db.Column(db.String(255), nullable=False)  # 图片URL
    tags = db.Column(db.String(200))  # 标签，逗号分隔：nephrite,qing,pendant
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关联关系：玉石-收藏（一对多）
    collections = db.relationship("Collection", backref="jade", lazy=True)

    # 魔法方法
    def __repr__(self):
        return f"<Jade {self.name} ({self.id})>"