from flask import Blueprint, jsonify, request
from app.services import RecommendationEngine, cache
from app.models import Article, UserInteraction
from app import db

articles_bp = Blueprint('articles', __name__)
recommendation_engine = RecommendationEngine()

@articles_bp.route('/recommendations/articles', methods=['GET'])
def get_article_recommendations():
    """Get personalized article recommendations"""
    
    # Get user ID from request (in production, this would come from auth)
    user_id = request.args.get('user_id', 'default_user')
    
    # Check cache first
    cache_key = f"recommendations_{user_id}"
    cached_results = cache.get(cache_key)
    
    if cached_results:
        return jsonify({
            'status': 'success',
            'source': 'cache',
            'recommendations': cached_results
        })
    
    # Get fresh recommendations
    try:
        recommendations = recommendation_engine.get_personalized_recommendations(
            user_id, 
            num_recommendations=5
        )
        
        # Cache the results
        cache.set(cache_key, recommendations, timeout=1800)  # 30 minutes
        
        return jsonify({
            'status': 'success',
            'source': 'fresh',
            'recommendations': recommendations
        })
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@articles_bp.route('/articles/<article_id>', methods=['GET'])
def get_article(article_id):
    """Get specific article details"""
    article = Article.query.get(article_id)
    
    if not article:
        return jsonify({
            'status': 'error',
            'message': 'Article not found'
        }), 404
    
    return jsonify({
        'status': 'success',
        'article': article.to_dict()
    })

@articles_bp.route('/articles/<article_id>/similar', methods=['GET'])
def get_similar_articles(article_id):
    """Get articles similar to the given article"""
    try:
        similar = recommendation_engine.get_similar_articles(article_id)
        
        return jsonify({
            'status': 'success',
            'similar_articles': similar
        })
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@articles_bp.route('/articles/<article_id>/feedback', methods=['POST'])
def submit_feedback(article_id):
    """Submit user feedback for an article"""
    data = request.get_json()
    
    user_id = data.get('user_id', 'default_user')
    feedback_type = data.get('feedback_type', 'view')  # view, like, share
    
    if feedback_type not in ['view', 'like', 'share', 'dislike']:
        return jsonify({
            'status': 'error',
            'message': 'Invalid feedback type'
        }), 400
    
    success = recommendation_engine.update_user_feedback(
        user_id, article_id, feedback_type
    )
    
    if success:
        # Clear cache for this user
        cache.delete(f"recommendations_{user_id}")
        
        return jsonify({
            'status': 'success',
            'message': 'Feedback recorded'
        })
    else:
        return jsonify({
            'status': 'error',
            'message': 'Failed to record feedback'
        }), 500

@articles_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'Article Recommendation API',
        'version': '1.0.0'
    })