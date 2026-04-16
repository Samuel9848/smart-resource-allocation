import math
from datetime import datetime, timedelta
from .models import Need

class UrgencyCalculator:
    
    @staticmethod
    def calculate_urgency(need: Need) -> float:
        """
        Calculate urgency score based on multiple factors
        Score range: 0-100
        """
        
        # Factor weights
        weights = {
            'severity': 0.35,
            'time_sensitivity': 0.30,
            'population': 0.20,
            'resource_gap': 0.15
        }
        
        # 1. Severity score (1-10) -> (0-100)
        severity_score = (need.severity / 10) * 100
        
        # 2. Time sensitivity with exponential decay
        hours_passed = (datetime.utcnow() - need.reported_at).total_seconds() / 3600
        if hours_passed <= 6:
            time_score = 100
        elif hours_passed <= 12:
            time_score = 80 - (hours_passed - 6) * 3.33
        elif hours_passed <= 24:
            time_score = 60 - (hours_passed - 12) * 2.5
        elif hours_passed <= 48:
            time_score = 30 - (hours_passed - 24) * 1.25
        else:
            time_score = max(0, 10 - (hours_passed - 48) * 0.5)
        
        # Apply time sensitivity factor from need
        time_score = time_score * (need.time_sensitivity / 10)
        
        # 3. Population affected score
        population_score = min(100, (need.population_affected / 1000) * 100)
        
        # 4. Resource gap score (higher gap = higher urgency)
        if need.volunteer_count_needed > 0:
            gap_ratio = need.volunteer_count_assigned / need.volunteer_count_needed
            if gap_ratio >= 1:
                resource_score = 0
            else:
                resource_score = (1 - gap_ratio) * 100
        else:
            resource_score = 0
        
        # Calculate weighted score
        urgency = (
            weights['severity'] * severity_score +
            weights['time_sensitivity'] * time_score +
            weights['population'] * population_score +
            weights['resource_gap'] * resource_score
        )
        
        # Bonus: If need is escalated, add 20 points
        if need.last_escalated_at and hours_passed > 24:
            urgency += 20
        
        return min(100, urgency)
    
    @staticmethod
    def get_urgency_level(score: float) -> str:
        """Convert numeric score to urgency level"""
        if score >= 80:
            return "critical"
        elif score >= 60:
            return "high"
        elif score >= 40:
            return "medium"
        elif score >= 20:
            return "low"
        else:
            return "very_low"