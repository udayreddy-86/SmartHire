from app import db
from flask_login import UserMixin
from datetime import datetime

class User(UserMixin, db.Model):

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)

    email = db.Column(
        db.String(120),
        unique=True,
        nullable=False
    )

    password = db.Column(db.String(255), nullable=False)

    role = db.Column(
        db.String(20),
        nullable=False,
        default="candidate"
    )
    phone = db.Column(db.String(20))
    location = db.Column(db.String(150))
    skills = db.Column(db.Text)
    bio = db.Column(db.Text)
    resume = db.Column(db.String(255))

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )
class Job(db.Model):

    id = db.Column(db.Integer, primary_key=True)
     
    title = db.Column(db.String(150), nullable=False)

    company = db.Column(db.String(150), nullable=False)

    location = db.Column(db.String(100), nullable=False)

    job_type = db.Column(db.String(50), nullable=False)

    salary = db.Column(db.String(100))

    description = db.Column(db.Text, nullable=False)

    requirements = db.Column(db.Text)

    recruiter_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )
    is_active = db.Column(
    db.Boolean,
    default=True,
    nullable=False
)
    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )
class Application(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    candidate_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    job_id = db.Column(
        db.Integer,
        db.ForeignKey("job.id"),
        nullable=False
    )

    status = db.Column(
        db.String(30),
        nullable=False,
        default="Pending"
    )

    applied_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    __table_args__ = (
        db.UniqueConstraint(
            "candidate_id",
            "job_id",
            name="unique_candidate_job"
        ),
    )