import re
import json
import logging
from datetime import datetime, timedelta
from app.services.ai_service import BaseAiService
from app.models import Complaint

logger = logging.getLogger(__name__)

class FakeComplaintAiService:
    """AI Authenticity & Fake Complaint Detection for HostelHive.
    Performs independent analysis to identify potentially suspicious, contradictory, or spam complaints.
    Provides decision support signals while adhering strictly to fairness guidelines."""

    CATEGORY_KEYWORDS = {
        'Water Supply': ['water', 'tap', 'cooler', 'geyser', 'hot water', 'cold water', 'tank', 'pressure', 'dry', 'drinking', 'ro', 'filter'],
        'Electricity': ['light', 'tube', 'bulb', 'fan', 'switch', 'socket', 'plug', 'power', 'mcb', 'fuse', 'spark', 'shock', 'short circuit', 'wire', 'wiring', 'meter'],
        'Wi-Fi / Internet': ['wifi', 'wi-fi', 'internet', 'lan', 'ethernet', 'router', 'network', 'signal', 'speed', 'slow', 'disconnect', 'portal', 'login', 'access point'],
        'Plumbing': ['pipe', 'leak', 'flush', 'toilet', 'drain', 'drainage', 'sink', 'basin', 'shower', 'block', 'clog', 'commode', 'valve', 'sewage'],
        'Cleanliness': ['dust', 'trash', 'garbage', 'dirty', 'sweep', 'mop', 'clean', 'corridor', 'bathroom', 'litter', 'smell', 'odor', 'insect', 'pigeon', 'pest'],
        'Room Maintenance': ['door', 'window', 'glass', 'wall', 'paint', 'cracked', 'ceiling', 'seepage', 'tile', 'lock', 'latch', 'hinge', 'curtain', 'dampness'],
        'Furniture': ['bed', 'cot', 'mattress', 'chair', 'table', 'desk', 'cupboard', 'almirah', 'wardrobe', 'drawer', 'shelf', 'broken leg', 'cushion'],
        'Other': []
    }

    GIBBERISH_PATTERNS = [
        r'^[a-zA-Z]{1,3}$', # 1-3 letters only
        r'(.)\1{4,}',       # 5 or more repeating characters e.g. "aaaaa", "zzzzz"
        r'^[0-9]+$',        # only numbers
        r'^[^a-zA-Z0-9]+$', # only punctuation or special symbols
        r'(asdf|qwer|zxcv|jkl;)', # keyboard mash sequences
    ]

    @classmethod
    def analyze_authenticity(cls, title, description, category, student=None, user_id=None):
        """Analyzes complaint authenticity and potential spam/fraud signals.
        Returns: (authenticity_label, reasoning, is_fallback)
        authenticity_label is strictly one of:
          - 'Likely Genuine'
          - 'Needs Verification'
          - 'Potentially Suspicious'
        """
        combined_text = f"{title} {description}".strip()

        # 1. First run Gemini AI Analysis if available
        prompt = f"""
You are an objective, fair-minded AI quality & authenticity auditor for HOSTELHIVE campus residence management.
Evaluate the following student complaint for potential authenticity issues.

Guidelines & Fairness Rules:
- DO NOT flag complaints as suspicious merely because they are brief, contain minor typos, or use colloquial English.
- DO NOT consider student identity, branch, or room number.
- Flag as "Potentially Suspicious" ONLY for:
  a) Explicit keyboard gibberish, nonsense words, or random keystrokes (e.g., 'asdasdasd', 'test12345').
  b) Total irrelevance/contradiction between selected category and problem description (e.g., category 'Wi-Fi' with description 'Order a pizza for dinner').
  c) Clearly abusive spam, hoax claims, or nonsensical complaints.
- Flag as "Needs Verification" if details are ambiguous, highly contradictory, or describe an unusually bizarre scenario requiring warden physical verification.
- Otherwise, classify as "Likely Genuine".

Complaint Details:
- Category: {category}
- Title: {title}
- Description: {description}

Respond ONLY in valid JSON format:
{{
  "authenticity": "Likely Genuine" | "Needs Verification" | "Potentially Suspicious",
  "reason": "Clear, objective, constructive explanation for hostel warden review."
}}
"""
        response_text, is_fallback = BaseAiService.generate_content(
            prompt=prompt,
            system_instruction="You are an expert complaint authenticity assessor. Respond only with JSON.",
            user_id=user_id,
            service_name="fake_complaint_detection"
        )

        if not is_fallback and response_text:
            try:
                clean_json = re.sub(r'```(?:json)?|```', '', response_text).strip()
                parsed = json.loads(clean_json)
                auth_label = parsed.get('authenticity', 'Likely Genuine')
                reason = parsed.get('reason', 'Classified via Gemini AI complaint authenticity analysis.')
                if auth_label in ['Likely Genuine', 'Needs Verification', 'Potentially Suspicious']:
                    return auth_label, reason, False
            except Exception as e:
                logger.warning(f"Failed parsing Gemini authenticity JSON: {e}")

        # 2. Rule-Based Fallback Authenticity Analysis
        return cls._rule_based_authenticity_check(title, description, category, student)

    @classmethod
    def _rule_based_authenticity_check(cls, title, description, category, student=None):
        text = f"{title} {description}".strip()
        text_lower = text.lower()

        # Check A: Gibberish & Keyboard Mash
        for pat in cls.GIBBERISH_PATTERNS:
            if re.search(pat, text_lower):
                return (
                    'Potentially Suspicious',
                    "Content contains repetitive character sequences, minimal length, or keyboard mash patterns. Routed to warden review queue.",
                    True
                )

        # Check B: Spam keywords or dummy test phrases
        dummy_phrases = ['test complaint', 'ignore this', 'just testing', 'asdfghjkl', 'qwertyuiop', 'foo bar baz']
        for dp in dummy_phrases:
            if dp in text_lower:
                return (
                    'Potentially Suspicious',
                    f"Submission matches automated test or dummy phrase pattern ('{dp}'). Requires warden verification.",
                    True
                )

        # Check C: Category Mismatch (Category Relevance Check)
        expected_keywords = cls.CATEGORY_KEYWORDS.get(category, [])
        if expected_keywords:
            # Check if any expected keyword exists in complaint text
            matches = [kw for kw in expected_keywords if kw in text_lower]
            if not matches and len(text.split()) >= 6:
                # If student typed at least 6 words but none relate to category
                # Cross-check other categories to see if they picked the wrong category
                other_categories_matched = []
                for other_cat, kws in cls.CATEGORY_KEYWORDS.items():
                    if other_cat != category and other_cat != 'Other':
                        for kw in kws:
                            if kw in text_lower:
                                other_categories_matched.append(other_cat)
                                break
                if other_categories_matched:
                    return (
                        'Needs Verification',
                        f"Complaint text mentions terms related to '{other_categories_matched[0]}' rather than selected category '{category}'. Warden review recommended.",
                        True
                    )

        # Check D: Rapid duplicate complaint spam by same student within last 2 hours
        if student:
            try:
                two_hours_ago = datetime.utcnow() - timedelta(hours=2)
                recent_similar = Complaint.query.filter(
                    Complaint.student_id == student.id,
                    Complaint.title == title,
                    Complaint.created_at >= two_hours_ago
                ).count()
                if recent_similar >= 3:
                    return (
                        'Needs Verification',
                        f"Repeated identical complaints ({recent_similar + 1}) submitted in rapid succession. Flagged for verification.",
                        True
                    )
            except Exception:
                pass

        # Default Genuine
        return (
            'Likely Genuine',
            "Complaint matches standard campus maintenance formatting and utility context. No warning anomalies detected.",
            True
        )
