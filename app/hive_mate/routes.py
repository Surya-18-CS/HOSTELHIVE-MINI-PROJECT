from datetime import datetime
from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from app.services.hive_mate_ai import HiveMateAiService
from app.services.audit_service import AuditService

hive_mate_bp = Blueprint('hive_mate', __name__)

@hive_mate_bp.route('/chat')
@login_required
def chat():
    return render_template('hive_mate/chat.html')

@hive_mate_bp.route('/ask', methods=['POST'])
@login_required
def ask():
    data = request.get_json() or {}
    query = data.get('query', '').strip()
    history = data.get('history', [])
    
    if not query:
        return jsonify({'error': 'Please enter a question or message.'}), 400
        
    answer, is_fallback = HiveMateAiService.answer_query(current_user, query, history=history)
    
    return jsonify({
        'query': query,
        'answer': answer,
        'is_fallback': is_fallback,
        'timestamp': datetime.now().strftime('%I:%M %p')
    })
