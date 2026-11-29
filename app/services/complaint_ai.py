import json
import re
from app.services.ai_service import BaseAiService

class ComplaintAiService:
    """AI Prioritization for HostelHive Complaints with explainable reasoning & rule-based fallback."""
    
    HIGH_PRIORITY_KEYWORDS = [
        'spark', 'sparking', 'electric shock', 'short circuit', 'smoke', 'fire', 'burning smell',
        'water overflow', 'flooding', 'no water', 'burst pipe', 'sewage', 'contaminated water',
        'door lock broken', 'theft', 'gas leak', 'broken window glass', 'ceiling leak', 'collapse'
    ]
    
    LOW_PRIORITY_KEYWORDS = [
        'paint peeling', 'cupboard handle', 'curtain rod', 'mirror smudge', 'table scratch',
        'squeaky chair', 'fan slight sound', 'dusty', 'tube light flickering slightly'
    ]
    
    @classmethod
    def prioritize_complaint(cls, title, description, category, user_id=None):
        """Analyzes complaint title, description, and category.
        Returns: (priority, reason, is_fallback)
        Priority is strictly one of: 'Highest Priority', 'Medium Priority', 'Low Priority'
        """
        combined_text = f"{title} {description} {category}".strip()
        
        # 1. Try Gemini AI
        prompt = f"""
You are an expert hostel facility safety and operations triage AI for HOSTELHIVE.
Analyze the following student complaint and assign a priority level:
- "Highest Priority": Immediate hazard to human life, electrical fire hazard, gas leak, total water outage, sewage backup, structural risk, severe security failure.
- "Medium Priority": Significant inconvenience, Wi-Fi down, plumbing malfunction without flooding, non-hazardous electrical repair, essential appliance failure.
- "Low Priority": Minor cosmetic wear, routine furniture repair, small cleanliness requests, squeaky fixtures.

Complaint Title: {title}
Complaint Category: {category}
Complaint Description: {description}

Respond ONLY in valid JSON format with exactly these two keys:
{{
  "priority": "Highest Priority" | "Medium Priority" | "Low Priority",
  "reason": "Brief, objective explanation justifying this triage recommendation."
}}
"""
        response_text, is_fallback = BaseAiService.generate_content(
            prompt=prompt,
            system_instruction="You are a strict hostel safety inspector AI. Respond only in JSON.",
            user_id=user_id,
            service_name="complaint_prioritization"
        )
        
        if not is_fallback and response_text:
            try:
                # Clean markdown json formatting if present
                clean_json = re.sub(r'```(?:json)?|```', '', response_text).strip()
                parsed = json.loads(clean_json)
                priority = parsed.get('priority', 'Medium Priority')
                reason = parsed.get('reason', 'Classified via Gemini AI triage analysis.')
                
                if priority in ['Highest Priority', 'Medium Priority', 'Low Priority']:
                    return priority, reason, False
            except Exception:
                pass
                
        # 2. Rule-Based Fallback Classification
        text_lower = combined_text.lower()
        
        for kw in cls.HIGH_PRIORITY_KEYWORDS:
            if kw in text_lower:
                return (
                    'Highest Priority',
                    f"Rule-based detection identified potential safety risk or critical outage ('{kw}'). Requires immediate human inspection.",
                    True
                )
                
        for kw in cls.LOW_PRIORITY_KEYWORDS:
            if kw in text_lower:
                return (
                    'Low Priority',
                    f"Rule-based triage categorized as non-urgent maintenance ('{kw}'). Can be scheduled during standard operating hours.",
                    True
                )
                
        # Category-based defaults
        if category in ['Electricity', 'Water Supply']:
            return (
                'Highest Priority',
                f"Essential utility category '{category}' flagged for prompt inspection.",
                True
            )
        elif category in ['Wi-Fi / Internet', 'Plumbing']:
            return (
                'Medium Priority',
                f"Facility utility issue in '{category}' requiring timely technical resolution.",
                True
            )
            
        return (
            'Medium Priority',
            'Standard facility maintenance request prioritized for routine operational workflow.',
            True
        )
