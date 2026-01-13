from app import create_app, db
from config import Config

app = create_app(Config)

if __name__ == '__main__':
    with app.app_context():
        # Create all database tables
        db.create_all()
        
        print("=" * 50)
        print("Personalized Article Recommendation System")
        print("YeneHealth Project")
        print("=" * 50)
        print(f"API Running on: http://localhost:5000")
        print(f"PubMed API Key: {'Configured' if Config.PUBMED_API_KEY else 'Not configured'}")
        print("=" * 50)
        print("\nAvailable Endpoints:")
        print("GET  /api/recommendations/articles?user_id=xxx")
        print("GET  /api/articles/<article_id>")
        print("GET  /api/articles/<article_id>/similar")
        print("POST /api/articles/<article_id>/feedback")
        print("POST /api/users")
        print("GET  /api/users/<user_id>")
        print("PUT  /api/users/<user_id>/symptoms")
        print("PUT  /api/users/<user_id>/cycle")
        print("GET  /api/health")
        print("=" * 50)
    
    app.run(debug=True, host='0.0.0.0', port=5000)