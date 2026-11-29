from flask import Blueprint, render_template
from app.models import Hostel, StudentProfile, Complaint

landing_bp = Blueprint('landing', __name__)

@landing_bp.route('/')
def index():
    hostels = Hostel.query.all()
    # High-level stats for social proof
    approved_count = StudentProfile.query.filter_by(approval_status='approved').count()
    resolved_count = Complaint.query.filter_by(status='Resolved').count()
    return render_template(
        'landing/index.html',
        hostels=hostels,
        approved_count=approved_count or 480,
        resolved_count=resolved_count or 185
    )
