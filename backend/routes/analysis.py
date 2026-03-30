from flask import Blueprint, request, jsonify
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
