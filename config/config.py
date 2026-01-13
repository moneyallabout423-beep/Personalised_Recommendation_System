import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    # Flask
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = os.getenv('FLASK_ENV', 'development') == 'development'
    
    # Database
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///articles.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # PubMed API
    PUBMED_API_KEY = os.getenv('PUBMED_API_KEY')
    PUBMED_BASE_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
    
    # Cache
    CACHE_TYPE = "simple"  # Can be changed to "redis" if Redis is available
    CACHE_DEFAULT_TIMEOUT = 3600  # 1 hour
    
    # Application settings
    ARTICLES_PER_PAGE = 5
    MAX_SEARCH_RESULTS = 100
    
    # Rate limiting
    MAX_REQUESTS_PER_SECOND = 10 if PUBMED_API_KEY else 3