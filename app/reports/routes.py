import io
import csv
import json
from datetime import datetime, timedelta
from flask import Blueprint, render_template, redirect, url_for, flash, request, Response, jsonify
from flask_login import login_required, current_user
from app.auth.decorators import role_required
from app.models import (
    AiWardenReport, MaintenanceInsight, Complaint, StudentMovement, 
    StudentProfile, MessFeedback, Task, Hostel, EmployeeProfile
)
from app.extensions import db
from app.services.warden_report_ai import WardenReportAiService
from app.services.predictive_maintenance_ai import PredictiveMaintenanceAiService
from app.services.audit_service import AuditService
from app.services.security_service import sanitize_csv_cell

reports_bp = Blueprint('reports', __name__)

@reports_bp.route('/warden/intelligence')
@login_required
@role_required('warden')
def intelligence_reports():
    reports_list = AiWardenReport.query.order_by(AiWardenReport.created_at.desc()).all()
    latest_report = reports_list[0] if reports_list else None
    return render_template(
        'warden/intelligence_reports.html',
        reports=reports_list,
        latest_report=latest_report
    )

@reports_bp.route('/warden/intelligence/generate', methods=['POST'])
@login_required
@role_required('warden')
def generate_report():
    period_type = request.form.get('period_type', 'Weekly')
    days = 1 if period_type == 'Daily' else (7 if period_type == 'Weekly' else 30)
    
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    
    report = WardenReportAiService.generate_intelligence_report(
        start_date=start_date,
        end_date=end_date,
        period_type=period_type,
        warden_user_id=current_user.id
    )
    
    AuditService.log_action(current_user.id, f"Generated {period_type} AI Intelligence Report", 'Analytics', record_id=str(report.id))
    flash(f"AI Intelligence Report for the {period_type.lower()} cycle generated successfully!", 'success')
    return redirect(url_for('reports.intelligence_reports'))

@reports_bp.route('/warden/predictive-maintenance')
@login_required
@role_required('warden')
def predictive_maintenance():
    # Scan and update predictive maintenance insights
    insights = PredictiveMaintenanceAiService.analyze_hostel_maintenance_trends()
    hostels = Hostel.query.all()
    return render_template('warden/predictive_maintenance.html', insights=insights, hostels=hostels)

@reports_bp.route('/warden/predictive-maintenance/<int:insight_id>/action', methods=['POST'])
@login_required
@role_required('warden')
def action_maintenance_insight(insight_id):
    insight = MaintenanceInsight.query.get_or_404(insight_id)
    employee_id = request.form.get('employee_id')
    
    # Mark as actioned
    insight.is_actioned = True
    
    # Create Task
    task_code = f"PRV-2026-{1001 + Task.query.count()}"
    employee = EmployeeProfile.query.get(int(employee_id)) if employee_id else EmployeeProfile.query.first()
    
    if employee:
        task = Task(
            task_code=task_code,
            title=f"Preventive Inspection: {insight.equipment_name}",
            description=f"{insight.preventive_recommendation}\n\nEvidence: {insight.observation_summary}",
            employee_id=employee.id,
            hostel_id=insight.hostel_id,
            priority='Highest Priority' if insight.risk_level in ['High', 'Critical'] else 'Medium Priority',
            status='Assigned',
            deadline_at=datetime.utcnow() + timedelta(hours=48),
            created_by_warden_id=current_user.id
        )
        db.session.add(task)
        employee.current_workload += 1
        
    db.session.commit()
    AuditService.log_action(current_user.id, 'Actioned Predictive Maintenance Insight', 'Predictive Maintenance', record_id=str(insight.id))
    flash(f"Preventive maintenance work order {task_code} dispatched to {employee.full_name if employee else 'staff'}.", 'success')
    return redirect(url_for('reports.predictive_maintenance'))

@reports_bp.route('/warden/analytics')
@login_required
@role_required('warden')
def analytics():
    # Aggregated charts data
    return render_template('warden/analytics.html')

