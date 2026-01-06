from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
import os
from functools import wraps
from app import db
from app.models.user import User
from app.models.article import Article
from app.models.question import Question
from app.models.identify_question import IdentifyQuestion
from app.forms.admin_forms import ArticleForm, QuestionForm, IdentifyQuestionForm, UserManageForm
from app.config import allowed_file

# 创建蓝图
admin_bp = Blueprint("admin", __name__)

# 管理员权限装饰器
def admin_required(f):
    """自定义装饰器：验证用户是否为管理员"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if current_user.role != "admin":
            flash("You do not have administrator privileges!", "danger")
            return redirect(url_for("main.index"))
        return f(*args, **kwargs)
    return decorated_function

# 管理员面板
@admin_bp.route("/dashboard")
@login_required
@admin_required
def dashboard():
    """管理员面板：数据统计和可视化"""
    # 统计数据
    from sqlalchemy import func
    user_count = User.query.count()
    article_count = Article.query.count()
    question_count = Question.query.count()
    identify_count = IdentifyQuestion.query.count()
    answer_count = AnswerRecord.query.count()
    # 按分类统计文章
    article_category_stats = db.session.query(
        Article.category,
        func.count(Article.id).label("count")
    ).group_by(Article.category).all()
    # 按难度统计题目
    question_difficulty_stats = db.session.query(
        Question.difficulty,
        func.count(Question.id).label("count")
    ).group_by(Question.difficulty).all()
    return render_template(
        "admin/dashboard.html",
        user_count=user_count,
        article_count=article_count,
        question_count=question_count,
        identify_count=identify_count,
        answer_count=answer_count,
        article_category_stats=article_category_stats,
        question_difficulty_stats=question_difficulty_stats
    )

# 文章管理
@admin_bp.route("/article-manage", methods=["GET", "POST"])
@login_required
@admin_required
def article_manage():
    """文章管理：添加、编辑、删除文章"""
    form = ArticleForm()
    # 编辑文章的初始数据
    edit_article = None
    article_id = request.args.get("edit")
    if article_id:
        edit_article = Article.query.get(article_id)
        if edit_article:
            # 初始化表单数据
            form.title.data = edit_article.title
            form.category.data = edit_article.category
            form.content.data = edit_article.content
            # 编辑时封面可选
            form.cover.validators = []
    # 表单提交
    if form.validate_on_submit():
        if edit_article:
            # 更新文章
            edit_article.title = form.title.data
            edit_article.category = form.category.data
            edit_article.content = form.content.data
            # 处理封面上传（如果有新文件）
            if form.cover.data and allowed_file(form.cover.data.filename):
                # 生成唯一文件名
                cover_file = form.cover.data
                filename = f"article_cover_{os.urandom(16).hex()}.{cover_file.filename.split('.')[-1]}"
                filepath = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
                cover_file.save(filepath)
                # 更新封面URL
                edit_article.cover_url = f"/static/images/{filename}"
            flash("Article updated successfully!", "success")
        else:
            # 验证封面文件
            if not form.cover.data or not allowed_file(form.cover.data.filename):
                flash("Please upload a valid cover image", "danger")
                return render_template("admin/article_manage.html", form=form, articles=Article.query.all(), edit_article=edit_article)
            # 上传封面
            cover_file = form.cover.data
            filename = f"article_cover_{os.urandom(16).hex()}.{cover_file.filename.split('.')[-1]}"
            filepath = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
            cover_file.save(filepath)
            # 创建新文章
            article = Article(
                title=form.title.data,
                category=form.category.data,
                content=form.content.data,
                cover_url=f"/static/images/{filename}"
            )
            db.session.add(article)
            flash("Article added successfully!", "success")
        # 保存到数据库
        db.session.commit()
        return redirect(url_for("admin.article_manage"))
    # 获取所有文章
    articles = Article.query.order_by(Article.created_at.desc()).all()
    return render_template("admin/article_manage.html", form=form, articles=articles, edit_article=edit_article)

# 删除文章
@admin_bp.route("/article/delete/<int:id>", methods=["POST"])
@login_required
@admin_required
def delete_article(id):
    """删除文章"""
    article = Article.query.get_or_404(id)
    # 删除文章（级联删除收藏）
    db.session.delete(article)
    db.session.commit()
    flash("Article deleted successfully!", "success")
    return redirect(url_for("admin.article_manage"))

# 题目管理
@admin_bp.route("/question-manage", methods=["GET", "POST"])
@login_required
@admin_required
def question_manage():
    """题目管理：添加、编辑、删除答题题目"""
    form = QuestionForm()
    # 编辑题目的初始数据
    edit_question = None
    question_id = request.args.get("edit")
    if question_id:
        edit_question = Question.query.get(question_id)
        if edit_question:
            # 初始化表单数据
            form.content.data = edit_question.content
            form.option_a.data = edit_question.option_a
            form.option_b.data = edit_question.option_b
            form.option_c.data = edit_question.option_c
            form.option_d.data = edit_question.option_d or ""
            form.correct_answer.data = edit_question.correct_answer
            form.difficulty.data = edit_question.difficulty
            form.category.data = edit_question.category
            form.analysis.data = edit_question.analysis or ""
    # 表单提交
    if form.validate_on_submit():
        if edit_question:
            # 更新题目
            edit_question.content = form.content.data
            edit_question.option_a = form.option_a.data
            edit_question.option_b = form.option_b.data
            edit_question.option_c = form.option_c.data
            edit_question.option_d = form.option_d.data
            edit_question.correct_answer = form.correct_answer.data
            edit_question.difficulty = form.difficulty.data
            edit_question.category = form.category.data
            edit_question.analysis = form.analysis.data
            flash("Question updated successfully!", "success")
        else:
            # 创建新题目
            question = Question(
                content=form.content.data,
                option_a=form.option_a.data,
                option_b=form.option_b.data,
                option_c=form.option_c.data,
                option_d=form.option_d.data,
                correct_answer=form.correct_answer.data,
                difficulty=form.difficulty.data,
                category=form.category.data,
                analysis=form.analysis.data
            )
            db.session.add(question)
            flash("Question added successfully!", "success")
        # 保存到数据库
        db.session.commit()
        return redirect(url_for("admin.question_manage"))
    # 获取所有题目
    questions = Question.query.order_by(Question.created_at.desc()).all()
    return render_template("admin/question_manage.html", form=form, questions=questions, edit_question=edit_question)

# 删除题目
@admin_bp.route("/question/delete/<int:id>", methods=["POST"])
@login_required
@admin_required
def delete_question(id):
    """删除答题题目"""
    question = Question.query.get_or_404(id)
    # 删除题目（级联删除答题记录）
    db.session.delete(question)
    db.session.commit()
    flash("Question deleted successfully!", "success")
    return redirect(url_for("admin.question_manage"))

# 鉴别题目管理
@admin_bp.route("/identify-manage", methods=["GET", "POST"])
@login_required
@admin_required
def identify_manage():
    """鉴别题目管理：添加、编辑、删除鉴别题目"""
    form = IdentifyQuestionForm()
    # 编辑题目的初始数据
    edit_question = None
    question_id = request.args.get("edit")
    if question_id:
        edit_question = IdentifyQuestion.query.get(question_id)
        if edit_question:
            # 初始化表单数据
            form.is_real.data = edit_question.is_real
            form.reason.data = edit_question.reason
            form.knowledge_link.data = edit_question.knowledge_link or ""
            # 编辑时图片可选
            form.image.validators = []
    # 表单提交
    if form.validate_on_submit():
        if edit_question:
            # 更新题目
            edit_question.is_real = form.is_real.data
            edit_question.reason = form.reason.data
            edit_question.knowledge_link = form.knowledge_link.data
            # 处理图片上传（如果有新文件）
            if form.image.data and allowed_file(form.image.data.filename):
                # 生成唯一文件名
                image_file = form.image.data
                filename = f"identify_{os.urandom(16).hex()}.{image_file.filename.split('.')[-1]}"
                filepath = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
                image_file.save(filepath)
                # 更新图片URL
                edit_question.image_url = f"/static/images/{filename}"
            flash("Identification question updated successfully!", "success")
        else:
            # 验证图片文件
            if not form.image.data or not allowed_file(form.image.data.filename):
                flash("Please upload a valid image", "danger")
                return render_template("admin/identify_manage.html", form=form, questions=IdentifyQuestion.query.all(), edit_question=edit_question)
            # 上传图片
            image_file = form.image.data
            filename = f"identify_{os.urandom(16).hex()}.{image_file.filename.split('.')[-1]}"
            filepath = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
            image_file.save(filepath)
            # 创建新题目
            question = IdentifyQuestion(
                image_url=f"/static/images/{filename}",
                is_real=form.is_real.data,
                reason=form.reason.data,
                knowledge_link=form.knowledge_link.data
            )
            db.session.add(question)
            flash("Identification question added successfully!", "success")
        # 保存到数据库
        db.session.commit()
        return redirect(url_for("admin.identify_manage"))
    # 获取所有鉴别题目
    questions = IdentifyQuestion.query.order_by(IdentifyQuestion.created_at.desc()).all()
    return render_template("admin/identify_manage.html", form=form, questions=questions, edit_question=edit_question)

# 删除鉴别题目
@admin_bp.route("/identify/delete/<int:id>", methods=["POST"])
@login_required
@admin_required
def delete_identify(id):
    """删除鉴别题目"""
    question = IdentifyQuestion.query.get_or_404(id)
    # 删除题目
    db.session.delete(question)
    db.session.commit()
    flash("Identification question deleted successfully!", "success")
    return redirect(url_for("admin.identify_manage"))

# 用户管理
@admin_bp.route("/user-manage", methods=["GET", "POST"])
@login_required
@admin_required
def user_manage():
    """用户管理：查看、修改角色、禁用用户"""
    form = UserManageForm()
    # 获取用户ID
    user_id = request.args.get("user_id")
    user_to_edit = None
    if user_id:
        user_to_edit = User.query.get(user_id)
        if user_to_edit:
            # 初始化表单数据
            form.role.data = user_to_edit.role
    # 表单提交
    if form.validate_on_submit() and user_to_edit:
        # 不能修改自己的角色（防止管理员取消自己的权限）
        if user_to_edit.id == current_user.id:
            flash("You cannot change your own role!", "warning")
        else:
            # 更新用户角色
            user_to_edit.role = form.role.data
            db.session.commit()
            flash(f"User {user_to_edit.username}'s role updated successfully!", "success")
        return redirect(url_for("admin.user_manage"))
    # 获取所有用户
    users = User.query.order_by(User.created_at.desc()).all()
    return render_template("admin/user_manage.html", form=form, users=users, user_to_edit=user_to_edit)

# 禁用用户（简化版，实际项目可添加status字段）
@admin_bp.route("/user/ban/<int:id>", methods=["POST"])
@login_required
@admin_required
def ban_user(id):
    """禁用用户（简化版：提示信息，实际项目需添加逻辑）"""
    user = User.query.get_or_404(id)
    # 不能禁用自己
    if user.id == current_user.id:
        flash("You cannot ban yourself!", "warning")
    else:
        # 生产环境需添加禁用逻辑（如status字段）
        flash(f"User {user.username} has been banned (simulated)!", "info")
    return redirect(url_for("admin.user_manage"))

# 导入答题记录模型（解决循环导入）
from app.models.answer_record import AnswerRecord


@admin_bp.route("/user/delete/<int:id>", methods=["POST"])
@login_required
@admin_required
def delete_user(id):
    """删除用户（包含级联删除相关数据）"""
    user = User.query.get_or_404(id)
    # 禁止删除自己的账号
    if user.id == current_user.id:
        flash("You cannot delete your own account!", "warning")
        return redirect(url_for("admin.user_manage"))

    try:
        # 1. 级联删除用户的相关数据（根据项目模型补充，示例如下）
        # 删除用户的答题记录
        AnswerRecord.query.filter_by(user_id=user.id).delete()
        # 如果有收藏模型，添加以下逻辑（示例）：
        # from app.models.collection import Collection
        # Collection.query.filter_by(user_id=user.id).delete()
        # 如果有用户的识别游戏记录，也添加删除逻辑

        # 2. 删除用户本身
        db.session.delete(user)
        db.session.commit()
        flash(f"User {user.username} has been deleted successfully!", "success")
    except Exception as e:
        # 出错时回滚数据库，避免数据损坏
        db.session.rollback()
        flash(f"Error deleting user: {str(e)}", "danger")

    return redirect(url_for("admin.user_manage"))