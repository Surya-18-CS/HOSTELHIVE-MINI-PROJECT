import json
import re
from datetime import datetime, timedelta
from app.services.ai_service import BaseAiService
from app.models import MessFeedback, MessFeedbackAiReport
from app.extensions import db

class MessFeedbackAiService:
    """Batch-aggregating AI intelligence for student mess ratings and food quality feedback."""
    
    @classmethod
    def generate_feedback_report(cls, start_date, end_date, period_type='weekly', warden_user_id=None):
        """Analyzes all student food feedback records between start_date and end_date.
        Generates structured observations, meal performance breakdown, hygiene alerts,
        and advisory recommendations.
        """
        feedbacks = MessFeedback.query.filter(
            MessFeedback.meal_date >= start_date,
            MessFeedback.meal_date <= end_date
        ).all()
        
        total_count = len(feedbacks)
        if total_count == 0:
            return None, "No student food feedback records submitted during this time window."
            
        # Statistical Aggregations
        total_rating_sum = sum(f.rating for f in feedbacks)
        avg_rating = round(total_rating_sum / total_count, 2)
        
        # Meal-wise breakdown
        meal_stats = {}
        category_counts = {}
        comments_list = []
        hygiene_flags = []
        
        for f in feedbacks:
            # Meal stats
            if f.meal_type not in meal_stats:
                meal_stats[f.meal_type] = {'count': 0, 'rating_sum': 0, 'comments': []}
            meal_stats[f.meal_type]['count'] += 1
            meal_stats[f.meal_type]['rating_sum'] += f.rating
            if f.comments:
                meal_stats[f.meal_type]['comments'].append(f.comments)
                comments_list.append(f"[{f.meal_type} - {f.category} - {f.rating}★]: {f.comments}")
                
            # Category counts
            category_counts[f.category] = category_counts.get(f.category, 0) + 1
            
            # Hygiene flags
            if f.category == 'hygiene' or (f.comments and any(h in f.comments.lower() for h in ['hair', 'stone', 'insect', 'dirty', 'stale', 'smell'])):
                hygiene_flags.append({
                    'date': f.meal_date.strftime('%Y-%m-%d'),
                    'meal': f.meal_type,
                    'rating': f.rating,
                    'comment': f.comments or 'Flagged for hygiene inspection'
                })
                
        meal_performance = {}
        for meal, data in meal_stats.items():
            meal_performance[meal] = {
                'total_reviews': data['count'],
                'average_rating': round(data['rating_sum'] / data['count'], 2)
            }
            
        # Construct summary prompt for Gemini AI
        prompt = f"""
You are the Chief Nutrition & Mess Quality Auditor AI for HOSTELHIVE.
Analyze the following aggregated student mess feedback dataset for the period {start_date} to {end_date}:

STATISTICS:
- Total Student Reviews: {total_count}
- Overall Average Rating: {avg_rating} / 5.0
- Meal Breakdown: {json.dumps(meal_performance)}
- Feedback Categories: {json.dumps(category_counts)}
- Specific Hygiene / Quality Flags ({len(hygiene_flags)} incidents): {json.dumps(hygiene_flags[:10])}
- Representative Student Comments (Sample):
{chr(10).join(comments_list[:15])}

Provide a structured, professional, transparent quality assessment in valid JSON format with these exact keys:
{{
  "key_observations": [
    "Observation 1 regarding food quality, student sentiment, or specific meal strengths",
    "Observation 2 regarding specific pain points (e.g. quantity, undercooked items, or delays)"
  ],
  "hygiene_alerts": [
    "Alert 1 regarding hygiene reports or clean bill if zero critical flags"
  ],
  "ai_recommendations": "Concise, actionable guidance for the hostel warden and mess committee to improve dining standards."
}}
"""
        response_text, is_fallback = BaseAiService.generate_content(
            prompt=prompt,
            system_instruction="You are a university food auditor AI. Provide objective, evidence-based analysis in JSON only.",
            user_id=warden_user_id,
            service_name="mess_feedback_analysis"
        )
        
        report_data = {
            'key_observations': [],
            'hygiene_alerts': [],
            'ai_recommendations': ''
        }
        
        if not is_fallback and response_text:
            try:
                clean_json = re.sub(r'```(?:json)?|```', '', response_text).strip()
                parsed = json.loads(clean_json)
                report_data.update(parsed)
            except Exception:
                is_fallback = True
                
        if is_fallback or not report_data['key_observations']:
            # Fallback Rule-Based Synthesis
            obs = [
                f"Analyzed {total_count} student ratings across 4 daily meals with an overall satisfaction index of {avg_rating} / 5.0.",
            ]
            # Identify highest and lowest rated meals
            sorted_meals = sorted(meal_performance.items(), key=lambda x: x[1]['average_rating'])
            if sorted_meals:
                lowest = sorted_meals[0]
                highest = sorted_meals[-1]
                obs.append(f"Highest rated meal: {highest[0]} ({highest[1]['average_rating']}★). Lowest rated meal: {lowest[0]} ({lowest[1]['average_rating']}★).")
                
            top_category = sorted(category_counts.items(), key=lambda x: x[1], reverse=True)
            if top_category:
                obs.append(f"Primary student feedback category: '{top_category[0][0]}' with {top_category[0][1]} mentions.")
                
            hygiene_recs = []
            if hygiene_flags:
                hygiene_recs.append(f"Recorded {len(hygiene_flags)} hygiene concern(s) requiring kitchen supervisor spot-checks.")
            else:
                hygiene_recs.append("Zero critical hygiene violations reported during this inspection period.")
                
            report_data['key_observations'] = obs
            report_data['hygiene_alerts'] = hygiene_recs
            report_data['ai_recommendations'] = f"Focus mess staff on improving {sorted_meals[0][0] if sorted_meals else 'dinner'} quality and consistency. Address reported '{top_category[0][0] if top_category else 'taste'}' concerns with catering vendors."
            
        # Save Report in Database
        report = MessFeedbackAiReport(
            period_type=period_type,
            start_date=start_date,
            end_date=end_date,
            total_feedbacks_analyzed=total_count,
            average_rating=avg_rating,
            meal_wise_performance_json=json.dumps(meal_performance),
            key_observations_json=json.dumps(report_data['key_observations']),
            hygiene_alerts_json=json.dumps(report_data['hygiene_alerts']),
            ai_recommendations=report_data['ai_recommendations'],
            raw_ai_report=response_text if not is_fallback else "Generated via HostelHive statistical analysis engine.",
            generated_by_warden_id=warden_user_id
        )
        
        db.session.add(report)
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            
        return report, None
