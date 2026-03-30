from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
import json

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(100))
    interests = db.Column(db.Text)
    target_job_role = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    analyses = db.relationship('SkillAnalysis', backref='user', lazy=True, cascade='all, delete-orphan')
    progress_records = db.relationship('ProgressRecord', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'full_name': self.full_name,
            'interests': self.interests,
            'target_job_role': self.target_job_role
        }

class UserSkill(db.Model):
    __tablename__ = 'user_skills'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    skill_name = db.Column(db.String(100), nullable=False)
    proficiency_level = db.Column(db.String(50))
    added_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref='skills')

class SkillAnalysis(db.Model):
    __tablename__ = 'skill_analysis'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    target_job_role = db.Column(db.String(100), nullable=False)
    user_skills = db.Column(db.Text)
    required_skills = db.Column(db.Text)
    match_percentage = db.Column(db.Float)
    skill_gaps = db.Column(db.Text)
    difficulty_level = db.Column(db.String(50))
    estimated_months = db.Column(db.Integer)
    learning_resources = db.Column(db.Text)
    recommended_roles = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'target_job_role': self.target_job_role,
            'user_skills': json.loads(self.user_skills) if self.user_skills else [],
            'required_skills': json.loads(self.required_skills) if self.required_skills else [],
            'match_percentage': self.match_percentage,
            'skill_gaps': json.loads(self.skill_gaps) if self.skill_gaps else [],
            'difficulty_level': self.difficulty_level,
            'estimated_months': self.estimated_months,
            'learning_resources': json.loads(self.learning_resources) if self.learning_resources else [],
            'recommended_roles': json.loads(self.recommended_roles) if self.recommended_roles else [],
            'created_at': self.created_at.isoformat()
        }

class ProgressRecord(db.Model):
    __tablename__ = 'progress_records'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    analysis_id = db.Column(db.Integer, db.ForeignKey('skill_analysis.id'))
    skill_learned = db.Column(db.String(100), nullable=False)
    proficiency_achieved = db.Column(db.String(50))
    percentage_complete = db.Column(db.Float, default=0)
    date_updated = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'skill_learned': self.skill_learned,
            'proficiency_achieved': self.proficiency_achieved,
            'percentage_complete': self.percentage_complete,
            'date_updated': self.date_updated.isoformat()
        }
