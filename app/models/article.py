from app import db
from datetime import datetime
import json

class Article(db.Model):
    """Article model for storing fetched articles"""
    __tablename__ = 'articles'
    
    id = db.Column(db.String(20), primary_key=True)
    title = db.Column(db.String(500), nullable=False)
    abstract = db.Column(db.Text)
    authors = db.Column(db.Text)  # JSON string
    publication_date = db.Column(db.DateTime)
    journal = db.Column(db.String(200))
    keywords = db.Column(db.Text)  # JSON string
    
    # Categorization for recommendation
    category = db.Column(db.String(100))
    cycle_phases = db.Column(db.Text)  # JSON string of relevant phases
    symptoms = db.Column(db.Text)  # JSON string of addressed symptoms
    
    # Metadata
    fetch_date = db.Column(db.DateTime, default=datetime.utcnow)
    relevance_score = db.Column(db.Float, default=0.0)
    view_count = db.Column(db.Integer, default=0)
    
    def to_dict(self):
        """Convert article to dictionary"""
        return {
            'id': self.id,
            'title': self.title,
            'abstract': self.abstract,
            'authors': json.loads(self.authors) if self.authors else [],
            'publication_date': self.publication_date.isoformat() if self.publication_date else None,
            'journal': self.journal,
            'keywords': json.loads(self.keywords) if self.keywords else [],
            'category': self.category,
            'cycle_phases': json.loads(self.cycle_phases) if self.cycle_phases else [],
            'symptoms': json.loads(self.symptoms) if self.symptoms else [],
            'relevance_score': self.relevance_score
        }

class UserInteraction(db.Model):
    """Track user interactions with articles"""
    __tablename__ = 'user_interactions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(50), nullable=False)
    article_id = db.Column(db.String(20), db.ForeignKey('articles.id'), nullable=False)
    interaction_type = db.Column(db.String(20))  # view, like, share
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    article = db.relationship('Article', backref='interactions')