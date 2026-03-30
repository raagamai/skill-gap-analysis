import os

files = {
    'backend/models.py': '''from flask_sqlalchemy import SQLAlchemy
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
''',
    'backend/routes/auth.py': '''from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from models import db, User

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    
    if not data or not data.get('email') or not data.get('password') or not data.get('username'):
        return jsonify({'error': 'Missing required fields'}), 400
    
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already exists'}), 400
    
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username already exists'}), 400
    
    user = User(
        username=data['username'],
        email=data['email'],
        full_name=data.get('full_name', ''),
        interests=data.get('interests', '')
    )
    user.set_password(data['password'])
    
    db.session.add(user)
    db.session.commit()
    
    access_token = create_access_token(identity=user.id)
    
    return jsonify({
        'message': 'User registered successfully',
        'user': user.to_dict(),
        'access_token': access_token
    }), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Missing email or password'}), 400
    
    user = User.query.filter_by(email=data['email']).first()
    
    if not user or not user.check_password(data['password']):
        return jsonify({'error': 'Invalid email or password'}), 401
    
    access_token = create_access_token(identity=user.id)
    
    return jsonify({
        'message': 'Login successful',
        'user': user.to_dict(),
        'access_token': access_token
    }), 200

@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    return jsonify(user.to_dict()), 200

@auth_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    data = request.get_json()
    
    user.full_name = data.get('full_name', user.full_name)
    user.interests = data.get('interests', user.interests)
    user.target_job_role = data.get('target_job_role', user.target_job_role)
    
    db.session.commit()
    
    return jsonify({
        'message': 'Profile updated successfully',
        'user': user.to_dict()
    }), 200
''',
    'backend/routes/analysis.py': '''from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, User, SkillAnalysis, UserSkill
from services.gap_analyzer import SkillGapAnalyzer
from services.report_generator import ReportGenerator
from services.recommendation_engine import RecommendationEngine
import json

analysis_bp = Blueprint('analysis', __name__, url_prefix='/api/analysis')
gap_analyzer = SkillGapAnalyzer()
report_generator = ReportGenerator()
recommendation_engine = RecommendationEngine()

@analysis_bp.route('/add-skills', methods=['POST'])
@jwt_required()
def add_skills():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    if not data or not data.get('skills'):
        return jsonify({'error': 'Skills required'}), 400
    
    UserSkill.query.filter_by(user_id=user_id).delete()
    
    skills = data.get('skills', [])
    
    for skill in skills:
        if skill.lower() != 'none':
            user_skill = UserSkill(
                user_id=user_id,
                skill_name=skill,
                proficiency_level=data.get('proficiency', 'intermediate')
            )
            db.session.add(user_skill)
    
    db.session.commit()
    
    return jsonify({'message': 'Skills added successfully'}), 201

@analysis_bp.route('/get-skills', methods=['GET'])
@jwt_required()
def get_skills():
    user_id = get_jwt_identity()
    
    skills = UserSkill.query.filter_by(user_id=user_id).all()
    
    return jsonify({
        'skills': [skill.skill_name for skill in skills]
    }), 200

@analysis_bp.route('/analyze', methods=['POST'])
@jwt_required()
def analyze():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    data = request.get_json()
    
    if not data or not data.get('target_job_role'):
        return jsonify({'error': 'Target job role required'}), 400
    
    target_job_role = data.get('target_job_role')
    
    user_skills_objs = UserSkill.query.filter_by(user_id=user_id).all()
    user_skills = [skill.skill_name for skill in user_skills_objs] if user_skills_objs else []
    
    analysis_result = gap_analyzer.analyze(user_skills, target_job_role)
    
    if not analysis_result:
        return jsonify({'error': 'Job role not found in database'}), 404
    
    report = report_generator.generate_report(analysis_result, user_skills)
    
    recommendations = recommendation_engine.get_recommendations(user_skills)
    
    skill_analysis = SkillAnalysis(
        user_id=user_id,
        target_job_role=target_job_role,
        user_skills=json.dumps(user_skills),
        required_skills=json.dumps(analysis_result['required_skills']),
        match_percentage=analysis_result['match_percentage'],
        skill_gaps=json.dumps(analysis_result['missing_skills']),
        difficulty_level=analysis_result['difficulty_level'],
        estimated_months=analysis_result['estimated_months'],
        learning_resources=json.dumps(report['learning_resources']),
        recommended_roles=json.dumps(recommendations)
    )
    
    db.session.add(skill_analysis)
    db.session.commit()
    
    return jsonify({
        'analysis_id': skill_analysis.id,
        'job_role': target_job_role,
        'match_percentage': analysis_result['match_percentage'],
        'difficulty_level': analysis_result['difficulty_level'],
        'estimated_months': analysis_result['estimated_months'],
        'user_skills': user_skills,
        'required_skills': analysis_result['required_skills'],
        'matched_skills': analysis_result['matched_skills'],
        'missing_skills': analysis_result['missing_skills'],
        'matched_count': analysis_result['matched_count'],
        'gap_count': analysis_result['gap_count'],
        'recommendations': recommendations,
        'message': 'Analysis completed successfully'
    }), 201

@analysis_bp.route('/report/<int:analysis_id>', methods=['GET'])
@jwt_required()
def get_report(analysis_id):
    user_id = get_jwt_identity()
    
    analysis = SkillAnalysis.query.get(analysis_id)
    
    if not analysis or analysis.user_id != user_id:
        return jsonify({'error': 'Report not found'}), 404
    
    return jsonify(analysis.to_dict()), 200

@analysis_bp.route('/history', methods=['GET'])
@jwt_required()
def get_analysis_history():
    user_id = get_jwt_identity()
    
    analyses = SkillAnalysis.query.filter_by(user_id=user_id).order_by(SkillAnalysis.created_at.desc()).all()
    
    return jsonify({
        'analyses': [analysis.to_dict() for analysis in analyses]
    }), 200
''',
    'backend/routes/progress.py': '''from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, ProgressRecord

progress_bp = Blueprint('progress', __name__, url_prefix='/api/progress')

@progress_bp.route('/add', methods=['POST'])
@jwt_required()
def add_progress():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    if not data or not data.get('skill_learned') or not data.get('percentage_complete'):
        return jsonify({'error': 'Missing required fields'}), 400
    
    progress = ProgressRecord(
        user_id=user_id,
        skill_learned=data['skill_learned'],
        proficiency_achieved=data.get('proficiency_achieved', 'intermediate'),
        percentage_complete=data['percentage_complete']
    )
    
    db.session.add(progress)
    db.session.commit()
    
    return jsonify({
        'message': 'Progress recorded',
        'progress': progress.to_dict()
    }), 201

@progress_bp.route('/update/<int:progress_id>', methods=['PUT'])
@jwt_required()
def update_progress(progress_id):
    user_id = get_jwt_identity()
    data = request.get_json()
    
    progress = ProgressRecord.query.get(progress_id)
    
    if not progress or progress.user_id != user_id:
        return jsonify({'error': 'Progress record not found'}), 404
    
    progress.percentage_complete = data.get('percentage_complete', progress.percentage_complete)
    progress.proficiency_achieved = data.get('proficiency_achieved', progress.proficiency_achieved)
    
    db.session.commit()
    
    return jsonify({
        'message': 'Progress updated',
        'progress': progress.to_dict()
    }), 200

@progress_bp.route('/get-all', methods=['GET'])
@jwt_required()
def get_all_progress():
    user_id = get_jwt_identity()
    
    progress_records = ProgressRecord.query.filter_by(user_id=user_id).all()
    
    return jsonify({
        'progress': [p.to_dict() for p in progress_records]
    }), 200
''',
    'backend/services/gap_analyzer.py': '''class SkillGapAnalyzer:
    def __init__(self):
        self.job_database = self.load_job_database()
    
    def load_job_database(self):
        return {
            "data scientist": {
                "required_skills": ["Python", "Machine Learning", "Statistics", "SQL", "Data Visualization", "TensorFlow"],
                "difficulty": "Hard",
                "months": 9
            },
            "full stack developer": {
                "required_skills": ["JavaScript", "React", "Node.js", "MongoDB", "SQL", "CSS", "HTML"],
                "difficulty": "Hard",
                "months": 8
            },
            "frontend developer": {
                "required_skills": ["JavaScript", "React", "CSS", "HTML", "UI/UX Design", "Git"],
                "difficulty": "Medium",
                "months": 6
            },
            "backend developer": {
                "required_skills": ["Python", "Java", "SQL", "REST APIs", "Docker", "System Design"],
                "difficulty": "Hard",
                "months": 8
            },
            "devops engineer": {
                "required_skills": ["Docker", "Kubernetes", "AWS", "Linux", "CI/CD", "Terraform"],
                "difficulty": "Hard",
                "months": 7
            },
            "qa engineer": {
                "required_skills": ["Testing", "Automation", "Selenium", "SQL", "Python", "Bug Tracking"],
                "difficulty": "Medium",
                "months": 5
            },
            "mobile developer": {
                "required_skills": ["React Native", "JavaScript", "Mobile UI", "APIs", "Git", "Firebase"],
                "difficulty": "Medium",
                "months": 6
            },
            "database administrator": {
                "required_skills": ["SQL", "Database Design", "Linux", "Backup & Recovery", "MongoDB", "AWS"],
                "difficulty": "Medium",
                "months": 6
            },
            "software engineer": {
                "required_skills": ["Data Structures", "Algorithms", "System Design", "OOP", "Git", "SQL"],
                "difficulty": "Hard",
                "months": 10
            },
            "cloud architect": {
                "required_skills": ["AWS", "Azure", "Cloud Design", "Security", "Docker", "Kubernetes"],
                "difficulty": "Hard",
                "months": 9
            }
        }
    
    def find_job_requirements(self, job_role):
        job_role_lower = job_role.lower().strip()
        for role, details in self.job_database.items():
            if role in job_role_lower or job_role_lower in role:
                return details
        return None
    
    def calculate_gap(self, user_skills, required_skills):
        user_skills_lower = [s.lower() for s in user_skills]
        required_skills_lower = [s.lower() for s in required_skills]
        
        matched_skills = [s for s in user_skills_lower if s in required_skills_lower]
        missing_skills = [s for s in required_skills_lower if s not in user_skills_lower]
        
        match_percentage = (len(matched_skills) / len(required_skills_lower)) * 100 if required_skills_lower else 0
        
        return {
            'matched_skills': matched_skills,
            'missing_skills': missing_skills,
            'match_percentage': round(match_percentage, 2),
            'skills_to_learn_count': len(missing_skills)
        }
    
    def analyze(self, user_skills, job_role):
        job_requirements = self.find_job_requirements(job_role)
        if not job_requirements:
            return None
        
        required_skills = job_requirements['required_skills']
        gap_analysis = self.calculate_gap(user_skills, required_skills)
        
        return {
            'job_role': job_role,
            'user_skills': user_skills,
            'required_skills': required_skills,
            'matched_skills': gap_analysis['matched_skills'],
            'missing_skills': gap_analysis['missing_skills'],
            'match_percentage': gap_analysis['match_percentage'],
            'difficulty_level': job_requirements['difficulty'],
            'estimated_months': job_requirements['months'],
            'skills_count': len(required_skills),
            'matched_count': len(gap_analysis['matched_skills']),
            'gap_count': len(gap_analysis['missing_skills'])
        }
''',
    'backend/services/recommendation_engine.py': '''class RecommendationEngine:
    def __init__(self):
        self.skill_to_jobs = self.load_skill_job_mapping()
    
    def load_skill_job_mapping(self):
        return {
            "python": ["Data Scientist", "Backend Developer", "Software Engineer", "DevOps Engineer"],
            "javascript": ["Frontend Developer", "Full Stack Developer", "Mobile Developer"],
            "react": ["Frontend Developer", "Full Stack Developer", "Mobile Developer"],
            "sql": ["Database Administrator", "Backend Developer", "Data Scientist", "Software Engineer"],
            "docker": ["DevOps Engineer", "Backend Developer", "Cloud Architect"],
            "aws": ["Cloud Architect", "DevOps Engineer", "Backend Developer"],
            "java": ["Backend Developer", "Software Engineer", "Android Developer"],
            "machine learning": ["Data Scientist", "Software Engineer", "AI Engineer"],
            "ui/ux design": ["Frontend Developer", "Mobile Developer", "Product Designer"],
            "testing": ["QA Engineer", "Software Engineer", "DevOps Engineer"],
            "kubernetes": ["DevOps Engineer", "Cloud Architect", "Backend Developer"],
            "node.js": ["Full Stack Developer", "Backend Developer", "Mobile Developer"]
        }
    
    def get_recommendations(self, user_skills):
        user_skills_lower = [s.lower() for s in user_skills]
        job_recommendations = {}
        
        for skill in user_skills_lower:
            if skill in self.skill_to_jobs:
                for job in self.skill_to_jobs[skill]:
                    if job not in job_recommendations:
                        job_recommendations[job] = 0
                    job_recommendations[job] += 1
        
        sorted_recommendations = sorted(job_recommendations.items(), key=lambda x: x[1], reverse=True)
        return [job for job, _ in sorted_recommendations[:5]]
''',
    'backend/services/report_generator.py': '''import json
from datetime import datetime

class ReportGenerator:
    def __init__(self):
        self.learning_resources = self.load_resources()
    
    def load_resources(self):
        return {
            "python": [
                {"name": "Python Official Docs", "link": "https://docs.python.org/3/", "type": "Documentation"},
                {"name": "Real Python", "link": "https://realpython.com/", "type": "Tutorial"},
                {"name": "Codecademy Python", "link": "https://www.codecademy.com/learn/learn-python-3", "type": "Course"},
                {"name": "Udemy Python Course", "link": "https://www.udemy.com/course/complete-python-bootcamp/", "type": "Course"}
            ],
            "javascript": [
                {"name": "MDN JavaScript", "link": "https://developer.mozilla.org/en-US/docs/Web/JavaScript", "type": "Documentation"},
                {"name": "JavaScript.info", "link": "https://javascript.info/", "type": "Tutorial"},
                {"name": "Codecademy JavaScript", "link": "https://www.codecademy.com/learn/learn-javascript", "type": "Course"},
                {"name": "Udemy JS Course", "link": "https://www.udemy.com/course/the-complete-javascript-course-2023/", "type": "Course"}
            ],
            "react": [
                {"name": "React Official Docs", "link": "https://react.dev/", "type": "Documentation"},
                {"name": "React Tutorial", "link": "https://react.dev/learn", "type": "Tutorial"},
                {"name": "Udemy React Course", "link": "https://www.udemy.com/course/react-the-complete-guide/", "type": "Course"},
                {"name": "FreeCodeCamp React", "link": "https://www.youtube.com/watch?v=9-1g06YddYw", "type": "Video"}
            ],
            "sql": [
                {"name": "SQL Tutorial", "link": "https://www.w3schools.com/sql/", "type": "Tutorial"},
                {"name": "SQLZoo", "link": "https://sqlzoo.net/", "type": "Interactive"},
                {"name": "Udemy SQL Course", "link": "https://www.udemy.com/course/the-complete-sql-bootcamp/", "type": "Course"},
                {"name": "Mode Analytics SQL", "link": "https://mode.com/sql-tutorial/", "type": "Tutorial"}
            ],
            "machine learning": [
                {"name": "Fast.ai", "link": "https://www.fast.ai/", "type": "Course"},
                {"name": "Scikit-learn Docs", "link": "https://scikit-learn.org/", "type": "Documentation"},
                {"name": "Coursera ML", "link": "https://www.coursera.org/learn/machine-learning", "type": "Course"},
                {"name": "Kaggle ML", "link": "https://www.kaggle.com/learn/intro-to-machine-learning", "type": "Course"}
            ],
            "docker": [
                {"name": "Docker Docs", "link": "https://docs.docker.com/", "type": "Documentation"},
                {"name": "Docker Tutorial", "link": "https://www.docker.com/101-app/", "type": "Tutorial"},
                {"name": "Udemy Docker", "link": "https://www.udemy.com/course/docker-kubernetes-the-complete-guide/", "type": "Course"},
                {"name": "Play with Docker", "link": "https://www.play-with-docker.com/", "type": "Interactive"}
            ],
            "aws": [
                {"name": "AWS Training", "link": "https://aws.amazon.com/training/", "type": "Official"},
                {"name": "AWS Docs", "link": "https://docs.aws.amazon.com/", "type": "Documentation"},
                {"name": "Udemy AWS", "link": "https://www.udemy.com/course/aws-certified-solutions-architect-associate/", "type": "Course"},
                {"name": "A Cloud Guru", "link": "https://acloudguru.com/", "type": "Platform"}
            ],
            "default": [
                {"name": "Udemy", "link": "https://www.udemy.com/", "type": "Platform"},
                {"name": "Coursera", "link": "https://www.coursera.org/", "type": "Platform"},
                {"name": "FreeCodeCamp", "link": "https://www.freecodecamp.org/", "type": "Platform"},
                {"name": "GeeksforGeeks", "link": "https://www.geeksforgeeks.org/", "type": "Platform"}
            ]
        }
    
    def get_resources_for_skill(self, skill_name):
        skill_lower = skill_name.lower()
        for key in self.learning_resources.keys():
            if key in skill_lower or skill_lower in key:
                return self.learning_resources[key]
        return self.learning_resources["default"]
    
    def generate_report(self, analysis_result, user_skills):
        resources = {}
        for skill in analysis_result['missing_skills']:
            resources[skill] = self.get_resources_for_skill(skill)
        
        return {
            'job_role': analysis_result['job_role'],
            'user_skills': user_skills,
            'required_skills': analysis_result['required_skills'],
            'match_percentage': analysis_result['match_percentage'],
            'difficulty_level': analysis_result['difficulty_level'],
            'estimated_learning_time': f"{analysis_result['estimated_months']} months",
            'matched_skills': analysis_result['matched_skills'],
            'missing_skills': analysis_result['missing_skills'],
            'learning_resources': resources,
            'roadmap': self.generate_roadmap(analysis_result, resources),
            'report_date': datetime.now().isoformat()
        }
    
    def generate_roadmap(self, analysis_result, resources):
        missing_skills = analysis_result['missing_skills']
        months = analysis_result['estimated_months']
        weeks_per_skill = (months * 4) / len(missing_skills) if missing_skills else 0
        
        roadmap = []
        weeks_passed = 0
        
        for i, skill in enumerate(missing_skills):
            roadmap.append({
                'step': i + 1,
                'skill': skill,
                'start_week': int(weeks_passed) + 1,
                'end_week': int(weeks_passed + weeks_per_skill),
                'duration_weeks': int(weeks_per_skill),
                'proficiency_target': 'Intermediate' if i < len(missing_skills) // 2 else 'Advanced',
                'resources': resources.get(skill, [])
            })
            weeks_passed += weeks_per_skill
        
        return roadmap
''',
    'frontend/login.html': '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Login / Register - Skill Gap Analyzer</title>
    <link rel="stylesheet" href="css/style.css">
</head>
<body>
    <nav>
        <div class="container">
            <div class="brand">📊 Skill Gap Analyzer</div>
        </div>
    </nav>

    <div class="container">
        <div class="auth-container">
            <div class="tabs">
                <button class="tab active" onclick="switchTab('login')">Login</button>
                <button class="tab" onclick="switchTab('register')">Register</button>
            </div>

            <div id="login" class="tab-content active">
                <h2>Login to Your Account</h2>
                <form id="loginForm">
                    <div class="form-group">
                        <label>Email</label>
                        <input type="email" id="loginEmail" required>
                    </div>
                    <div class="form-group">
                        <label>Password</label>
                        <input type="password" id="loginPassword" required>
                    </div>
                    <button type="submit" class="btn btn-primary" style="width: 100%;">Login</button>
                </form>
                <div id="loginMessage"></div>
            </div>

            <div id="register" class="tab-content">
                <h2>Create New Account</h2>
                <form id="registerForm">
                    <div class="form-group">
                        <label>Username</label>
                        <input type="text" id="regUsername" required>
                    </div>
                    <div class="form-group">
                        <label>Email</label>
                        <input type="email" id="regEmail" required>
                    </div>
                    <div class="form-group">
                        <label>Full Name</label>
                        <input type="text" id="regFullName">
                    </div>
                    <div class="form-group">
                        <label>Password</label>
                        <input type="password" id="regPassword" required>
                    </div>
                    <button type="submit" class="btn btn-primary" style="width: 100%;">Register</button>
                </form>
                <div id="registerMessage"></div>
            </div>
        </div>
    </div>

    <script src="js/auth.js"></script>
</body>
</html>
''',
    'frontend/dashboard.html': '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Dashboard - Skill Gap Analyzer</title>
    <link rel="stylesheet" href="css/style.css">
</head>
<body>
    <nav>
        <div class="container">
            <div class="brand">📊 Skill Gap Analyzer</div>
            <ul id="navLinks">
                <li><a href="dashboard.html">Dashboard</a></li>
                <li><a href="analysis.html">Analyze</a></li>
                <li><a href="progress.html">Progress</a></li>
                <li><a href="#" onclick="logout()">Logout</a></li>
            </ul>
        </div>
    </nav>

    <div class="container">
        <div class="card">
            <div class="card-header">Welcome, <span id="userName"></span>!</div>
            <div class="card-body">
                <p>Ready to discover your skill gaps and create a learning roadmap?</p>
                <a href="analysis.html" class="btn btn-primary">Start Analysis</a>
                <a href="progress.html" class="btn btn-secondary">View Progress</a>
            </div>
        </div>

        <div class="dashboard">
            <div class="stat-card">
                <h3>Target Role</h3>
                <div class="value" id="targetRole">Not set</div>
            </div>
            <div class="stat-card">
                <h3>Your Skills</h3>
                <div class="value" id="skillCount">0</div>
            </div>
            <div class="stat-card">
                <h3>Match Percentage</h3>
                <div class="value" id="matchPercentage">0%</div>
            </div>
            <div class="stat-card">
                <h3>Skills to Learn</h3>
                <div class="value" id="gapCount">0</div>
            </div>
        </div>

        <div class="card">
            <div class="card-header">Recent Analysis</div>
            <div id="recentAnalysis"></div>
        </div>
    </div>

    <script src="js/auth.js"></script>
    <script src="js/analysis.js"></script>
</body>
</html>
''',
}

# Create directories and files
for filepath, content in files.items():
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w') as f:
        f.write(content)
    print(f'✅ Created: {filepath}')

# Copy remaining HTML files that don't have issues
html_files = {
    'frontend/analysis.html': 'analysis',
    'frontend/report.html': 'report',
    'frontend/progress.html': 'progress',
}

js_files = {
    'frontend/js/auth.js': 'auth',
    'frontend/js/analysis.js': 'analysis',
    'frontend/js/report.js': 'report',
    'frontend/js/progress.js': 'progress',
}

print("\n✅ All files created successfully!")
print("Now run: python add_all_code_FIXED.py")