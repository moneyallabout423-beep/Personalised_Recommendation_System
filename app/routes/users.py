from flask import Blueprint, jsonify, request
from app.models import UserProfile
from app import db
from datetime import datetime
import json

users_bp = Blueprint('users', __name__)

@users_bp.route('/users', methods=['POST'])
def create_user():
    """Create or update user profile"""
    data = request.get_json()
    
    user_id = data.get('user_id', 'default_user')
    
    # Check if user exists
    user = UserProfile.query.get(user_id)
    
    if not user:
        user = UserProfile(id=user_id)
    
    # Update user fields
    user.age = data.get('age', user.age)
    user.cycle_length = data.get('cycle_length', 28)
    user.current_cycle_day = data.get('current_cycle_day')
    user.current_phase = data.get('current_phase')
    
    if data.get('last_period_date'):
        user.last_period_date = datetime.fromisoformat(data['last_period_date'])
    
    user.health_conditions = json.dumps(data.get('health_conditions', []))
    user.current_symptoms = json.dumps(data.get('current_symptoms', []))
    user.preferences = json.dumps(data.get('preferences', []))
    
    db.session.add(user)
    
    try:
        db.session.commit()
        return jsonify({
            'status': 'success',
            'user': user.to_dict()
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@users_bp.route('/users/<user_id>', methods=['GET'])
def get_user(user_id):
    """Get user profile"""
    user = UserProfile.query.get(user_id)
    
    if not user:
        return jsonify({
            'status': 'error',
            'message': 'User not found'
        }), 404
    
    return jsonify({
        'status': 'success',
        'user': user.to_dict()
    })

@users_bp.route('/users/<user_id>/symptoms', methods=['PUT'])
def update_symptoms(user_id):
    """Update user's current symptoms"""
    data = request.get_json()
    
    user = UserProfile.query.get(user_id)
    if not user:
        return jsonify({
            'status': 'error',
            'message': 'User not found'
        }), 404
    
    user.current_symptoms = json.dumps(data.get('symptoms', []))
    user.updated_at = datetime.utcnow()
    
    try:
        db.session.commit()
        
        # Clear recommendations cache
        from app.services import cache
        cache.delete(f"recommendations_{user_id}")
        
        return jsonify({
            'status': 'success',
            'message': 'Symptoms updated'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@users_bp.route('/users/<user_id>/cycle', methods=['PUT'])
def update_cycle(user_id):
    """Update user's cycle information"""
    data = request.get_json()
    
    user = UserProfile.query.get(user_id)
    if not user:
        return jsonify({
            'status': 'error',
            'message': 'User not found'
        }), 404
    
    user.current_cycle_day = data.get('cycle_day')
    user.current_phase = data.get('phase')
    user.updated_at = datetime.utcnow()
    
    try:
        db.session.commit()
        
        # Clear recommendations cache
        from app.services import cache
        cache.delete(f"recommendations_{user_id}")
        
        return jsonify({
            'status': 'success',
            'message': 'Cycle information updated'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500