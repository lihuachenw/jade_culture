from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed, FileRequired
from wtforms import StringField, TextAreaField, SelectField, SubmitField, BooleanField
from wtforms.validators import DataRequired, Length, Optional
from app import db
from app.config import allowed_file

class ArticleForm(FlaskForm):
    """文章添加/编辑表单"""
    title = StringField("Article Title", validators=[
        DataRequired(message="Title cannot be empty"),
        Length(max=200, message="Title cannot exceed 200 characters")
    ])
    category = SelectField("Category", choices=[
        ("jade_basics", "Jade Basics"),
        ("culture_history", "Culture & History"),
        ("appreciation", "Appreciation Guide")
    ], validators=[DataRequired(message="Please select a category")])
    content = TextAreaField("Article Content", validators=[
        DataRequired(message="Content cannot be empty")
    ])
    cover = FileField("Cover Image", validators=[
        FileAllowed(["jpg", "png", "jpeg", "gif"], message="Only JPG, PNG, JPEG, GIF formats are allowed")
    ])
    submit = SubmitField("Publish")

class QuestionForm(FlaskForm):
    """答题题目添加/编辑表单"""
    content = TextAreaField("Question Content", validators=[
        DataRequired(message="Question content cannot be empty")
    ])
    option_a = StringField("Option A", validators=[
        DataRequired(message="Option A cannot be empty")
    ])
    option_b = StringField("Option B", validators=[
        DataRequired(message="Option B cannot be empty")
    ])
    option_c = StringField("Option C", validators=[
        DataRequired(message="Option C cannot be empty")
    ])
    option_d = StringField("Option D (Optional)", validators=[Optional()])
    correct_answer = SelectField("Correct Answer", choices=[
        ("A", "A"), ("B", "B"), ("C", "C"), ("D", "D")
    ], validators=[DataRequired(message="Please select the correct answer")])
    difficulty = SelectField("Difficulty", choices=[
        ("basic", "Basic"),
        ("advanced", "Advanced"),
        ("professional", "Professional")
    ], validators=[DataRequired(message="Please select difficulty")])
    category = SelectField("Category", choices=[
        ("jade_basics", "Jade Basics"),
        ("culture_history", "Culture & History"),
        ("appreciation", "Appreciation Guide")
    ], validators=[DataRequired(message="Please select a category")])
    analysis = TextAreaField("Answer Analysis (Optional)", validators=[Optional()])
    submit = SubmitField("Add Question")

class IdentifyQuestionForm(FlaskForm):
    """鉴别题目添加/编辑表单"""
    image = FileField("Jade/Fake Image", validators=[
        FileAllowed(["jpg", "png", "jpeg", "gif"], message="Only JPG, PNG, JPEG, GIF formats are allowed")
    ])
    is_real = SelectField("Is Real Jade?", choices=[
        (True, "Yes"), (False, "No")
    ], validators=[DataRequired(message="Please select if it's real jade")], coerce=bool)
    reason = TextAreaField("Identification Reason", validators=[
        DataRequired(message="Reason cannot be empty")
    ])
    knowledge_link = StringField("Knowledge Link (Optional)", validators=[Optional(), Length(max=255)])
    submit = SubmitField("Add Question")

class UserManageForm(FlaskForm):
    """用户管理表单（禁用/启用）"""
    role = SelectField("User Role", choices=[
        ("user", "Regular User"),
        ("admin", "Administrator")
    ], validators=[DataRequired(message="Please select a role")])
    submit = SubmitField("Update Role")