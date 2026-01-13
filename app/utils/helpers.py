from datetime import datetime, timedelta

def calculate_cycle_phase(cycle_day, cycle_length=28):
    """Calculate menstrual cycle phase based on day"""
    if cycle_day <= 7:
        return "menstrual"
    elif cycle_day <= 14:
        return "follicular"
    elif cycle_day <= 16:
        return "ovulatory"
    else:
        return "luteal"

def calculate_next_period(last_period_date, cycle_length=28):
    """Calculate next period date"""
    if isinstance(last_period_date, str):
        last_period_date = datetime.fromisoformat(last_period_date)
    
    return last_period_date + timedelta(days=cycle_length)

def format_date(date):
    """Format date for display"""
    if isinstance(date, str):
        date = datetime.fromisoformat(date)
    
    return date.strftime('%Y-%m-%d')

def parse_symptoms(symptom_string):
    """Parse comma-separated symptoms"""
    if not symptom_string:
        return []
    
    return [s.strip() for s in symptom_string.split(',')]