@reports_bp.route('/api/metrics')
@login_required
@role_required('warden', 'founder', 'superadmin')
def api_metrics():
    """Live JSON endpoint for Chart.js dashboard charts."""
    # 1. Complaints by Category
    categories = ['Water Supply', 'Electricity', 'Wi-Fi / Internet', 'Plumbing', 'Cleanliness', 'Room Maintenance', 'Furniture', 'Other']
    cat_counts = [Complaint.query.filter_by(category=c).count() for c in categories]
    
    # 2. Complaints by Priority
    priorities = ['Highest Priority', 'Medium Priority', 'Low Priority']
    pri_counts = [Complaint.query.filter_by(final_priority=p).count() for p in priorities]
    
    # 3. Occupancy by Hostel
    hostels = Hostel.query.all()
    hostel_names = [h.name for h in hostels]
    inside_counts = [StudentProfile.query.filter_by(hostel_id=h.id, approval_status='approved', current_movement_status='INSIDE').count() for h in hostels]
    outside_counts = [StudentProfile.query.filter_by(hostel_id=h.id, approval_status='approved', current_movement_status='OUTSIDE').count() for h in hostels]
    
    # 4. Mess Ratings Distribution
    ratings = [1, 2, 3, 4, 5]
    rating_counts = [MessFeedback.query.filter_by(rating=r).count() for r in ratings]
    
    return jsonify({
        'categories': {'labels': categories, 'data': cat_counts},
        'priorities': {'labels': priorities, 'data': pri_counts},
        'occupancy': {'labels': hostel_names, 'inside': inside_counts, 'outside': outside_counts},
        'ratings': {'labels': ['1 Star', '2 Stars', '3 Stars', '4 Stars', '5 Stars'], 'data': rating_counts}
    })

@reports_bp.route('/export/csv/<string:report_type>')
@login_required
@role_required('warden')
def export_csv(report_type):
    output = io.StringIO()
    writer = csv.writer(output)
    
    if report_type == 'complaints':
        writer.writerow(['Complaint Code', 'Student ID', 'Student Name', 'Hostel', 'Room', 'Category', 'Title', 'Priority', 'Status', 'Logged At'])
        complaints = Complaint.query.order_by(Complaint.created_at.desc()).all()
        for c in complaints:
            writer.writerow([
                sanitize_csv_cell(c.complaint_code),
                sanitize_csv_cell(c.student.student_id),
                sanitize_csv_cell(c.student.full_name),
                sanitize_csv_cell(c.hostel.name),
                sanitize_csv_cell(c.room_number),
                sanitize_csv_cell(c.category),
                sanitize_csv_cell(c.title),
                sanitize_csv_cell(c.final_priority),
                sanitize_csv_cell(c.status),
                c.created_at.strftime('%Y-%m-%d %H:%M')
            ])
        filename = f"hostelhive_complaints_{datetime.now().strftime('%Y%m%d')}.csv"
        
    elif report_type == 'movements':
        writer.writerow(['Student ID', 'Student Name', 'Hostel', 'Room', 'Destination', 'Reason', 'Exit Time', 'Expected Return', 'Actual Return', 'Status'])
        movements = StudentMovement.query.order_by(StudentMovement.actual_exit_at.desc()).all()
        for m in movements:
            writer.writerow([
                sanitize_csv_cell(m.student.student_id),
                sanitize_csv_cell(m.student.full_name),
                sanitize_csv_cell(m.student.hostel.name),
                sanitize_csv_cell(m.student.room_number),
                sanitize_csv_cell(m.destination),
                sanitize_csv_cell(m.reason),
                m.actual_exit_at.strftime('%Y-%m-%d %H:%M'),
                m.expected_return_at.strftime('%Y-%m-%d %H:%M'),
                m.actual_return_at.strftime('%Y-%m-%d %H:%M') if m.actual_return_at else 'Still Outside',
                'OUTSIDE' if m.is_active else 'RETURNED'
            ])
        filename = f"hostelhive_movements_{datetime.now().strftime('%Y%m%d')}.csv"
        
    elif report_type == 'students':
        writer.writerow(['Student ID', 'USN', 'Full Name', 'Phone', 'Email', 'Hostel', 'Room', 'Branch', 'Year', 'Status', 'Movement'])
        students = StudentProfile.query.all()
        for s in students:
            writer.writerow([
                sanitize_csv_cell(s.student_id),
                sanitize_csv_cell(s.usn or 'N/A'),
                sanitize_csv_cell(s.full_name),
                sanitize_csv_cell(s.phone_number),
                sanitize_csv_cell(s.user.email),
                sanitize_csv_cell(s.hostel.name),
                sanitize_csv_cell(s.room_number),
                sanitize_csv_cell(s.branch.name),
                s.year_of_study,
                sanitize_csv_cell(s.approval_status),
                sanitize_csv_cell(s.current_movement_status)
            ])
        filename = f"hostelhive_residents_{datetime.now().strftime('%Y%m%d')}.csv"
        
    else:
        flash('Invalid report type.', 'danger')
        return redirect(url_for('warden.dashboard'))
        
    output.seek(0)
    return Response(
        output,
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment;filename={filename}"}
    )
