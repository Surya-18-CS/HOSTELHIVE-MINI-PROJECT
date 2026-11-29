import json
from datetime import datetime
from app.services.ai_service import BaseAiService
from app.models import MessMenu, MessMenuItem, StaffContact, Announcement, Complaint, StudentMovement, Hostel

HOSTEL_RULES_KNOWLEDGE = """
HOSTELHIVE RESIDENCE RULES & GUIDELINES:
1. Curfew & Gate Timings: Students must return to the hostel by 8:30 PM on weekdays and 9:30 PM on weekends unless special overnight leave is approved by the warden.
2. Hostel In/Out Register: Every resident must tap 'Going Out' before stepping past the security perimeter and tap 'I'm Back' immediately upon re-entering. Outings send an automated SMS alert to the registered parent contact.
3. Mess Timings:
   - Breakfast: 7:30 AM - 9:30 AM
   - Lunch: 12:30 PM - 2:30 PM
   - Evening Snacks: 5:00 PM - 6:30 PM
   - Dinner: 7:30 PM - 9:30 PM
4. Maintenance Complaints: Report electrical, water, Wi-Fi, carpentry, or plumbing issues via the 'Complaints' section. Emergency electrical hazards are automatically scored as Highest Priority by AI triage.
5. Lost & Found: Register lost items or found belongings in the 'Lost & Found' portal. Vision AI searches descriptions and photos for matches.
6. Quiet Hours: 10:30 PM to 6:00 AM are observed as quiet study hours in all 4 hostels (Krishna, Tunga, Bhadra, Sharavathi).
"""

