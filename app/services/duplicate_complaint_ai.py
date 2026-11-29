import json
import re
from datetime import datetime, timedelta
from app.services.ai_service import BaseAiService
from app.models import Complaint, ComplaintDuplicateSuggestion
from app.extensions import db

class DuplicateComplaintAiService:
    """Intelligent duplicate detection across complaints within the same hostel and time window."""
    
    @classmethod
    def check_for_duplicates(cls, new_complaint, user_id=None):
        """Compares a new complaint against recent active complaints in the same hostel.
        Generates ComplaintDuplicateSuggestion records if potential duplicates are found.
        Returns list of suggestions created.
        """
        # Search window: within last 7 days in the same hostel
        time_cutoff = datetime.utcnow() - timedelta(days=7)
        candidates = Complaint.query.filter(
            Complaint.id != new_complaint.id,
            Complaint.hostel_id == new_complaint.hostel_id,
            Complaint.status.in_(['Submitted', 'Pending', 'Assigned', 'In Progress']),
            Complaint.created_at >= time_cutoff
        ).all()
        
        if not candidates:
            return []
            
        new_text = f"{new_complaint.title} {new_complaint.description}".lower()
        new_words = set(re.findall(r'\b[a-z]{3,}\b', new_text))
        
        created_suggestions = []
        
        for candidate in candidates:
            # Check category match or common keyword overlap
            same_category = (candidate.category == new_complaint.category)
            cand_text = f"{candidate.title} {candidate.description}".lower()
            cand_words = set(re.findall(r'\b[a-z]{3,}\b', cand_text))
            
            common_words = new_words.intersection(cand_words)
            overlap_ratio = len(common_words) / max(len(new_words.union(cand_words)), 1)
            
            # If high keyword overlap or same category + same block/floor keywords
            is_potential = False
            reasons = []
            score = 0.0
            
            if same_category:
                score += 0.4
                reasons.append(f"Matching category '{candidate.category}' in {new_complaint.hostel.name} Hostel.")
                
            if overlap_ratio >= 0.25:
                score += min(overlap_ratio * 0.6, 0.5)
                reasons.append(f"Significant keyword overlap ({len(common_words)} shared terms: {', '.join(list(common_words)[:4])}).")
                
            # If room or floor matches
            if candidate.room_number and new_complaint.room_number:
                if candidate.room_number == new_complaint.room_number:
                    score += 0.2
                    reasons.append(f"Identical room reported: {new_complaint.room_number}.")
                elif candidate.room_number[0] == new_complaint.room_number[0]: # Same floor
                    score += 0.1
                    reasons.append(f"Same floor location indicated (Rooms {candidate.room_number} & {new_complaint.room_number}).")
                    
            if score >= 0.45:
                is_potential = True
                
            if is_potential:
                # Check if suggestion already exists
                existing = ComplaintDuplicateSuggestion.query.filter(
                    ((ComplaintDuplicateSuggestion.primary_complaint_id == candidate.id) & 
                     (ComplaintDuplicateSuggestion.duplicate_complaint_id == new_complaint.id)) |
                    ((ComplaintDuplicateSuggestion.primary_complaint_id == new_complaint.id) & 
                     (ComplaintDuplicateSuggestion.duplicate_complaint_id == candidate.id))
                ).first()
                
                if not existing:
                    suggestion = ComplaintDuplicateSuggestion(
                        primary_complaint_id=candidate.id,
                        duplicate_complaint_id=new_complaint.id,
                        similarity_score=round(min(score, 0.98), 2),
                        matching_reasons="; ".join(reasons),
                        status='suggested'
                    )
                    db.session.add(suggestion)
                    created_suggestions.append(suggestion)
                    
        if created_suggestions:
            try:
                db.session.commit()
            except Exception:
                db.session.rollback()
                
        return created_suggestions
