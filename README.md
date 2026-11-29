# HOSTELHIVE
### Smart Management. Better Living.
**AI-Powered Centralized Hostel Operations Platform**  
*Computer Science & Engineering Mini-Project & Production Ready SaaS System*

---

## 1. Project Overview

**HostelHive** is a centralized, role-based, production-grade web application designed to digitize and automate residential hostel operations across four key residences: **Krishna**, **Tunga**, **Bhadra**, and **Sharavathi**.

Traditional hostel management suffers from unverified paper registers, untracked maintenance complaints, lack of clear responsibility, slow parent communication, and isolated dining data. HostelHive unifies students, wardens, and maintenance employees into one coherent platform with genuine **Google Gemini AI integrations**, real-time student movement tracking, automated parent SMS dispatches, digital 7-day mess menus, and predictive maintenance analytics.

---

## 2. Technology Stack

- **Frontend:** HTML5, CSS3 (HostelHive Custom Design System), JavaScript ES6+, Bootstrap 5.3, Bootstrap Icons, Chart.js, Google Fonts (Plus Jakarta Sans & Inter).
- **Backend:** Python 3.12, Flask Framework, Flask Blueprints (Modular Architecture), Flask-SQLAlchemy, Flask-Login, Werkzeug Secure Password Hashing.
- **Database:** MySQL 8 Relational Database (with automatic fallback / support for zero-config local SQLite).
- **Artificial Intelligence:** Google Gemini API (Multimodal Vision & NLP) with zero-failure, explainable rule-based triage fallback engines.
- **Communications:** Twilio / MSG91 SMS gateway integration with transparent demonstration mode logging.

---

## 3. The Eight Core AI Capabilities