class HiveMateAiService:
    """Conversational AI Assistant powered by Google Gemini with DB grounding and universal knowledge."""

    @classmethod
    def answer_query(cls, user, query_text, history=None):
        """Processes a natural language query from student, warden, or employee.
        Can answer ANY question using Gemini, with real-time grounding for hostel-specific queries.
        """
        query_text = (query_text or '').strip()
        if not query_text:
            return "Please ask a question or share what you'd like help with!", False

        query_lower = query_text.lower()

        # 1. Gather Grounded Database Context for this user
        context_parts = []
        context_parts.append(f"Current Date/Time: {datetime.now().strftime('%A, %d %B %Y, %I:%M %p')}")
        context_parts.append(f"User Role: {user.role.capitalize()}")

        student = user.student_profile if user.role == 'student' else None

        if student:
            context_parts.append(f"Resident Name: {student.full_name}, Student ID: {student.student_id}")
            context_parts.append(f"Hostel: {student.hostel.name} Hostel, Room Number: {student.room_number}")
            context_parts.append(f"Current Gate Status: {student.current_movement_status}")

            # Today's Mess Menu
            today_weekday = datetime.now().strftime('%A')
            today_menu_items = MessMenuItem.query.join(MessMenu).filter(
                MessMenu.is_published == True,
                MessMenuItem.day_of_week == today_weekday
            ).all()

            if today_menu_items:
                menu_lines = [f"- {item.meal_type} ({item.timing_text}): {item.items_text}" for item in today_menu_items]
                context_parts.append(f"Today's Mess Menu ({today_weekday}):\n" + "\n".join(menu_lines))
            else:
                context_parts.append(f"Today's Mess Menu ({today_weekday}): Not published yet.")

            # Student's Recent Complaints
            recent_complaints = Complaint.query.filter_by(student_id=student.id).order_by(Complaint.created_at.desc()).limit(3).all()
            if recent_complaints:
                comp_lines = [f"- Ticket {c.complaint_code}: '{c.title}' (Status: {c.status}, Priority: {c.final_priority or c.ai_priority})" for c in recent_complaints]
                context_parts.append("Student's Recent Complaints:\n" + "\n".join(comp_lines))
            else:
                context_parts.append("Student's Recent Complaints: No complaints currently recorded.")

            # Hostel Staff Contacts
            staff_list = StaffContact.query.filter_by(hostel_id=student.hostel_id, is_active=True).all()
            if staff_list:
                staff_lines = [f"- {s.name} ({s.designation}): Phone {s.phone_number}, Duty: {s.duty_timing}" for s in staff_list]
                context_parts.append(f"Staff Contacts for {student.hostel.name} Hostel:\n" + "\n".join(staff_lines))

            # Active Announcements
            announcements = Announcement.query.filter(
                Announcement.is_active == True,
                (Announcement.hostel_id == None) | (Announcement.hostel_id == student.hostel_id)
            ).order_by(Announcement.created_at.desc()).limit(3).all()
            if announcements:
                ann_lines = [f"- [{a.category}] {a.title}: {a.description}" for a in announcements]
                context_parts.append("Active Campus Announcements:\n" + "\n".join(ann_lines))

        elif user.role == 'warden':
            hostels = Hostel.query.all()
            h_lines = [f"- {h.name} Hostel ({h.code}): Capacity {h.capacity} beds" for h in hostels]
            context_parts.append("Managed Residential Hostels:\n" + "\n".join(h_lines))
            pending_count = Complaint.query.filter(Complaint.status.in_(['Submitted', 'Assigned', 'In Progress'])).count()
            context_parts.append(f"Open Maintenance Complaints Campus-Wide: {pending_count}")

        # 2. Build System Instruction for Gemini
        system_instruction = f"""You are HiveMate AI, the intelligent, friendly, and resourceful AI companion for the HOSTELHIVE campus management platform.
You are powered by Google Gemini to help students, wardens, and staff with all facets of college life.

YOUR DUAL ROLES:
1. HOSTEL & RESIDENCE EXPERT:
   - You have access to real-time verified hostel context below (mess menu, room number, hostel name, active complaints, staff contacts, gate curfew, announcements).
   - When the user asks about hostel operations, dining, complaints, gate timings, or contacts, always cite the verified context accurately.

2. UNIVERSAL GENERAL-PURPOSE CHATBOT:
   - You can answer ANY question the user asks! You are NOT restricted to hostel topics.
   - You can assist with:
     * Academics, computer science & programming (Python, C++, Java, Web, SQL, Algorithms), mathematics, physics, and engineering subjects.
     * Study schedules, exam preparation strategies, and assignment guidance.
     * Drafting formal emails, leave applications to the Warden, excuse letters, or project notes.
     * Health, fitness, daily hostel hacks, and room organization.
     * General knowledge, history, literature, technology updates, and everyday curiosities.
   - Always be supportive, polite, intellectually sharp, and engaging.

FORMATTING RULES:
- Use clean Markdown: bold key ideas, bullet lists for multi-point answers, and formatted code blocks (```python ... ```) for programming snippets.
- Keep responses concise and scannable. Avoid rambling.
- Privacy Guard: Never expose or speculate about other students' personal records.

{HOSTEL_RULES_KNOWLEDGE}
"""

        # 3. Format Multi-Turn Conversation History
        history_text = ""
        if history and isinstance(history, list):
            history_lines = []
            for item in history[-6:]: # Keep last 6 conversational turns
                role = "User" if item.get('role') == 'user' else "HiveMate"
                text = item.get('text', '').strip()
                if text:
                    history_lines.append(f"{role}: {text}")
            if history_lines:
                history_text = "RECENT CONVERSATION HISTORY:\n" + "\n".join(history_lines) + "\n\n"

        prompt = f"""VERIFIED HOSTELHIVE CONTEXT:
{chr(10).join(context_parts)}

{history_text}USER QUESTION:
{query_text}

Provide an articulate, helpful, and beautifully formatted response:"""

        # 4. Generate Content via Gemini
        response_text, is_fallback = BaseAiService.generate_content(
            prompt=prompt,
            system_instruction=system_instruction,
            user_id=user.id,
            service_name="hive_mate"
        )

        if not is_fallback and response_text:
            return response_text, False

        # 5. Rule-Based Fallback Engine (when offline)
        return cls._rule_based_fallback(query_lower, student, query_text), True

    @classmethod
    def _rule_based_fallback(cls, q, student, original_query=""):
        """Intelligent offline FAQ matcher when Gemini cloud API is unavailable."""
        if any(w in q for w in ['breakfast', 'lunch', 'dinner', 'snack', 'mess', 'food', 'menu', 'eat']):
            if student:
                today_weekday = datetime.now().strftime('%A')
                items = MessMenuItem.query.join(MessMenu).filter(
                    MessMenu.is_published == True,
                    MessMenuItem.day_of_week == today_weekday
                ).all()
                if items:
                    resp = f"**Today's Mess Menu ({today_weekday}):**\n\n"
                    for it in items:
                        resp += f"- **{it.meal_type}** ({it.timing_text}): {it.items_text}\n"
                    resp += "\n*You can view the full weekly dining schedule on the **Mess Menu** page.*"
                    return resp
            return "Mess meals are served 4 times daily:\n- **Breakfast**: 7:30 AM – 9:30 AM\n- **Lunch**: 12:30 PM – 2:30 PM\n- **Snacks**: 5:00 PM – 6:30 PM\n- **Dinner**: 7:30 PM – 9:30 PM\n\nVisit the **Mess Menu** tab to see today's dishes!"

        if any(w in q for w in ['complaint', 'issue', 'repair', 'broken', 'electrician', 'plumber', 'water', 'leak', 'wifi', 'status']):
            if student:
                recent = Complaint.query.filter_by(student_id=student.id).order_by(Complaint.created_at.desc()).first()
                if recent:
                    return f"Your latest complaint **{recent.complaint_code}** (*'{recent.title}'*) is currently **{recent.status}** with priority **{recent.final_priority or recent.ai_priority}**.\n\nYou can track resolution progress on the **Complaints** page."
                return "You currently have no open complaints. To submit a maintenance issue, visit the **Complaints** page and tap **Submit Complaint**."
            return "HostelHive maintenance issues are tracked with real-time AI triage and technician assignment under the **Complaints** module."

        if any(w in q for w in ['ward boy', 'room keeper', 'contact', 'phone', 'call', 'number', 'staff']):
            if student:
                staff = StaffContact.query.filter_by(hostel_id=student.hostel_id, is_active=True).first()
                if staff:
                    return f"For **{student.hostel.name} Hostel**, you can reach **{staff.name}** ({staff.designation}) at **{staff.phone_number}** (Duty hours: {staff.duty_timing}). Check the **Hostel Contacts** directory for full details."
            return "You can find room keepers, ward boys, and maintenance staff contacts under the **Hostel Contacts** directory."

        if any(w in q for w in ['outing', 'going out', 'leave', 'exit', 'return', 'curfew', 'gate', 'night']):
            return "### Hostel Gate & Curfew Guidelines\n- **Weekday Curfew**: Return by **8:30 PM**\n- **Weekend Curfew**: Return by **9:30 PM**\n\n**Outing Procedure**: Tap **'Going Out'** on your dashboard before exiting the campus gate. An automated SMS alert is dispatched to your registered parent. Tap **'I'm Back'** immediately upon return."

        if any(w in q for w in ['rule', 'guideline', 'quiet', 'hours']):
            return "### Core Hostel Regulations\n1. **Curfew**: 8:30 PM weekdays, 9:30 PM weekends.\n2. **Quiet Hours**: 10:30 PM to 6:00 AM in all four hostels.\n3. **Gate Register**: All outings must be registered via the 1-tap In/Out register.\n4. **Emergencies**: Electric shocks or water leaks are scored as Highest Priority."

        if any(w in q for w in ['lost', 'found', 'wallet', 'keys', 'id card', 'phone', 'bag']):
            return "Visit the **Lost & Found** section to report missing belongings or register items you discovered. Our AI automatically scans descriptions and uploaded photos for matching pairs!"

        if any(w in q for w in ['hi', 'hello', 'hey', 'greetings', 'who are you', 'help']):
            return "Hello! I am **HiveMate AI**, your intelligent campus and hostel companion. You can ask me **any question** — from today's dining menu, complaint status, and outing rules, to academic questions, coding help, and study advice. How can I help you right now?"

        return f"I received your question: *\"{original_query}\"*.\n\nI am currently operating in **verified offline mode**. While reconnecting to the Gemini Cloud AI engine, I can directly assist you with hostel records:\n- 🍽️ **Mess Menu** dishes for today\n- 🛠️ **Active Complaints** and repair tracking\n- 📞 **Hostel Staff Contacts** (ward boys, electricians)\n- 🕒 **Gate Curfew & Outing Rules**\n- 🔍 **Lost & Found** belongings\n\n*Feel free to ask about any of these topics, or try your question again in a moment!*"
