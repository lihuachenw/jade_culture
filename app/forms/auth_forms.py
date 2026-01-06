from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, BooleanField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError
from app.models.user import User

class RegisterForm(FlaskForm):
    """用户注册表单"""
    username = StringField("Username", validators=[
        DataRequired(message="Username cannot be empty"),
        Length(min=3, max=50, message="Username must be 3-50 characters long")
    ])
    email = StringField("Email", validators=[
        DataRequired(message="Email cannot be empty"),
        Email(message="Please enter a valid email address")
    ])
    password = PasswordField("Password", validators=[
        DataRequired(message="Password cannot be empty"),
        Length(min=8, message="Password must be at least 8 characters long"),
        EqualTo("confirm_password", message="Passwords do not match")
    ])
    confirm_password = PasswordField("Confirm Password", validators=[
        DataRequired(message="Please confirm your password")
    ])
    submit = SubmitField("Register")

    # 自定义验证：用户名是否已存在
    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError("This username is already taken. Please choose another.")

    # 自定义验证：邮箱是否已存在
    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError("This email is already registered. Please use another.")

class LoginForm(FlaskForm):
    """用户登录表单"""
    username = StringField("Username/Email", validators=[
        DataRequired(message="Please enter your username or email")
    ])
    password = PasswordField("Password", validators=[
        DataRequired(message="Please enter your password")
    ])
    remember_me = BooleanField("Remember Me")
    submit = SubmitField("Login")

class ResetPasswordRequestForm(FlaskForm):
    """重置密码请求表单（发送验证邮件）"""
    email = StringField("Email", validators=[
        DataRequired(message="Please enter your email"),
        Email(message="Please enter a valid email address")
    ])
    submit = SubmitField("Send Verification Email")

class ResetPasswordForm(FlaskForm):
    """重置密码表单（验证后）"""
    password = PasswordField("New Password", validators=[
        DataRequired(message="Please enter a new password"),
        Length(min=8, message="Password must be at least 8 characters long"),
        EqualTo("confirm_password", message="Passwords do not match")
    ])
    confirm_password = PasswordField("Confirm New Password", validators=[
        DataRequired(message="Please confirm your new password")
    ])
    submit = SubmitField("Reset Password")