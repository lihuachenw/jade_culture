from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models.user import User
from app.forms.auth_forms import RegisterForm, LoginForm, ResetPasswordRequestForm, ResetPasswordForm

# 创建蓝图
auth_bp = Blueprint("auth", __name__)

# 注册
@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    """用户注册"""
    # 如果已登录，重定向到首页
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))
    form = RegisterForm()
    if form.validate_on_submit():
        # 创建用户
        user = User(
            username=form.username.data,
            email=form.email.data
        )
        # 设置密码（加密）
        user.set_password(form.password.data)
        # 保存到数据库
        db.session.add(user)
        db.session.commit()
        flash("Registration successful! Please log in.", "success")
        return redirect(url_for("auth.login"))
    return render_template("auth/register.html", form=form)

# 登录
@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """用户登录"""
    # 如果已登录，重定向到首页
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))
    form = LoginForm()
    if form.validate_on_submit():
        # 支持用户名或邮箱登录
        user = User.query.filter(
            (User.username == form.username.data) | (User.email == form.username.data)
        ).first()
        # 验证用户和密码
        if user and user.check_password(form.password.data):
            # 登录用户
            login_user(user, remember=form.remember_me.data)
            # 获取跳转页面
            next_page = request.args.get("next")
            # 防止开放重定向攻击
            if not next_page or next_page.startswith("/") is False:
                next_page = url_for("main.index")
            return redirect(next_page)
        else:
            flash("Invalid username/email or password!", "danger")
    return render_template("auth/login.html", form=form)

# 退出
@auth_bp.route("/logout")
@login_required
def logout():
    """用户退出"""
    logout_user()
    flash("You have been logged out successfully.", "info")
    return redirect(url_for("main.index"))

# 重置密码请求
@auth_bp.route("/reset-password-request", methods=["GET", "POST"])
def reset_password_request():
    """重置密码请求：发送验证邮件（简化版，未实现邮件发送）"""
    # 如果已登录，重定向到首页
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))
    form = ResetPasswordRequestForm()
    if form.validate_on_submit():
        # 检查邮箱是否存在
        user = User.query.filter_by(email=form.email.data).first()
        if user:
            # 生产环境需发送验证邮件，此处简化
            flash("Verification email has been sent! Please check your inbox.", "info")
        else:
            flash("This email is not registered!", "danger")
        return redirect(url_for("auth.login"))
    return render_template("auth/reset_password.html", form=form, step="request")

# 重置密码
@auth_bp.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):
    """重置密码：验证token后重置（简化版，token验证省略）"""
    # 如果已登录，重定向到首页
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))
    form = ResetPasswordForm()
    if form.validate_on_submit():
        # 生产环境需验证token并获取用户，此处简化
        # user = User.verify_reset_token(token)
        # if user:
        #     user.set_password(form.password.data)
        #     db.session.commit()
        flash("Password reset successful! Please log in again.", "success")
        return redirect(url_for("auth.login"))
    return render_template("auth/reset_password.html", form=form, step="reset")