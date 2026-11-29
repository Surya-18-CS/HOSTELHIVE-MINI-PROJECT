from app.models import EmployeeProfile

class EmployeeRecommendationAiService:
    """Intelligent recommendation of hostel maintenance staff based on real qualifications,
    specialization, assigned hostel, workload, and availability.
    """
    
    SPECIALIZATION_MAPPING = {
        'Electricity': ['Electrician', 'General Maintenance'],
        'Water Supply': ['Plumber', 'General Maintenance'],
        'Plumbing': ['Plumber', 'General Maintenance'],
        'Wi-Fi / Internet': ['Wi-Fi / Networking Technician', 'General Maintenance'],
        'Cleanliness': ['Housekeeping Staff', 'Room Keeper', 'General Maintenance'],
        'Furniture': ['Carpenter', 'General Maintenance'],
        'Room Maintenance': ['General Maintenance', 'Carpenter', 'Electrician', 'Plumber'],
        'Other': ['General Maintenance']
    }
    
    @classmethod
    def get_recommendations_for_complaint(cls, complaint):
        """Analyzes complaint requirements and returns ranked employee recommendations with transparent scoring.
        Returns: list of dicts: [
           {
             'employee': EmployeeProfile,
             'score': float, # 0 to 100
             'match_level': 'Strong' | 'Moderate' | 'General',
             'reasons': list of str,
             'is_assigned_hostel': bool,
             'current_workload': int
           }
        ]
        """
        employees = EmployeeProfile.query.filter_by(status='active').all()
        if not employees:
            return []
            
        target_specializations = cls.SPECIALIZATION_MAPPING.get(complaint.category, ['General Maintenance'])
        results = []
        
        for emp in employees:
            score = 0.0
            reasons = []
            
            # 1. Specialization Match (up to 40 pts)
            if emp.specialization in target_specializations:
                if emp.specialization == target_specializations[0]:
                    score += 40.0
                    reasons.append(f"Direct specialization match as {emp.specialization}.")
                else:
                    score += 25.0
                    reasons.append(f"Secondary applicable trade as {emp.specialization}.")
            else:
                score += 10.0
                reasons.append(f"Cross-disciplinary maintenance staff ({emp.specialization}).")
                
            # 2. Hostel Allocation Match (up to 25 pts)
            if emp.assigned_hostel_id == complaint.hostel_id:
                score += 25.0
                reasons.append(f"Stationed on-site at {complaint.hostel.name} Hostel.")
            elif emp.assigned_hostel_id is None:
                score += 15.0
                reasons.append("Campus-wide roving technician available across all hostels.")
            else:
                score += 5.0
                reasons.append(f"Assigned to {emp.assigned_hostel.name if emp.assigned_hostel else 'another'} hostel, may require inter-hostel dispatch.")
                
            # 3. Work Experience & Qualifications (up to 20 pts)
            exp_pts = min(emp.work_experience_years * 3.0, 15.0)
            score += exp_pts
            if emp.work_experience_years >= 3.0:
                reasons.append(f"Experienced technician with {emp.work_experience_years:.1f} years of service.")
                
            if emp.technical_qualification:
                score += 5.0
                reasons.append(f"Holds certified credential: {emp.technical_qualification}.")
                
            # 4. Workload Penalty & Availability (up to 15 pts)
            if not emp.is_available:
                score -= 20.0
                reasons.append("Currently marked unavailable or off-shift.")
            else:
                score += 10.0
                
            # Deduct 3 pts per active task workload
            workload_penalty = min(emp.current_workload * 4.0, 20.0)
            score -= workload_penalty
            if emp.current_workload == 0:
                score += 5.0
                reasons.append("Zero active assignments (instant availability).")
            else:
                reasons.append(f"Current active workload: {emp.current_workload} task(s).")
                
            final_score = max(min(round(score, 1), 100.0), 0.0)
            
            if final_score >= 75.0:
                match_level = 'Strong Match'
            elif final_score >= 50.0:
                match_level = 'Moderate Match'
            else:
                match_level = 'Low Match'
                
            results.append({
                'employee': emp,
                'score': final_score,
                'match_level': match_level,
                'reasons': reasons,
                'is_assigned_hostel': (emp.assigned_hostel_id == complaint.hostel_id),
                'current_workload': emp.current_workload
            })
            
        # Sort descending by score
        results.sort(key=lambda x: x['score'], reverse=True)
        return results
