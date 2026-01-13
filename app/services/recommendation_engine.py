import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from datetime import datetime
import json
from app.models import Article, UserProfile, UserInteraction
from app.services.pubmed_fetcher import PubMedFetcher
from app import db

class RecommendationEngine:
    """Main recommendation engine for personalized article suggestions"""
    
    def __init__(self):
        self.fetcher = PubMedFetcher()
        self.vectorizer = TfidfVectorizer(max_features=100, stop_words='english')
    
    def get_personalized_recommendations(self, user_id, num_recommendations=5):
        """Get personalized article recommendations for a user"""
        
        # Get user profile
        user = UserProfile.query.get(user_id)
        if not user:
            return self._get_general_recommendations(num_recommendations)
        
        user_dict = user.to_dict()
        
        # Fetch articles based on user's current state
        articles = self._fetch_relevant_articles(user_dict)
        
        # Score and rank articles
        scored_articles = self._score_articles(articles, user_dict)
        
        # Get top recommendations
        top_articles = sorted(scored_articles, key=lambda x: x['score'], reverse=True)[:num_recommendations]
        
        # Save to database for caching
        self._save_articles_to_db(top_articles)
        
        # Track recommendation event
        self._track_recommendations(user_id, top_articles)
        
        return top_articles
    
    def _fetch_relevant_articles(self, user_profile):
        """Fetch articles relevant to user's current state"""
        articles = []
        
        # Gender-specific searches
        if user_profile.get('gender') == 'female':
            # Fetch by cycle phase (if applicable)
            phase = user_profile.get('current_phase')
            if phase and not user_profile.get('is_pregnant'):
                phase_results = self.fetcher.search_by_cycle_phase(phase)
                if phase_results and 'esearchresult' in phase_results:
                    article_ids = phase_results['esearchresult']['idlist'][:10]
                    articles.extend(self.fetcher.fetch_article_details(article_ids))
            
            # Pregnancy-related articles
            if user_profile.get('is_pregnant'):
                pregnancy_results = self.fetcher.search_articles('pregnancy health nutrition exercise', max_results=10)
                if pregnancy_results and 'esearchresult' in pregnancy_results:
                    article_ids = pregnancy_results['esearchresult']['idlist'][:5]
                    articles.extend(self.fetcher.fetch_article_details(article_ids))
            
            # Menopause-related articles
            if user_profile.get('menopause_status') in ['peri', 'post']:
                menopause_results = self.fetcher.search_articles('menopause symptoms management health', max_results=10)
                if menopause_results and 'esearchresult' in menopause_results:
                    article_ids = menopause_results['esearchresult']['idlist'][:5]
                    articles.extend(self.fetcher.fetch_article_details(article_ids))
        
        elif user_profile.get('gender') == 'male':
            # Male-specific health searches
            male_health_results = self.fetcher.search_articles('male health testosterone prostate fitness', max_results=10)
            if male_health_results and 'esearchresult' in male_health_results:
                article_ids = male_health_results['esearchresult']['idlist'][:10]
                articles.extend(self.fetcher.fetch_article_details(article_ids))
        
        # General health searches (for all genders)
        # Based on health conditions
        conditions = user_profile.get('health_conditions', [])
        if conditions:
            for condition in conditions[:3]:  # Limit to top 3 conditions
                condition_results = self.fetcher.search_articles(f"{condition} management treatment", max_results=5)
                if condition_results and 'esearchresult' in condition_results:
                    article_ids = condition_results['esearchresult']['idlist'][:3]
                    articles.extend(self.fetcher.fetch_article_details(article_ids))
        
        # Based on symptoms
        symptoms = user_profile.get('current_symptoms', [])
        if symptoms:
            symptom_results = self.fetcher.search_by_symptoms(symptoms)
            if symptom_results and 'esearchresult' in symptom_results:
                article_ids = symptom_results['esearchresult']['idlist'][:10]
                articles.extend(self.fetcher.fetch_article_details(article_ids))
        
        # Based on fitness goals
        fitness_goals = user_profile.get('fitness_goals', [])
        if fitness_goals:
            for goal in fitness_goals[:2]:
                fitness_results = self.fetcher.search_articles(f"{goal} fitness exercise", max_results=5)
                if fitness_results and 'esearchresult' in fitness_results:
                    article_ids = fitness_results['esearchresult']['idlist'][:3]
                    articles.extend(self.fetcher.fetch_article_details(article_ids))
        
        # Based on BMI/health status
        health_status = user_profile.get('health_status')
        if health_status and health_status != 'healthy':
            status_results = self.fetcher.search_articles(f"{health_status} diet exercise health", max_results=5)
            if status_results and 'esearchresult' in status_results:
                article_ids = status_results['esearchresult']['idlist'][:5]
                articles.extend(self.fetcher.fetch_article_details(article_ids))
        
        # Remove duplicates
        seen_ids = set()
        unique_articles = []
        for article in articles:
            if article['id'] not in seen_ids:
                seen_ids.add(article['id'])
                unique_articles.append(article)
        
        return unique_articles
    
    def _score_articles(self, articles, user_profile):
        """Score articles based on relevance to user"""
        scored_articles = []
        
        for article in articles:
            score = 0.0
            abstract_lower = str(article.get('abstract', '')).lower()
            
            # Gender-specific scoring
            if user_profile.get('gender') == 'female':
                # Phase relevance scoring (if applicable)
                phase = user_profile.get('current_phase', '')
                if phase and phase.lower() in abstract_lower:
                    score += 0.25
                
                # Pregnancy relevance
                if user_profile.get('is_pregnant') and 'pregnancy' in abstract_lower:
                    score += 0.3
                
                # Menopause relevance
                if user_profile.get('menopause_status') in ['peri', 'post'] and 'menopause' in abstract_lower:
                    score += 0.25
            
            elif user_profile.get('gender') == 'male':
                # Male-specific health scoring
                male_keywords = ['testosterone', 'prostate', 'erectile', 'male']
                for keyword in male_keywords:
                    if keyword in abstract_lower:
                        score += 0.15
            
            # General scoring (all genders)
            # Symptom relevance scoring
            symptoms = user_profile.get('current_symptoms', [])
            for symptom in symptoms:
                if symptom.lower() in abstract_lower:
                    score += 0.2
            
            # Health condition relevance
            conditions = user_profile.get('health_conditions', [])
            for condition in conditions:
                if condition.lower() in abstract_lower:
                    score += 0.25
            
            # Fitness goal relevance
            fitness_goals = user_profile.get('fitness_goals', [])
            for goal in fitness_goals:
                if goal.lower() in abstract_lower:
                    score += 0.15
            
            # Activity level relevance
            activity = user_profile.get('activity_level', '')
            if activity and activity.lower() in abstract_lower:
                score += 0.1
            
            # Recency scoring
            pub_date = article.get('publication_date')
            if pub_date:
                days_old = (datetime.now() - pub_date).days
                if days_old < 365:
                    score += 0.2
                elif days_old < 730:
                    score += 0.1
            
            # Preference matching
            preferences = user_profile.get('preferences', [])
            keywords = article.get('keywords', [])
            for keyword in keywords:
                if any(pref.lower() in keyword.lower() for pref in preferences):
                    score += 0.1
            
            # Add categorization
            article['category'] = self._categorize_article(article)
            article['relevance_tags'] = self._get_relevance_tags(article, user_profile)
            article['score'] = min(score, 1.0)  # Cap at 1.0
            
            scored_articles.append(article)
        
        return scored_articles
    
    def _get_relevance_tags(self, article, user_profile):
        """Get relevance tags for why article was recommended"""
        tags = []
        abstract_lower = str(article.get('abstract', '')).lower()
        
        if user_profile.get('gender') == 'female':
            if user_profile.get('current_phase') and user_profile.get('current_phase').lower() in abstract_lower:
                tags.append(f"Cycle Phase: {user_profile.get('current_phase')}")
            if user_profile.get('is_pregnant') and 'pregnancy' in abstract_lower:
                tags.append("Pregnancy")
        
        for symptom in user_profile.get('current_symptoms', []):
            if symptom.lower() in abstract_lower:
                tags.append(f"Symptom: {symptom}")
        
        for condition in user_profile.get('health_conditions', []):
            if condition.lower() in abstract_lower:
                tags.append(f"Condition: {condition}")
        
        return tags
    
    def _categorize_article(self, article):
        """Categorize article based on content"""
        abstract = str(article.get('abstract', '')).lower()
        title = str(article.get('title', '')).lower()
        content = abstract + ' ' + title
        
        categories = {
            'nutrition': ['nutrition', 'diet', 'food', 'vitamin', 'mineral', 'supplement'],
            'exercise': ['exercise', 'fitness', 'workout', 'physical activity', 'training'],
            'medical': ['treatment', 'medication', 'therapy', 'diagnosis', 'surgery'],
            'wellness': ['wellness', 'self-care', 'mental health', 'stress', 'mindfulness'],
            'reproductive': ['pregnancy', 'fertility', 'contraception', 'reproductive'],
            'hormonal': ['hormone', 'testosterone', 'estrogen', 'menopause', 'puberty'],
            'chronic': ['diabetes', 'hypertension', 'heart disease', 'cancer'],
            'research': ['study', 'research', 'trial', 'investigation', 'analysis']
        }
        
        for category, keywords in categories.items():
            if any(keyword in content for keyword in keywords):
                return category
        
        return 'general'
    
    def _save_articles_to_db(self, articles):
        """Save articles to database for caching"""
        for article_data in articles:
            existing = Article.query.get(article_data['id'])
            if not existing:
                article = Article(
                    id=article_data['id'],
                    title=article_data.get('title', ''),
                    abstract=article_data.get('abstract', ''),
                    authors=json.dumps(article_data.get('authors', [])),
                    publication_date=article_data.get('publication_date'),
                    journal=article_data.get('journal', ''),
                    keywords=json.dumps(article_data.get('keywords', [])),
                    category=article_data.get('category', 'general'),
                    cycle_phases=json.dumps(article_data.get('cycle_phases', [])),
                    symptoms=json.dumps(article_data.get('symptoms', [])),
                    relevance_score=article_data.get('score', 0.0)
                )
                db.session.add(article)
        
        try:
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            print(f"Error saving articles: {e}")
    
    def _track_recommendations(self, user_id, articles):
        """Track what articles were recommended to user"""
        for article in articles:
            interaction = UserInteraction(
                user_id=user_id,
                article_id=article['id'],
                interaction_type='recommended'
            )
            db.session.add(interaction)
        
        try:
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            print(f"Error tracking recommendations: {e}")
    
    def _get_general_recommendations(self, num_recommendations):
        """Get general recommendations when user profile is not available"""
        results = self.fetcher.search_articles('general health wellness nutrition exercise', max_results=20)
        
        if results and 'esearchresult' in results:
            article_ids = results['esearchresult']['idlist'][:num_recommendations]
            articles = self.fetcher.fetch_article_details(article_ids)
            
            for article in articles:
                article['score'] = 0.5
                article['category'] = self._categorize_article(article)
                article['relevance_tags'] = ['General Health']
            
            return articles
        
        return []
    
    def get_similar_articles(self, article_id, num_similar=3):
        """Get articles similar to a given article"""
        article = Article.query.get(article_id)
        if not article:
            return []
        
        similar_articles = Article.query.filter(
            Article.category == article.category,
            Article.id != article_id
        ).limit(num_similar * 2).all()
        
        if not similar_articles:
            return []
        
        abstracts = [article.abstract] + [a.abstract for a in similar_articles]
        
        try:
            tfidf_matrix = self.vectorizer.fit_transform(abstracts)
            similarities = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:])[0]
            top_indices = similarities.argsort()[-num_similar:][::-1]
            return [similar_articles[i].to_dict() for i in top_indices]
        except:
            return [a.to_dict() for a in similar_articles[:num_similar]]
    
    def update_user_feedback(self, user_id, article_id, feedback_type):
        """Update recommendation model based on user feedback"""
        interaction = UserInteraction(
            user_id=user_id,
            article_id=article_id,
            interaction_type=feedback_type
        )
        db.session.add(interaction)
        
        if feedback_type == 'view':
            article = Article.query.get(article_id)
            if article:
                article.view_count += 1
        
        try:
            db.session.commit()
            return True
        except Exception as e:
            db.session.rollback()
            print(f"Error updating feedback: {e}")
            return False