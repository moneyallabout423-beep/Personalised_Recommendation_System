from app import db
from datetime import datetime
import json

class UserProfile(db.Model):
    """User profile model - supports both male and female users"""
    __tablename__ = 'user_profiles'
    
    id = db.Column(db.String(50), primary_key=True)
    
    # Basic Information
    age = db.Column(db.Integer)
    gender = db.Column(db.String(10))  # male, female, other
    height = db.Column(db.Float)  # in cm
    weight = db.Column(db.Float)  # in kg
    bmi = db.Column(db.Float)  # calculated BMI
    activity_level = db.Column(db.String(20))  # sedentary, moderate, active, very_active
    
    # Female-specific cycle information
    cycle_length = db.Column(db.Integer, default=28)
    last_period_date = db.Column(db.DateTime)
    current_cycle_day = db.Column(db.Integer)
    current_phase = db.Column(db.String(20))  # follicular, ovulatory, luteal, menstrual
    is_pregnant = db.Column(db.Boolean, default=False)
    is_breastfeeding = db.Column(db.Boolean, default=False)
    menopause_status = db.Column(db.String(20))  # pre, peri, post
    
    # General Health information (for all genders)
    health_conditions = db.Column(db.Text)  # JSON string
    current_symptoms = db.Column(db.Text)  # JSON string
    medications = db.Column(db.Text)  # JSON string
    allergies = db.Column(db.Text)  # JSON string
    preferences = db.Column(db.Text)  # JSON string of topic preferences
    fitness_goals = db.Column(db.Text)  # JSON string
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def calculate_bmi(self):
        """Calculate BMI from height and weight"""
        if self.height and self.weight:
            height_m = self.height / 100  # Convert cm to meters
            return round(self.weight / (height_m ** 2), 1)
        return None
    
    def calculate_cycle_phase(self):
        """Calculate current cycle phase based on cycle day (for females only)"""
        if self.gender != 'female' or not self.current_cycle_day:
            return None
        
        day = self.current_cycle_day
        if day <= 7:
            return "menstrual"
        elif day <= 14:
            return "follicular"
        elif day <= 16:
            return "ovulatory"
        else:
            return "luteal"
    
    def get_health_status(self):
        """Get general health status based on BMI and other factors"""
        bmi = self.calculate_bmi()
        if not bmi:
            return "unknown"
        
        if bmi < 18.5:
            return "underweight"
        elif bmi < 25:
            return "healthy"
        elif bmi < 30:
            return "overweight"
        else:
            return "obese"
    
    def to_dict(self):
        """Convert user profile to dictionary"""
        return {
            'id': self.id,
            'age': self.age,
            'gender': self.gender,
            'height': self.height,
            'weight': self.weight,
            'bmi': self.calculate_bmi(),
            'activity_level': self.activity_level,
            'health_status': self.get_health_status(),
            'cycle_length': self.cycle_length if self.gender == 'female' else None,
            'current_cycle_day': self.current_cycle_day if self.gender == 'female' else None,
            'current_phase': self.current_phase or self.calculate_cycle_phase() if self.gender == 'female' else None,
            'is_pregnant': self.is_pregnant if self.gender == 'female' else None,
            'is_breastfeeding': self.is_breastfeeding if self.gender == 'female' else None,
            'menopause_status': self.menopause_status if self.gender == 'female' else None,
            'health_conditions': json.loads(self.health_conditions) if self.health_conditions else [],
            'current_symptoms': json.loads(self.current_symptoms) if self.current_symptoms else [],
            'medications': json.loads(self.medications) if self.medications else [],
            'allergies': json.loads(self.allergies) if self.allergies else [],
            'preferences': json.loads(self.preferences) if self.preferences else [],
            'fitness_goals': json.loads(self.fitness_goals) if self.fitness_goals else []
        }