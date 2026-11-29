import json
from datetime import datetime, timedelta
from app.services.ai_service import BaseAiService
from app.models import Complaint, Hostel, MaintenanceInsight
from app.extensions import db

class PredictiveMaintenanceAiService:
    """Identifies recurring equipment and facility failure clusters across hostels
    to recommend proactive maintenance before critical outages occur.
    """
    
    KEY_EQUIPMENT_PATTERNS = {
        'Water Pump': ['water pump', 'motor', 'overhead tank', 'no water supply', 'sump pump'],
        'Corridor Electrical Panel': ['switchboard', 'mcb', 'tripping', 'corridor light', 'phase down', 'spark'],
        'Drainage & Plumbing Line': ['drainage', 'clogged pipe', 'pipeline leak', 'tap broken', 'flush valve', 'sewage'],
        'Wi-Fi Access Points': ['router', 'wi-fi', 'access point', 'no internet', 'network cable'],
        'Water Cooler / RO Filter': ['water cooler', 'ro filter', 'drinking water', 'purifier', 'cold water']
    }
    
    @classmethod
    def analyze_hostel_maintenance_trends(cls):
        """Scans all complaints over the past 60 days to detect high-frequency failure clusters.
        Creates or updates MaintenanceInsight records.
        """
        cutoff_date = datetime.utcnow() - timedelta(days=60)
        complaints = Complaint.query.filter(Complaint.created_at >= cutoff_date).all()
        hostels = Hostel.query.all()
        
        insights_generated = []
        
        for hostel in hostels:
            hostel_complaints = [c for c in complaints if c.hostel_id == hostel.id]
            
            for eq_name, keywords in cls.KEY_EQUIPMENT_PATTERNS.items():
                matching_complaints = []
                for c in hostel_complaints:
                    text = f"{c.title} {c.description} {c.category}".lower()
                    if any(kw in text for kw in keywords):
                        matching_complaints.append(c)
                        
                count = len(matching_complaints)
                
                # If 2 or more related complaints in 60 days, flag as recurring maintenance risk
                if count >= 2:
                    category = matching_complaints[0].category
                    
                    if count >= 4:
                        risk_level = 'High'
                    elif count >= 3:
                        risk_level = 'Moderate'
                    else:
                        risk_level = 'Low'
                        
                    obs = f"{hostel.name} Hostel recorded {count} incidents involving {eq_name} within the last 60 days."
                    rec = f"Schedule a comprehensive preventive inspection and servicing of {eq_name} at {hostel.name} Hostel to prevent recurring outages."
                    
                    # Check if insight already logged recently
                    existing = MaintenanceInsight.query.filter_by(
                        hostel_id=hostel.id,
                        equipment_name=eq_name,
                        is_actioned=False
                    ).first()
                    
                    if not existing:
                        insight = MaintenanceInsight(
                            hostel_id=hostel.id,
                            equipment_name=eq_name,
                            category=category,
                            incident_count=count,
                            risk_level=risk_level,
                            observation_summary=obs,
                            preventive_recommendation=rec
                        )
                        db.session.add(insight)
                        insights_generated.append(insight)
                    else:
                        existing.incident_count = count
                        existing.risk_level = risk_level
                        existing.observation_summary = obs
                        
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            
        return MaintenanceInsight.query.filter_by(is_actioned=False).order_by(MaintenanceInsight.incident_count.desc()).all()
