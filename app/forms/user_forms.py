from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, TextAreaField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError
from app.models.user import User

class ProfileForm(FlaskForm):
    """个人资料编辑表单"""
    username = StringField("Username", validators=[
        DataRequired(message="Username cannot be empty"),
        Length(min=3, max=50, message="Username must be 3-50 characters long")
    ])
    email = StringField("Email", validators=[
        DataRequired(message="Email cannot be empty"),
        Email(message="Please enter a valid email address")
    ])
    avatar = FileField("Avatar", validators=[
        FileAllowed(["jpg", "png", "jpeg", "gif"], message="Only JPG, PNG, JPEG, GIF formats are allowed")
    ])
    bio = TextAreaField("Bio (Optional)")
    submit = SubmitField("Save Changes")

    # 自定义验证：用户名是否已存在（排除当前用户）
    def __init__(self, current_user, *args, **kwargs):
        super(ProfileForm, self).__init__(*args, **kwargs)
        self.current_user = current_user

    def validate_username(self, username):
        if username.data != self.current_user.username:
            user = User.query.filter_by(username=username.data).first()
            if user:
                raise ValidationError("This username is already taken. Please choose another.")

    def validate_email(self, email):
        if email.data != self.current_user.email:
            user = User.query.filter_by(email=email.data).first()
            if user:
                raise ValidationError("This email is already registered. Please use another.")

class ChangePasswordForm(FlaskForm):
    """修改密码表单"""
    old_password = PasswordField("Old Password", validators=[
        DataRequired(message="Please enter your old password")
    ])
    new_password = PasswordField("New Password", validators=[
        DataRequired(message="Please enter a new password"),
        Length(min=8, message="Password must be at least 8 characters long"),
        EqualTo("confirm_password", message="Passwords do not match")
    ])
    confirm_password = PasswordField("Confirm New Password", validators=[
        DataRequired(message="Please confirm your new password")
    ])
    submit = SubmitField("Change Password")