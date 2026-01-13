# Personalized Article Recommendation System
## YeneHealth Project

### Project Overview
A personalized health article recommendation engine that provides tailored content based on users' menstrual cycle phases, symptoms, and preferences.

### Features
-   Personalized recommendations based on cycle phase
-   Symptom-based article matching
-   Real-time fetching from PubMed database
-   Intelligent caching system
-   User feedback integration
-   RESTful API endpoints

### Quick Start

1. **Clone the repository**
```bash
git clone <repository-url>
cd personalized-article-recommendation
```

2. **Set up virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment**
- Copy `.env.example` to `.env`
- Add your PubMed API key

5. **Run the application**
```bash
python run.py
```

The API will be available at `http://localhost:5000`

### API Endpoints

#### Get Recommendations
```
GET /api/recommendations/articles?user_id=xxx
```

#### Create/Update User
```
POST /api/users
Body: {
  "user_id": "user001",
  "age": 28,
  "current_phase": "follicular",
  "current_symptoms": ["fatigue", "mood_swings"]
}
```

#### Submit Feedback
```
POST /api/articles/<article_id>/feedback
Body: {
  "user_id": "user001",
  "feedback_type": "like"
}
```

### Testing
```bash
pytest tests/
```

### Performance Metrics
- Response time: <2 seconds
- Accuracy target: ≥85%
- Concurrent users: 100,000

### Team
- Student A: Personalized Article Recommendation
- Supervisor: Eliyas Woldegeorgis

### License
Academic Project - YeneHealth