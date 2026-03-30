from flask import Blueprint, request, jsonify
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
