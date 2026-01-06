from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
import os
from app import db
from app.models.user import User
from app.models.collection import Collection
from app.models.answer_record import AnswerRecord
from app.models.article import Article
from app.models.jade import Jade
from app.forms.user_forms import ProfileForm, ChangePasswordForm
from app.config import allowed_file

# 创建蓝图
user_bp = Blueprint("user", __name__)

# 个人资料
@user_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    """个人资料编辑"""
    form = ProfileForm(current_user)
    if form.validate_on_submit():
        # 处理头像上传
        if form.avatar.data and allowed_file(form.avatar.data.filename):
            # 生成唯一文件名
            avatar_file = form.avatar.data
            filename = f"avatar_{current_user.id}_{os.urandom(16).hex()}.{avatar_file.filename.split('.')[-1]}"
            # 保存文件
            filepath = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
            avatar_file.save(filepath)
            # 更新头像URL
            current_user.avatar = f"/static/images/{filename}"
        # 更新资料
        current_user.username = form.username.data
        current_user.email = form.email.data
        current_user.bio = form.bio.data or current_user.bio
        # 保存到数据库
        db.session.commit()
        flash("Profile updated successfully!", "success")
        return redirect(url_for("user.profile"))
    # 初始化表单数据
    form.username.data = current_user.username
    form.email.data = current_user.email
    form.bio.data = current_user.bio
    return render_template("user/profile.html", form=form)

# 修改密码
@user_bp.route("/change-password", methods=["GET", "POST"])
@login_required
def change_password():
    """修改密码"""
    form = ChangePasswordForm()
    if form.validate_on_submit():
        # 验证原密码
        if not current_user.check_password(form.old_password.data):
            flash("Old password is incorrect!", "danger")
        else:
            # 设置新密码
            current_user.set_password(form.new_password.data)
            db.session.commit()
            flash("Password changed successfully! Please log in again.", "success")
            return redirect(url_for("auth.logout"))
    return render_template("user/change_password.html", form=form)

# 我的收藏
@user_bp.route("/collection")
@login_required
def collection():
    """我的收藏：展示收藏的文章和玉石"""
    # 获取所有收藏
    collections = Collection.query.filter_by(user_id=current_user.id).order_by(Collection.created_at.desc()).all()
    # 拆分文章收藏和玉石收藏
    article_collections = []
    jade_collections = []
    for col in collections:
        if col.collect_type == "article":
            article = Article.query.get(col.collect_id)
            if article:
                article_collections.append((col, article))
        elif col.collect_type == "jade":
            jade = Jade.query.get(col.collect_id)
            if jade:
                jade_collections.append((col, jade))
    return render_template("user/collection.html", article_collections=article_collections, jade_collections=jade_collections)

# 答题记录
@user_bp.route("/answer-record")
@login_required
def answer_record():
    """答题记录：展示用户的答题历史和统计"""
    # 获取答题记录
    records = AnswerRecord.query.filter_by(user_id=current_user.id).order_by(AnswerRecord.answer_time.desc()).all()
    # 统计数据
    total = len(records)
    correct = len([r for r in records if r.is_correct])
    accuracy = (correct / total * 100) if total > 0 else 0
    # 按难度统计
    difficulty_stats = {
        "basic": {"total": 0, "correct": 0},
        "advanced": {"total": 0, "correct": 0},
        "professional": {"total": 0, "correct": 0}
    }
    for record in records:
        question = Question.query.get(record.question_id)
        if question:
            difficulty_stats[question.difficulty]["total"] += 1
            if record.is_correct:
                difficulty_stats[question.difficulty]["correct"] += 1
    return render_template("user/answer_record.html", records=records, total=total, correct=correct, accuracy=accuracy, difficulty_stats=difficulty_stats)

# 收藏/取消收藏
@user_bp.route("/collect/<collect_type>/<int:id>")
@login_required
def collect(collect_type, id):
    """收藏/取消收藏：支持文章和玉石"""
    # 验证收藏类型
    if collect_type not in ["article", "jade"]:
        flash("Invalid collection type", "danger")
        return redirect(request.referrer or url_for("main.index"))
    # 检查是否已收藏
    existing = Collection.query.filter_by(
        user_id=current_user.id,
        collect_type=collect_type,
        collect_id=id
    ).first()
    if existing:
        # 取消收藏
        db.session.delete(existing)
        flash(f"Successfully uncollected {collect_type}!", "info")
    else:
        # 验证内容是否存在
        if collect_type == "article" and not Article.query.get(id):
            flash("Article not found", "danger")
            return redirect(request.referrer or url_for("main.index"))
        elif collect_type == "jade" and not Jade.query.get(id):
            flash("Jade not found", "danger")
            return redirect(request.referrer or url_for("main.index"))
        # 添加收藏
        collection = Collection(
            user_id=current_user.id,
            collect_type=collect_type,
            collect_id=id
        )
        db.session.add(collection)
        flash(f"Successfully collected {collect_type}!", "success")
    # 保存到数据库
    db.session.commit()
    # 返回上一页
    return redirect(request.referrer or url_for("main.index"))

# 导入题目模型（解决循环导入）
from app.models.question import Question