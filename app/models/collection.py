# app/models/collection.py
from datetime import datetime
from app import db

class Collection(db.Model):
    """收藏模型（用户收藏玉石/文章）"""
    __tablename__ = "collections"

    # 字段定义
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)  # 关联用户表（users是User的表名）
    jade_id = db.Column(db.Integer, db.ForeignKey("jades.id"), nullable=True)   # 关联玉石表（jades是Jade的表名）
    article_id = db.Column(db.Integer, db.ForeignKey("articles.id"), nullable=True)  # 关联文章表（articles是Article的表名）
    collect_type = db.Column(db.String(20), nullable=False)  # 收藏类型：jade/article（区分收藏的是玉石还是文章）
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 【可选】业务约束：确保jade_id和article_id不同时为空/同时有值（二选一）
    __table_args__ = (
        db.CheckConstraint(
            "(jade_id IS NOT NULL AND article_id IS NULL) OR (jade_id IS NULL AND article_id IS NOT NULL)",
            name="check_collection_type_constraint"
        ),
    )

    # 魔法方法
    def __repr__(self):
        return f"<Collection user:{self.user_id} type:{self.collect_type} id:{self.jade_id or self.article_id}>"