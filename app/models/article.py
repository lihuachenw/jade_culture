from datetime import datetime
from app import db

class Article(db.Model):
    """文章模型（知识内容）"""
    __tablename__ = "articles"

    # 字段定义
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False, index=True)  # 文章标题
    category = db.Column(db.String(50), nullable=False, index=True)  # 分类：jade_basics/culture_history/appreciation
    content = db.Column(db.Text, nullable=False)  # 文章内容（富文本）
    cover_url = db.Column(db.String(255), nullable=False)  # 封面图片URL
    views = db.Column(db.Integer, default=0, index=True)  # 阅读量
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关联关系：文章-收藏（一对多）
    collections = db.relationship("Collection", backref="article", lazy=True)

    # 方法：增加阅读量
    def increment_views(self):
        self.views += 1
        db.session.commit()

    # 魔法方法
    def __repr__(self):
        return f"<Article {self.title} ({self.id})>"