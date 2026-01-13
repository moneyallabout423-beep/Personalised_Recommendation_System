import pytest
from app import create_app, db
from config import Config
from app.models import UserProfile
import json

class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'

@pytest.fixture
def client():
    app = create_app(TestConfig)
    
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            yield client
            db.drop_all()

def test_health_check(client):
    """Test health check endpoint"""
    response = client.get('/api/health')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['status'] == 'healthy'

def test_create_user(client):
    """Test user creation"""
    user_data = {
        'user_id': 'test_user',
        'age': 30,
        'cycle_length': 28,
        'current_cycle_day': 10,
        'current_phase': 'follicular',
        'current_symptoms': ['fatigue'],
        'preferences': ['nutrition']
    }
    
    response = client.post('/api/users', 
                          data=json.dumps(user_data),
                          content_type='application/json')
    
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['status'] == 'success'
    assert data['user']['user_id'] == 'test_user'

def test_get_recommendations(client):
    """Test getting recommendations"""
    # Create a user first
    user_data = {
        'user_id': 'test_user',
        'age': 28,
        'current_phase': 'menstrual',
        'current_symptoms': ['cramps', 'fatigue']
    }
    
    client.post('/api/users',
                data=json.dumps(user_data),
                content_type='application/json')
    
    # Get recommendations
    response = client.get('/api/recommendations/articles?user_id=test_user')
    
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['status'] == 'success'
    assert 'recommendations' in data

if __name__ == '__main__':
    pytest.main([__file__])