from datetime import datetime
from app import db

class Question(db.Model):
    """Quiz question model (level-based quiz)"""
    __tablename__ = "questions"

    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)  # Question content
    option_a = db.Column(db.String(200), nullable=False)  # Option A
    option_b = db.Column(db.String(200), nullable=False)  # Option B
    option_c = db.Column(db.String(200), nullable=False)  # Option C
    option_d = db.Column(db.String(200))  # Option D (optional, for true/false questions)
    correct_answer = db.Column(db.String(10), nullable=False)  # Correct answer: A/B/C/D
    difficulty = db.Column(db.Enum("basic", "advanced", "professional"), default="basic")  # Difficulty
    category = db.Column(db.String(50), nullable=False)  # Category: jade_basics/culture_history/appreciation
    analysis = db.Column(db.Text)  # Answer analysis
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships: Question - AnswerRecord (one-to-many)
    answer_records = db.relationship("AnswerRecord", backref="question", lazy=True)

    def __repr__(self):
        return f"<Question {self.id}>"