from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, current_app
from flask_login import login_required, current_user
import os
from app import db
from app.models.jade import Jade
from app.models.article import Article
from app.models.question import Question
from app.models.identify_question import IdentifyQuestion
from app.models.answer_record import AnswerRecord
from app.config import allowed_file

# 创建蓝图
main_bp = Blueprint("main", __name__)

# 首页
@main_bp.route("/")
def index():
    """首页：展示热门文章、特色玉石、答题排行榜"""
    # 获取热门文章（按阅读量排序）
    hot_articles = Article.query.order_by(Article.views.desc()).limit(5).all()
    # 获取特色玉石
    hot_jades = Jade.query.limit(5).all()
    # 获取答题排行榜（按正确题数排序）
    from sqlalchemy import func
    # 解决循环导入，在使用时导入User模型
    from app.models.user import User
    ranking = db.session.query(
        User.username,
        func.count(AnswerRecord.id).label("total"),
        func.sum(func.cast(AnswerRecord.is_correct, db.Integer)).label("correct")
    ).join(AnswerRecord).group_by(User.id).order_by(func.sum(func.cast(AnswerRecord.is_correct, db.Integer)).desc()).limit(10).all()
    return render_template("main/index.html", hot_articles=hot_articles, hot_jades=hot_jades, ranking=ranking)

# 玉石基础页面
@main_bp.route("/jade-basics")
def jade_basics():
    """玉石基础页面：展示玉石类型、产地及相关文章"""
    # 按类型筛选玉石
    jade_type = request.args.get("type", "")
    if jade_type:
        jades = Jade.query.filter_by(type=jade_type).all()
    else:
        jades = Jade.query.all()
    # 获取对应分类文章
    articles = Article.query.filter_by(category="jade_basics").all()
    return render_template("main/jade_basics.html", jades=jades, articles=articles, current_type=jade_type)

# 文化历史页面
@main_bp.route("/culture-history")
def culture_history():
    """文化历史页面：展示不同年代的玉石及相关文章"""
    # 按年代筛选玉石
    era = request.args.get("era", "")
    if era:
        jades = Jade.query.filter_by(era=era).all()
    else:
        jades = Jade.query.all()
    # 获取对应分类文章
    articles = Article.query.filter_by(category="culture_history").all()
    return render_template("main/culture_history.html", jades=jades, articles=articles, current_era=era)

# 鉴赏指南页面
@main_bp.route("/appreciation")
def appreciation():
    """鉴赏指南页面：展示鉴赏文章及鉴别题目"""
    # 获取对应分类文章
    articles = Article.query.filter_by(category="appreciation").all()
    # 获取鉴别题目（前5题）
    identify_questions = IdentifyQuestion.query.limit(5).all()
    return render_template("main/appreciation.html", articles=articles, identify_questions=identify_questions)

# 文章详情页
@main_bp.route("/article/<int:id>")
def article_detail(id):
    """文章详情页：展示文章内容，增加阅读量"""
    article = Article.query.get_or_404(id)
    # 增加阅读量
    article.increment_views()
    # 新增：查询相关文章（同分类，排除当前文章，取4条）
    related_articles = Article.query.filter_by(category=article.category).filter(Article.id != article.id).limit(4).all()
    # 新增：判断当前用户是否收藏了该文章（优化收藏状态展示）
    is_collected = False
    if current_user.is_authenticated:
        from app.models.collection import Collection
        # 从用户收藏中筛选文章类型的收藏，判断是否包含当前文章
        is_collected = Collection.query.filter_by(
            user_id=current_user.id,
            article_id=article.id,
            collect_type="article"
        ).first() is not None
    # 传递相关文章和收藏状态给模板
    return render_template(
        "main/article_detail.html",
        article=article,
        related_articles=related_articles,
        is_collected=is_collected
    )

# 搜索功能
@main_bp.route("/search")
def search():
    """搜索功能：搜索玉石和文章"""
    keyword = request.args.get("keyword", "").strip()
    if not keyword:
        flash("Please enter a search keyword", "info")
        return redirect(url_for("main.index"))
    # 搜索玉石（名称、标签包含关键词）
    jades = Jade.query.filter(
        Jade.name.contains(keyword) | Jade.tags.contains(keyword)
    ).all()
    # 搜索文章（标题、内容包含关键词）
    articles = Article.query.filter(
        Article.title.contains(keyword) | Article.content.contains(keyword)
    ).all()
    return render_template("main/search_result.html", keyword=keyword, jades=jades, articles=articles)

# 答题游戏页面
@main_bp.route("/answer-game")
def answer_game():
    """答题游戏页面：展示不同难度的题目"""
    difficulty = request.args.get("difficulty", "basic")
    # 验证难度参数
    if difficulty not in ["basic", "advanced", "professional"]:
        difficulty = "basic"
    # 获取对应难度的题目（前10题）
    questions = Question.query.filter_by(difficulty=difficulty).limit(10).all()
    return render_template("main/answer_game.html", questions=questions, difficulty=difficulty)

# 答题提交（AJAX）
@main_bp.route("/answer-game/submit", methods=["POST"])
@login_required
def submit_answer():
    """提交答题答案（AJAX接口）"""
    data = request.get_json()
    # 验证参数
    if not data or "question_id" not in data or "user_answer" not in data:
        return jsonify({"status": "error", "message": "Missing parameters"}), 400
    # 获取题目
    question = Question.query.get(data["question_id"])
    if not question:
        return jsonify({"status": "error", "message": "Question not found"}), 404
    # 验证答案
    is_correct = (data["user_answer"] == question.correct_answer)
    # 保存答题记录
    level = data.get("level", "level1")
    record = AnswerRecord(
        user_id=current_user.id,
        question_id=question.id,
        user_answer=data["user_answer"],
        is_correct=is_correct,
        level=level
    )
    db.session.add(record)
    db.session.commit()
    # 返回结果
    return jsonify({
        "status": "success",
        "is_correct": is_correct,
        "correct_answer": question.correct_answer,
        "analysis": question.analysis or "No analysis available."
    })

# 鉴别游戏页面
@main_bp.route("/identify-game")
def identify_game():
    """鉴别游戏页面：展示玉石真伪鉴别题目"""
    # 获取鉴别题目（前10题）
    questions = IdentifyQuestion.query.limit(10).all()
    return render_template("main/identify_game.html", questions=questions)

# 鉴别提交（AJAX）
@main_bp.route("/identify-game/submit", methods=["POST"])
@login_required
def submit_identify():
    """提交鉴别答案（AJAX接口）"""
    data = request.get_json()
    # 验证参数
    if not data or "question_id" not in data or "user_answer" not in data:
        return jsonify({"status": "error", "message": "Missing parameters"}), 400
    # 获取题目
    question = IdentifyQuestion.query.get(data["question_id"])
    if not question:
        return jsonify({"status": "error", "message": "Question not found"}), 404
    # 转换用户答案为布尔值
    user_is_real = (data["user_answer"] == "real")
    is_correct = (user_is_real == question.is_real)
    # 增加题目访问量（需确保IdentifyQuestion模型有increment_views方法）
    if hasattr(question, "increment_views"):
        question.increment_views()
        db.session.commit()
    # 返回结果
    return jsonify({
        "status": "success",
        "is_correct": is_correct,
        "reason": question.reason,
        "knowledge_link": question.knowledge_link or url_for("main.appreciation")
    })

# 解决循环导入，统一在末尾导入相关模型
from app.models.user import User
from app.models.collection import Collection