import math
from geopy.distance import geodesic
from typing import List, Dict
from sqlalchemy.orm import Session
from .models import Need, Volunteer

class MatchingEngine:
    
    @staticmethod
    def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        if None in [lat1, lon1, lat2, lon2]:
            return float('inf')
        return geodesic((lat1, lon1), (lat2, lon2)).kilometers
    
    @staticmethod
    def skill_match_score(need: Need, volunteer: Volunteer) -> float:
        if not volunteer.skills:
            return 0.5
        
        category_skills = {
            'food': ['food_distribution', 'cooking', 'logistics', 'supply_chain'],
            'medical': ['first_aid', 'doctor', 'nurse', 'medical', 'paramedic'],
            'water': ['plumbing', 'water_treatment', 'logistics'],
            'shelter': ['construction', 'carpentry', 'engineering'],
            'education': ['teaching', 'mentoring', 'childcare', 'training'],
            'sanitation': ['cleaning', 'waste_management', 'health_safety']
        }
        
        required_skills = category_skills.get(need.category, [])
        if not required_skills:
            return 0.5
        
        volunteer_skills = [s.strip().lower() for s in volunteer.skills.split(',')]
        matches = sum(1 for skill in required_skills if skill in volunteer_skills)
        
        if matches > 0:
            return min(1.0, matches / len(required_skills))
        return 0.2
    
    @staticmethod
    def find_best_matches(db: Session, need_id: int, top_k: int = 5) -> List[Dict]:
        need = db.query(Need).filter(Need.id == need_id).first()
        if not need:
            return []
        
        volunteers = db.query(Volunteer).filter(
            Volunteer.active == True,
            Volunteer.lat.isnot(None),
            Volunteer.lon.isnot(None)
        ).all()
        
        matches = []
        
        for volunteer in volunteers:
            distance = MatchingEngine.calculate_distance(
                need.lat, need.lon,
                volunteer.lat, volunteer.lon
            )
            
            if distance > volunteer.max_travel_km:
                continue
            
            distance_score = max(0, 1 - (distance / volunteer.max_travel_km))
            skill_score = MatchingEngine.skill_match_score(need, volunteer)
            
            # Calculate match score (0-100)
            match_score = (0.6 * distance_score + 0.4 * skill_score) * 100
            
            # Boost for high urgency needs
            if need.urgency_score >= 80:
                match_score *= 1.2
            
            match_score = min(100, match_score)
            
            matches.append({
                'volunteer_id': volunteer.id,
                'name': volunteer.name,
                'phone': volunteer.phone,
                'distance_km': round(distance, 2),
                'match_score': round(match_score, 2),
                'skills': volunteer.skills
            })
        
        matches.sort(key=lambda x: x['match_score'], reverse=True)
        return matches[:top_k]
    
    @staticmethod
    def auto_assign_volunteers(db: Session, need_id: int) -> Dict:
        matches = MatchingEngine.find_best_matches(db, need_id, top_k=3)
        
        if not matches:
            return {'status': 'no_volunteers_found'}
        
        assigned = []
        for match in matches[:2]:  # Assign top 2 volunteers
            assigned.append({
                'volunteer_name': match['name'],
                'match_score': match['match_score']
            })
        
        return {
            'status': 'assigned',
            'need_id': need_id,
            'assigned_volunteers': assigned,
            'message': f"Assigned {len(assigned)} volunteers to this need"
        }
