from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from app.services import RecommendationEngine
from app.models import UserProfile, Article
from app import db
import json
from datetime import datetime

frontend_bp = Blueprint('frontend', __name__)
recommendation_engine = RecommendationEngine()

@frontend_bp.route('/')
def index():
    """Home page"""
    return render_template('index.html')

@frontend_bp.route('/profile', methods=['GET', 'POST'])
def profile():
    """User profile setup page"""
    if request.method == 'POST':
        # Get form data
        user_id = request.form.get('user_id', 'user_' + str(datetime.now().timestamp()))
        
        # Check if user exists
        user = UserProfile.query.get(user_id)
        if not user:
            user = UserProfile(id=user_id)
        
        # Update basic information
        user.age = int(request.form.get('age', 25))
        user.gender = request.form.get('gender', 'other')
        user.height = float(request.form.get('height', 170))
        user.weight = float(request.form.get('weight', 70))
        user.activity_level = request.form.get('activity_level', 'moderate')
        user.bmi = user.calculate_bmi()
        
        # Female-specific information
        if user.gender == 'female':
            user.cycle_length = int(request.form.get('cycle_length', 28))
            user.current_cycle_day = int(request.form.get('cycle_day', 1)) if request.form.get('cycle_day') else None
            user.is_pregnant = request.form.get('is_pregnant') == 'yes'
            user.is_breastfeeding = request.form.get('is_breastfeeding') == 'yes'
            user.menopause_status = request.form.get('menopause_status', 'pre')
            user.current_phase = user.calculate_cycle_phase()
        
        # Get symptoms (checkboxes) - different options based on gender
        symptoms = []
        if user.gender == 'female':
            female_symptoms = ['cramps', 'fatigue', 'mood_swings', 'bloating', 'headache', 'acne', 'hot_flashes', 'breast_tenderness']
            for symptom in female_symptoms:
                if request.form.get(f'symptom_{symptom}'):
                    symptoms.append(symptom)
        else:
            general_symptoms = ['fatigue', 'headache', 'stress', 'insomnia', 'back_pain', 'joint_pain', 'digestive_issues']
            for symptom in general_symptoms:
                if request.form.get(f'symptom_{symptom}'):
                    symptoms.append(symptom)
        user.current_symptoms = json.dumps(symptoms)
        
        # Get health conditions (expanded list)
        conditions = []
        condition_list = ['diabetes', 'hypertension', 'high_bp', 'heart_disease', 'asthma', 
                         'thyroid', 'pcos', 'endometriosis', 'fibroids', 'anemia', 
                         'depression', 'anxiety', 'arthritis', 'osteoporosis']
        for condition in condition_list:
            if request.form.get(f'condition_{condition}'):
                conditions.append(condition)
        user.health_conditions = json.dumps(conditions)
        
        # Get fitness goals
        fitness_goals = []
        goals_list = ['weight_loss', 'muscle_gain', 'endurance', 'flexibility', 'strength', 'general_fitness']
        for goal in goals_list:
            if request.form.get(f'goal_{goal}'):
                fitness_goals.append(goal)
        user.fitness_goals = json.dumps(fitness_goals)
        
        # Get medications
        medications = request.form.get('medications', '').split(',')
        medications = [med.strip() for med in medications if med.strip()]
        user.medications = json.dumps(medications)
        
        # Get allergies
        allergies = request.form.get('allergies', '').split(',')
        allergies = [allergy.strip() for allergy in allergies if allergy.strip()]
        user.allergies = json.dumps(allergies)
        
        # Get preferences
        preferences = []
        pref_list = ['nutrition', 'exercise', 'wellness', 'medical', 'mental_health', 
                    'preventive_care', 'alternative_medicine', 'research']
        for pref in pref_list:
            if request.form.get(f'pref_{pref}'):
                preferences.append(pref)
        user.preferences = json.dumps(preferences)
        
        db.session.add(user)
        db.session.commit()
        
        # Store user_id in session
        session['user_id'] = user_id
        
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('frontend.recommendations'))
    
    # GET request - show form
    user_id = session.get('user_id')
    user = None
    if user_id:
        user = UserProfile.query.get(user_id)
    
    return render_template('profile.html', user=user)

@frontend_bp.route('/recommendations')
def recommendations():
    """Show personalized article recommendations"""
    user_id = session.get('user_id')
    
    if not user_id:
        flash('Please set up your profile first', 'warning')
        return redirect(url_for('frontend.profile'))
    
    user = UserProfile.query.get(user_id)
    if not user:
        flash('Please set up your profile first', 'warning')
        return redirect(url_for('frontend.profile'))
    
    # Get recommendations
    try:
        articles = recommendation_engine.get_personalized_recommendations(user_id, num_recommendations=5)
    except Exception as e:
        flash(f'Error getting recommendations: {str(e)}', 'danger')
        articles = []
    
    return render_template('recommendations.html', user=user, articles=articles)

@frontend_bp.route('/article/<article_id>')
def view_article(article_id):
    """View single article details"""
    article = Article.query.get(article_id)
    
    if not article:
        from app.services import PubMedFetcher
        fetcher = PubMedFetcher()
        articles = fetcher.fetch_article_details([article_id])
        
        if articles:
            article_data = articles[0]
        else:
            flash('Article not found', 'danger')
            return redirect(url_for('frontend.recommendations'))
    else:
        article_data = article.to_dict()
    
    # Get similar articles
    similar = recommendation_engine.get_similar_articles(article_id, num_similar=3)
    
    # Track view
    user_id = session.get('user_id')
    if user_id:
        recommendation_engine.update_user_feedback(user_id, article_id, 'view')
    
    return render_template('article.html', article=article_data, similar_articles=similar)

@frontend_bp.route('/feedback', methods=['POST'])
def submit_feedback():
    """Submit article feedback"""
    data = request.get_json()
    user_id = session.get('user_id')
    
    if not user_id:
        return {'status': 'error', 'message': 'Not logged in'}, 401
    
    article_id = data.get('article_id')
    feedback_type = data.get('feedback_type')
    
    success = recommendation_engine.update_user_feedback(user_id, article_id, feedback_type)
    
    if success:
        return {'status': 'success'}
    else:
        return {'status': 'error'}, 500