1. **AI Complaint Prioritization:** Evaluates incident titles, descriptions, and categories to recommend `Highest Priority`, `Medium Priority`, or `Low Priority` with transparent, safety-focused reasoning.
2. **AI Duplicate Complaint Detection:** Detects concurrent reports regarding common incidents (e.g., 10 students reporting a water pump failure in Krishna Hostel) without deleting individual student records.
3. **AI Smart Employee Assignment:** Evaluates technical certifications, trade specializations, on-site hostel allocation, years of experience, and active workloads to recommend the best technician.
4. **AI-Powered Lost & Found Matching:** Uses Gemini Vision to analyze uploaded photographs (extracting brand, color, form factor, and distinguishing markings) to find reciprocal matches.
5. **AI Mess Feedback Batch Analysis:** Aggregates hundreds of student ratings across all four daily meals, identifying taste trends, portion concerns, and hygiene alerts.
6. **HiveMate AI Hostel Companion:** A conversational RAG assistant connected directly to live database records (today's meals, complaint statuses, staff phone numbers, curfew rules).
7. **AI Warden Intelligence Reports:** Generates executive-level operational dossiers in Markdown synthesizing headcounts, SLA compliance, contractor turnaround, and strategic recommendations.
8. **AI Predictive Maintenance:** Analyzes historical failure frequency across equipment (water pumps, corridor panels) to recommend preventive servicing before breakdowns.

---

## 4. Portals & Demo Login Credentials

The application provides four isolated, role-authorized portals. Every login screen features **⚡ 1-Click Demo Fill** buttons so you don't even have to type credentials manually:

| Portal | Route | Demo Credentials (1-Click Fill) | Role Highlights |
| :--- | :--- | :--- | :--- |
| **Student Resident Portal** | `/student/login` | `STU-2026-1001` / `Student@123`<br>*(Alt: `STU-2026-1002` / `Student@123`)* | One-tap In/Out register, real-time complaints, 7-day mess menu, HiveMate AI companion & lost & found |
| **Warden Administration** | `/warden/login` | `warden@hostelhive.edu` / `Warden@123` | Occupancy monitoring, student approvals, employee allocation, AI food reports, predictive maintenance |
| **Employee Staff Portal** | `/employee/login` | `EMP-2026-0101` / `Staff@123`<br>*(Alt: `EMP-2026-0102` / `Staff@123`)* | Assigned work orders, status progression, remarks, task history & photo evidence |
| **Founder Command Center** | `/owner-console/login` | `founder@hostelhive.internal` / `Founder@2026!` | Cluster-wide oversight, system health diagnostics, live AI module control, database audit trail |

*Note: New students can register directly at `/student/register` (Internal Student ID is auto-generated; USN is optional).*

---

## 5. Universal Navigation & Usability Features

1. **Working Home & Back Buttons Everywhere:**
   - Every page header and modal has an explicit `← Back` and `🏠 Home` button.
   - A universal **Floating Quick Navigation Dock** stays accessible at the bottom-left of every page with `Back`, `Home`, `Top`, and `Logout` actions.
   - Keyboard shortcut: <kbd>Alt</kbd> + <kbd>←</kbd> triggers instant smart history navigation.
2. **Smooth Multi-Role Switching (No Trapped Sessions):**
   - Active session banners alert you if you are signed in under another role with direct buttons to `Dashboard` or `Log Out / Switch`.
   - Logging into any portal automatically transitions your session cleanly.
   - Direct 1-click **Log Out** button is present in the landing page navbar, topbar of every portal, sidebar, and floating dock.
3. **1-Click Demo Autofill:**
   - Every login page has interactive quick-fill buttons that immediately populate sample credentials for immediate evaluation.

---

## 6. Complete Setup Guide for VS Code & XAMPP (Windows 10/11)

Follow these step-by-step instructions to set up and run HostelHive on your computer with **XAMPP** and **VS Code**.

### Step 1: Start XAMPP Services
1. Open the **XAMPP Control Panel** from your Windows Start Menu.
2. Click **Start** next to **Apache**.
3. Click **Start** next to **MySQL**. Both should turn green.

### Step 2: Create the MySQL Database (in phpMyAdmin)
1. Open your browser and go to: **`http://localhost/phpmyadmin`**
2. In the left panel, click **New**.
3. In the Database name field, type: **`hostelhive`**
4. Set the collation dropdown to `utf8mb4_unicode_ci` (or default).
5. Click **Create**. That's all you need to do in phpMyAdmin!

*(Note: HostelHive features dual database capability: if MySQL is running, it connects via `mysql+pymysql://root:@localhost:3306/hostelhive`. If MySQL is not running or stopped, HostelHive automatically and safely falls back to a self-contained local SQLite database without crashing).*

### Step 3: Open Project in Visual Studio Code
1. Launch **Visual Studio Code**.
2. Go to **File** $\rightarrow$ **Open Folder...** and select:
   ```
   E:\HOSTELHIVE\MAIN HOSTEL-ANTI
   ```
3. Open an integrated PowerShell terminal in VS Code:
   Press <kbd>Ctrl</kbd> + <kbd>`</kbd> (or go to **Terminal** $\rightarrow$ **New Terminal**).

### Step 4: Configure Virtual Environment & Install Dependencies
Run the following commands in the VS Code terminal:
```powershell
# 1. Create a Python virtual environment (if not already created)
python -m venv venv

# 2. Activate the virtual environment
.\venv\Scripts\Activate.ps1

# (If PowerShell blocks script execution, run: Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass)

# 3. Install all required dependencies
pip install -r requirements.txt
```

### Step 5: Configure Environment Variables
A sample file `.env.example` is included. To create your `.env`:
```powershell
Copy-Item .env.example .env
```
Default `.env` settings work immediately out-of-the-box:
```ini
FLASK_ENV=development
SECRET_KEY=hostelhive-master-secret-key-2026-prod-grade
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=
MYSQL_DB=hostelhive
# Optional: add your Gemini API Key for live AI generation
GEMINI_API_KEY=
```

### Step 6: Initialize & Seed the Database
Populate the residential hostels (Krishna, Tunga, Bhadra, Sharavathi), staff technicians, sample students, 7-day mess menus, and demo complaints:
```powershell
python seed.py
```
You will see output confirming all tables and demonstration accounts are created!

### Step 7: Run the Application!
```powershell
python run.py
```
Open your browser and navigate to:
👉 **`http://127.0.0.1:5000`**

---

## 7. Testing & Demonstration Workflows

1. **Student Registration Workflow (`/student/register`):**
   - Fill in registration details. Notice: USN is optional, parent details are omitted from the initial form. Select one of the 4 hostels (Krishna, Tunga, Bhadra, Sharavathi).
   - Log in as Warden (`warden@hostelhive.edu` / `Warden@123`), navigate to **Registrations**, verify, assign room, and approve account.

2. **One-Tap Outing Register (`/student/dashboard`):**
   - Click **GOING OUT** on the student dashboard, input destination and expected return time.
   - Student status updates to `OUTSIDE`, live hostel occupancy drops on the warden dashboard, and an automated parent SMS is logged.
   - Upon return, click **I'M BACK** to clock back in.

3. **AI Complaint Triage & Smart Employee Assignment (`/complaints/student/submit`):**
   - Submit an urgent issue: *"The electrical switchboard in room A-204 is sparking."*
   - Gemini AI assigns `Highest Priority` with safety reasoning.
   - Log in as Warden, open the ticket, view AI qualification-based technician recommendations, set deadline, and dispatch work order.

4. **Digital Mess Menu & Food Quality AI (`/mess/student` & `/mess/warden`):**
   - Browse the 7-day interactive menu (Mon-Sun, 4 meals/day).
   - Submit meal reviews. In the Warden portal, click **GENERATE AI FOOD REPORT** to analyze batch feedback.

5. **HiveMate AI Companion (`/hivemate/chat`):**
   - Ask HiveMate: *"What is today's dinner?"*, *"What is my complaint status?"*, or *"Who is the Krishna Hostel ward boy?"*.

---

## 7. Project Folder Structure

```
hostelhive/
│
├── app/
│   ├── __init__.py               # Application factory & blueprint registration
│   ├── models.py                 # Normalized SQLAlchemy relational database schema
│   ├── extensions.py             # SQLAlchemy & Flask-Login instances
│   │
│   ├── auth/                     # Authentication & role-based route protection
│   │   ├── routes.py
│   │   └── decorators.py
│   ├── student/                  # Student portal & In/Out movement register
│   ├── warden/                   # Warden executive command & student approvals
│   ├── employee/                 # Maintenance staff work orders queue
│   ├── complaints/               # Complaint management & status lifecycle
│   ├── mess/                     # 7-day digital menu & food reviews
│   ├── lost_found/               # Lost and found catalog & AI matching
│   ├── hive_mate/                # HiveMate AI chat assistant
│   ├── reports/                  # AI Warden Intelligence reports & analytics
│   │
│   ├── services/                 # Service layer (AI, SMS, notifications, audit)
│   │   ├── ai_service.py
│   │   ├── complaint_ai.py
│   │   ├── duplicate_complaint_ai.py
│   │   ├── employee_recommendation_ai.py
│   │   ├── lost_found_ai.py
│   │   ├── mess_feedback_ai.py
│   │   ├── predictive_maintenance_ai.py
│   │   ├── hive_mate_ai.py
│   │   ├── warden_report_ai.py
│   │   ├── sms_service.py
│   │   ├── notification_service.py
│   │   └── audit_service.py
│   │
│   ├── templates/                # Jinja2 templates (Landing, Portals, Dashboards)
│   └── static/                   # Custom design system CSS and JavaScript modules
│
├── config.py                     # Configuration settings & database URI management
├── run.py                        # Entry point server script
├── seed.py                       # Complete demonstration data seeder
├── schema.sql                    # Production MySQL 8 relational schema
├── requirements.txt              # Python library dependencies
├── .env.example                  # Environment configuration template
└── README.md                     # Comprehensive documentation & execution guide
```

---

## 8. License & Academic Attribution
Developed as an advanced Computer Science & Engineering mini-project. Designed as a real-world, production-ready SaaS hostel facility platform.
