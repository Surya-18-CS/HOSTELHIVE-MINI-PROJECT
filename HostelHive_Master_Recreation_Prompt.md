# HostelHive — Complete Master Recreation Prompt

> **How to Use This Document:** Copy everything inside the **MASTER PROMPT** section below (from `# MASTER PROMPT: REBUILD HOSTELHIVE` through the end of Section 16) and paste it directly into a senior AI coding agent to recreate the existing **HostelHive** application accurately, preserving its architecture, visual design, 3D WebGL stage, translucent obsidian-glass UI, role-based workflows, AI engines, security layer, and mobile-first experience while also addressing documented gaps if desired.

---

# MASTER PROMPT: REBUILD HOSTELHIVE — AI-POWERED SMART HOSTEL MANAGEMENT SYSTEM

## 1. Project Overview & Objectives

You are tasked with building **HostelHive — Intelligent Campus Living**, a complete, production-ready, AI-assisted residential hostel operations web platform.

### Core Mission
Digitize and unify everyday hostel administration across **four All-Boys residential halls** under one chief institutional oversight:
1. **Krishna** (`KRI`) — Senior Boys Hostel & Blocks A–C (Default seeded capacity: `250`, Chief Warden: `Dr. Ramesh Rao`)
2. **Tunga** (`TUN`) — Junior Boys Hostel & Blocks D–F (Default seeded capacity: `200`)
3. **Bhadra** (`BHA`) — Engineering Boys Hostel & Blocks G–H (Default seeded capacity: `220`)
4. **Sharavathi** (`SHA`) — Technology Boys Hostel & Blocks A–E (Default seeded capacity: `300`)

Academic departments (`Branch`) seeded across students: `CSE`, `ISE`, `ECE`, `EEE`, `ME`, `CV`, `AIML`, `AI&DS`, `Other`.

### Supported User Roles (5 Distinct Portals)
1. **Student Resident (`student`)** — Self-registers (pending Warden approval), manages gate In/Out movements, submits & tracks maintenance complaints, checks 7-day mess menus & rates meals, files Lost & Found reports, browses hostel staff contacts & notices, and chats with HiveMate AI.
2. **Parent / Guardian (`parent`)** — Accesses a strictly ward-isolated portal displaying only their own ward's gate movement logs, alert dispatch stream, daily mess menu, ward's maintenance complaints, and official circulars, with 1-tap Telegram bot alert linking.
3. **Hostel Warden (`warden`)** — Executive operations desk overseeing all 4 hostels: registration approvals & room assignments, live movement/curfew monitoring, fake-complaint verification queue, AI-ranked technician task dispatch, Work Done verification & resolution queue, 7-day mess menu & AI food quality report generation, Lost & Found match verification, predictive maintenance triage, executive intelligence dossiers, CSV exports, and editable staff contact directory.
4. **Maintenance Employee / Technician (`employee`)** — Views trade-matched assigned work orders, logs task acceptance, progress updates, remarks, and completion photo proof, and inspects task timelines.
5. **Founder / Superadmin (`founder` / `superadmin`)** — Command Center console (`/owner-console`) for global cluster metrics, provisioning Warden/Employee accounts, activating/deactivating users, resetting passwords, tuning hostel capacities, toggling and inspecting all 9 AI modules & telemetry logs, retrying notification logs, auditing database health & uploads, browsing immutable audit logs, and editing global system settings.

---

## 2. Exact Technology Stack

Replicate this exact verified stack:

- **Language & Runtime:** Python `3.10+` (`3.12` target)
- **Web Framework & Server-Side Rendering:** Flask `3.1.3`, Jinja2 templates, Werkzeug `3.1.9`
- **ORM & Persistence:** Flask-SQLAlchemy `3.1.1`, SQLAlchemy `2.x`, PyMySQL `1.2.4` (MySQL 8 primary schema + automatic local SQLite fallback `hostelhive.db` with WAL concurrency PRAGMAs)
- **Auth & Security:** Flask-Login `0.6.3`, Flask-WTF `1.3.0` (global `CSRFProtect`), `itsdangerous` (`URLSafeTimedSerializer`), `cryptography` `51.0.1`
- **AI & Vision:** `google-generativeai` `0.7.2` (Google Gemini Flash models with automatic offline rule-based fallback engines), `Pillow` `13.0.0` (uploaded image verification & vision payload loading)
- **HTTP, Alerts & Env:** `requests` `2.34.2` (Telegram Bot API REST client + background poller; optional Twilio/Fast2SMS/MSG91 CLI utility), `python-dotenv` `1.2.4`
- **Frontend UI Libraries (CDN):**
  - Bootstrap `5.3.3` CSS + JS Bundle (`cdn.jsdelivr.net`)
  - Bootstrap Icons `1.11.3` (`cdn.jsdelivr.net`) — **all UI icons use Bootstrap Icons (`<i class="bi bi-...">`); zero inline `<svg>` illustrations**
  - Google Fonts: `Plus Jakarta Sans` (weights `300, 400, 500, 600, 700, 800`), `Inter` (`400, 500, 600, 700`), `JetBrains Mono` (`400, 500`)
  - Chart.js `4.4.2` UMD (`cdn.jsdelivr.net`) for Warden analytics charts
  - Three.js `0.160.0` (`cdn.jsdelivr.net`) for interactive 3D Campus Twin & 3D HiveMate robot mascot on landing page
  - QR Code rendering: `https://api.qrserver.com/v1/create-qr-code/` for 1-tap Parent Telegram link QR modals
- **PWA Support:** Web App Manifest (`/manifest.webmanifest`) + root-scoped cache-first Service Worker (`/sw.js` caching `/static/` assets only)

---

## 3. Exact UI/UX Design Specifications (Preserve Original Visual Identity)

Do **not** invent a generic Bootstrap theme. Recreate HostelHive's **Translucent Obsidian-Glass + Acid-Lime Dark Theme** (default `data-bs-theme="dark"` with full `data-bs-theme="light"` toggle support stored in `localStorage['hh-theme']`).

### 3.1 Typography & Hierarchy
- **Display & UI Font (`--hh-font-sans`):** `'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif`
- **Body Font (`--hh-font-body`):** `'Inter', sans-serif`, `line-height: 1.55`
- **Monospace (`--hh-font-mono`):** `'JetBrains Mono', monospace` — use for IDs (`STU-2026-1001`, `EMP-2026-0101`, `CMP-2026-1001`, `TSK-2026-1001`), live clocks, tabular numbers (`font-variant-numeric: tabular-nums`), URL bars, and timestamps.
- **Typographic Restraint:** Headings use `font-weight: 600` (avoid heavy `800` weights and gradient-clipped text); section labels and table headers use clean sentence case rather than heavy all-caps wide tracking.

### 3.2 Exact Color Tokens
#### Dark Theme (Default, `[data-bs-theme="dark"]`)
- **Canvas Background (`--hh-surface-bg` / `--hh-midnight-black`):** `#050606` with subtle `40px × 40px` (`44px × 44px` on auth grid) architectural hairline grid (`rgba(245, 243, 239, 0.02–0.03)`).
- **Card Fallback / Matte Base (`--hh-surface-card`):** `#0c0e0e`, subtle surface `#141716`
- **Primary Signature Accent (`--hh-neon-lime`):** `#C8FF00` (hover `#D4FF33` / `#D7FF47`), paired with `#050606` dark ink on `.btn-hh-primary` and `.btn-liquid-primary` (flat, zero neon bloom).
- **Text Ink Hierarchy:**
  - `--hh-text-main` / `--hh-frost-white`: `#F5F3EF` (headings `--hh-navy-950: #FFFFFF`, `--hh-navy-900: #F5F3EF`)
  - `--hh-text-muted`: `#D8D6D0`
  - `--hh-text-light`: `#9E9C96`
- **Semantic Accents:** Success/Inside `#10B981` (`#A3E635` text utility), Going Out / Amber `#D97706` / `#F59E0B`, Highest Priority / Urgent `#EF4444` (`#F87171`), Warden Indigo `#4F46E5` / `#818CF8`, Founder Cyan `#0284C7` / `#38BDF8`.

#### Light Theme (`:root` Default Tokens when `data-bs-theme="light"`)
- **Canvas (`--hh-surface-bg`):** `#F1F5F9` with fixed soft radial gradients (blue `rgba(37,99,235,0.04)`, amber `0.035`, violet `0.03`).
- **Cards (`--hh-surface-card`):** `#FFFFFF`, border `--hh-border: #E2E8F0`.
- **Primary Navy & Blue:** `--hh-navy-900: #0B132B`, `--hh-navy-950: #060B18`, `--hh-blue-600: #1D4ED8`, `--hh-blue-500: #2563EB`.
- **Text:** `--hh-text-main: #0F172A`, `--hh-text-muted: #475569`, `--hh-text-light: #64748B`.

#### Founder Console Palette (`founder/base_founder.html`)
- Flat opaque dark-navy command aesthetic: `--fc-bg: #020617`, `--fc-surface: #0b1120`, `--fc-card: #0f172a`, `--fc-border: #1e293b`, `--fc-accent: #38bdf8`, `--fc-emerald: #10b981`, `--fc-amber: #f59e0b`, `--fc-rose: #f43f5e`, `--fc-text: #f8fafc`, `--fc-muted: #94a3b8`.

### 3.3 Glassmorphism Surface Recipe (Important Implementation Distinction)
HostelHive's UI uses **pure CSS `backdrop-filter` translucent obsidian glass** with specular top rims and readability text shadows—it does **not** use SVG `feDisplacementMap` refraction or WebGL shader overlays:

| Component | Dark Mode Surface | `backdrop-filter` | Borders & Top Rim Highlight | Radius & Shadow |
|---|---|---|---|---|
| **Landing Hero Panels** (`.hh-hero-copy-surface`, `.hh-hero-preview-frame`) | `rgba(9, 12, 18, 0.28)`–`0.30` (hover `0.36`) | `blur(8px) saturate(140%)` | `1px solid rgba(245,243,239,0.20–0.22)`; top `1px solid rgba(255,255,255,0.34–0.36)` | `16px`; `0 16px–18px 40px–44px rgba(0,0,0,0.34–0.35), inset 0 1px 0 rgba(255,255,255,0.18–0.22)` |
| **Landing Portal, Hostel & AI Cards** | `rgba(9, 12, 18, 0.32)` (hover `0.44`) | `blur(8px) saturate(140%)` | `1px solid rgba(245,243,239,0.20)`; top `1px solid rgba(255,255,255,0.34)`; hover `rgba(200,255,0,0.48)` | `16px`–`18px`; `text-shadow: 0 1px 4px rgba(0,0,0,0.88)` |
| **Dashboard Cards & KPI Tiles** (`.hh-card`, `.hh-stat-card`, `.hh-movement-banner`) | `rgba(15, 18, 24, 0.34)`–`0.36` | `blur(10px) saturate(140%)` | `1px solid rgba(245,243,239,0.18)`; top `1px solid rgba(255,255,255,0.30–0.32)` | `14px`–`16px`; `0 10px 28px rgba(0,0,0,0.30), inset 0 1px 0 rgba(255,255,255,0.15)` |
| **Card List Rows** (`.list-group-item`) | `rgba(12, 15, 20, 0.28)` | — | `rgba(245,243,239,0.10)` | — |
| **Sidebar & Topbar** (`.hh-sidebar` 260px, `.hh-topbar` 64px) | `rgba(10, 12, 16, 0.46)` / `0.42` | `blur(12px) saturate(140%)` | `rgba(245,243,239,0.16)` | Active nav: `rgba(245,243,239,0.08)` + `border-left: 2px solid #C8FF00` |
| **Login Glass Card** (`.hh-liquid-card`) | `rgba(13, 16, 22, 0.38)` | `blur(12px) saturate(140%)` | `1px solid rgba(245,243,239,0.18)`; top `rgba(255,255,255,0.30)` | `16px`; `0 18px 44px rgba(0,0,0,0.42), inset 0 1px 0 rgba(255,255,255,0.18)` |
| **Floating Dock & HiveMate FAB** (`.hh-floating-nav`, `.hh-hivemate-fab`) | `rgba(11, 14, 20, 0.40)`–`0.42` (or `rgba(5,6,6,0.16)` subtle dock variant) | `blur(12px–14px) saturate(140–150%)` | `1px solid rgba(245,243,239,0.18)`; FAB `1px solid rgba(200,255,0,0.35)` | Dock `12px`, FAB `14px` (`48×48px`) |
| **Modals** (`.modal-content`) | Strictly opaque `#FFFFFF` (light) / `#0d1012` (dark), `backdrop-filter: none !important` | None | `1px solid rgba(245,243,239,0.24)` | `0 24px 64px rgba(0,0,0,0.9)`; `z-index: 1080` above backdrop `1075` |

### 3.4 Shared Chrome & Navigation
- **Universal Floating Quick Dock (`#hhFloatingNav`):** Bottom-left fixed dock containing a drag grip (`hhMakeDraggable`, persists to `localStorage['hh-pos-nav']`), `Back` (`hhGoBack()` / `Alt + ArrowLeft`), role-aware `Home`, `Top`, Dark/Light `Theme` toggle (`hhToggleTheme()`), `Logout` (when authenticated), and drag/click resize handle (`0.70–1.35` scale, presets `0.80 / 1.00 / 1.25`, `#hhDockSizePill` HUD). Automatically hides when `< 992px` if mobile bottom nav is rendered (`body:has(.hh-mobile-bottom-nav) .hh-floating-nav`).
- **Floating HiveMate AI Button (`#hhHivemateFab`):** Bottom-right (`48×48px`), draggable (`hh-pos-hivemate`), shown on all authenticated routes except `/hivemate/chat`.
- **Desktop Flash Container (`.hh-flash-container`):** Fixed at `bottom: 20px; right: 80px; z-index: 1085` (avoiding overlap with header action buttons), auto-dismisses `.alert-dismissible` after `6s`. On mobile (`<= 767.98px`), positioned above the bottom nav.

---

## 4. Complete Page-by-Page Structure

1. **Public Landing (`/` — `landing/index.html`):**
   - Fixed background `<canvas id="hostel3dCanvas">` behind scroll sections, hidden `#hh3DInteractBar` when orbit mode is active.
   - Top sticky navbar: brand hexagon icon + `HOSTELHIVE` (`Intelligent Campus Living`), section links (`#portals`, `#hostels`, `#features`), `Register` + `Portal Login` dropdown (Student, Parent, Warden, Employee, Founder, Register) or active session badge + `Switch` dropdown; mobile pill strip `.hh-landing-mobile-strip` (`< md`).
   - **Hero:** Left glass panel with eyebrow badge, `One Hostel. One Platform. Smarter Living.`, description, primary CTA `Enter Student Portal` + secondary `Inspect 3D Campus`, inline links `Portals: Parent access · Warden command · Staff portal · Register`, 4 metric tiles (`4` Campus hostels, `1-Tap` Outing register, `9` Smart engines, `100%` Safety alerts); Right simulated browser mockup displaying Rahul Sharma Inside status, triage badge, dinner menu, and HiveMate tip; Bottom-right `.hh-3d-bg-dock` quick 3D controls.
   - **Four Independent Portals (`#portals`):** Equal-height cards for Student Portal, Parent Portal, Warden Admin, Employee Portal.
   - **The Four Hostel Houses (`#hostels`):** Live `Hostel` loop displaying code badge, active status, description, occupancy progress bar, capacity, and chief warden. *(Fix during rebuild: compute occupancy from live approved student counts instead of static percentages.)*
   - **Nine AI Capabilities (`#features`):** 3×3 Bento Grid; Card 7 (`HiveMate AI companion`) embeds interactive `<canvas id="hivemate3dCanvas">` 3D mascot.
   - **Footer:** Tech stack badges & college project copyright.

2. **Authentication & Onboarding Pages (`auth/*` + `founder/login`):**
   - `/student/login`, `/parent/login`, `/warden/login`, `/employee/login` (split-screen `.hh-liquid-split-layout`: Left portal showcase + feature tags + hostel/privacy summary; Right `.hh-liquid-card` with Back/Home pills, active-session switcher banner, dev-only 1-click Demo Autofill box when `SHOW_DEMO_CREDENTIALS=True`, login form, `_login_portal_switcher.html`).
   - `/owner-console/login` (plus `/founder` alias): centered dark command login card with dev 1-click autofill and portal switcher.
   - `/student/register`: Full registration form (`full_name`, `phone_number`, `email`, optional `usn`, `hostel_id`, `room_number`, `branch_id`, `year_of_study`, `parent_name`, `parent_phone`, `password`, `confirm_password`), plus dev demo applicant autofill.
   - `/registration-status`: Displays `pending`, `rejected` (with `rejection_reason`), or `approved` status and details.
   - `/forgot-password`: Identifier lookup -> sends single-use 1-hour reset URL via Telegram Bot.
   - `/reset-password/<token>`: New password + confirm inputs with eye visibility toggles.

3. **Student Portal (`student/*` — 9 templates):**
   - `/student/dashboard`: Topbar (hamburger, Back, Home, Hostel/Room chip, `#liveClock`, Bell badge, Student ID link, Logout), Resident Overview header + CTAs (`Submit complaint`, `Report lost item`), `.hh-movement-banner` (`INSIDE HOSTEL` with last return + Parent Telegram QR/WhatsApp connect strip, or `CURRENTLY OUTSIDE` 4-cell grid + `GOING OUT`/`I'M BACK` modal triggers), 4 KPI cards (`Total complaints`, `Pending / in progress`, `Resolved issues`, `Telegram alerts`), Today's mess menu, Hostel notices, HiveMate promo card, Recent complaints, `#telegramConnectModal` (`api.qrserver.com`), `#liveSmsToast` when `session['recent_sms_id']` is set, and shared `_movement_modals.html`.
   - `/complaints/student` & `/complaints/student/submit`: Track table with per-row 5-step Uber-style tracker modal (`Logged -> AI Triage -> Technician -> Repair Done -> Warden Done`) & resolution star-rating modal; submission form with `title`, `category`, `room_number`, `description` (with Web Speech API dictation mic), optional `photo` upload + live image preview.
   - `/mess/student`: 7-day tabs, 4 meal cards per day, `#feedbackModal` (`meal_date`, `meal_type`, `rating` 1–5, `category`, `comments`), student's review history table. *(Fix during rebuild: wire JS so each meal card's `data-meal` button pre-selects `#meal_type` in `#feedbackModal`.)*
   - `/student/movements`: Gate log history table + `#studentSmsModal` inspection modal + In/Out modals.
   - `/student/profile`: Academic & editable phone/USN form, password change trigger, Parent contact + `telegram_chat_id` form, `#profileQrModal`.
   - `/student/contacts`, `/student/announcements`, `/student/notifications` (auto marks unread notifications as read on GET).

4. **Parent Portal (`parent/*` — `base_parent.html` + 6 views):**
   - Emerald-accented custom sidebar with Ward Summary Card (`full_name`, `student_id`, hostel, room), 5 nav links, 1-Tap Telegram button.
   - `/parent/dashboard`, `/parent/movements` (+ `#updateTelegramModal` to set/update `telegram_chat_id`), `/parent/mess` (7-day tabs + FSSAI notice), `/parent/complaints`, `/parent/complaints/<id>`, `/parent/announcements`. *(Note: Render stored `/uploads/...` URLs directly cleanly instead of a broken `uploaded_file` endpoint name.)*

5. **Warden Operations Portal (`warden/*` — 16 views):**
   - `/warden/dashboard`: 4 KPI cards (Approved Residents, Inside, Outside, Overdue), multi-hostel occupancy & curfew audit table, Work Completed quick-resolve queue, Urgent Safety Incidents with AI-assisted Quick Assign modal, AI Duplicate Incident Clusters list, Chart.js Complaint Status & Priority charts.
   - `/warden/approvals`: Pending registration queue with Approve (`room_number`, optional `usn`) and Reject (`rejection_reason`) modals + approved/rejected logs.
   - `/warden/students`: Filterable resident directory (`hostel`, `branch`, `q`) with 1-click Parent Contact verification.
   - `/warden/movements`: Inside/Outside/Overdue stats, multi-filter movement table, Parent SMS/Telegram Audit Stream modal.
   - `/complaints/warden`, `/complaints/warden/verification-queue`, `/complaints/warden/work-done-queue`, `/complaints/warden/<id>`: Filterable complaint desk, Suspicious/Fake verification queue (`Approve`, `Decline`, `Request Info`, `Physical Inspection`), Uber tracker detail page, collapsible priority override, AI Smart Employee Recommendation ranked list + Assign Task modal (`deadline_hours`, `instructions`), Approve Resolution / Reopen modal, Status History Audit Trail.
   - `/mess/warden`: Generate AI Food Report (`daily`/`weekly`/`monthly`), formatted AI report summary banner, 7-day menu editor (`#editMealModal`), recent feedback stream.
   - `/warden/employees` & `/warden/employees/create`: Technician roster with skills/certifications/workload + creation form with trade, hostel, experience, qualifications, optional login toggle. *(Add `/warden/employees/<id>/edit` & status toggle to close the missing link in `_sidebar_warden.html`.)*
   - `/warden/contacts`: Hostel-wise staff contact directory with inline phone edit modal syncing `StaffContact` and `EmployeeProfile`.
   - `/warden/announcements`: Publish campus-wide or hostel-specific notice (broadcasts `Notification` to all matching approved students).
   - `/reports/warden/intelligence`, `/reports/warden/predictive-maintenance`, `/reports/warden/analytics`: Markdown dossier generator (with JS Markdown parser + print view), 60-day equipment failure insights with 1-click Preventive Task dispatch (`PRV-2026-...`), and 4 Chart.js visualizations (`/reports/api/metrics`) + CSV exports (`complaints`, `movements`, `students`).

6. **Employee Portal (`employee/dashboard.html`):**
   - Technician profile & notices strip, 4 KPI cards (Total Assigned, Pending/In Progress, Completed Repairs, Urgent Safety Tasks), Work Orders table, View Details modal (resident photo, completion photo, update history), Update Task Status modal (`Accepted`, `In Progress`, `Completed`, `remarks`, `completion_photo` upload syncing linked `Complaint` to `Work Completed` and notifying Wardens).

7. **Lost & Found (`lost_found/index.html`, `lost_found/report.html`) & HiveMate AI Chat (`hive_mate/chat.html`):**
   - Tabbed Lost vs Found galleries, AI Reciprocal Match cards with Warden `Verify` / `Reject` / `Handed Over (Mark Returned)` workflow, item report form (`report_type`, `item_name`, `category`, `location`, `event_date`, `color`, `brand`, `distinguishing_marks`, `description`, `photo`).
   - Full-viewport HiveMate AI chat (`POST /hivemate/ask`), markdown renderer with code-copy buttons, 6 quick prompt chips, Web Speech dictation mic, and `speechSynthesis` Read Aloud buttons.

8. **Founder Command Center (`founder/*` — 12 pages):**
   - `/owner-console/login`, `/dashboard`, `/users` (create warden/employee, toggle active, reset password), `/hostels` (edit capacity/warden/contact/description), `/complaints` (override priority/status/assign), `/ai-control` (toggle modules, view telemetry & masked API key), `/movements` (live logs + retry SMS status), `/mess`, `/lost-found`, `/system-health` (row counts across 13 tables & upload storage volumetrics), `/audit-logs`, `/settings` (`SystemSetting` key-value form).

---

## 5. Role-Based Authentication & Authorization

- `@login_required` + `@role_required(*allowed_roles)`:
  - Redirects unauthenticated users cleanly to role-appropriate login pages (`/owner-console/login`, `/parent/login`, or `/student/login`).
  - Role mismatch flashes warning and redirects to user's own dashboard.
  - `student` access requires `student_profile.approval_status == 'approved'` (pending students redirect to `/registration-status`; rejected students see `rejection_reason` at login).
- **Clean Multi-Role Switching:** Login GET routes accept `?switch=1` or `?logout=1`; login POST routes automatically `logout_user()` + `session.clear()` before signing in the new account, and show an Active Session Banner (`Currently logged in as ...`) on login pages so evaluators never get session-trapped.
- **Registration (`/student/register`):** Auto-generates unique `STU-2026-<1001+>` ID; USN is optional and stored uppercase when supplied; case-insensitive duplicate email/USN checks; lazily provisions linked `ParentContact` + `User(role='parent')`; sets initial `approval_status='pending'` and notifies all active Wardens.
- **Password Reset (`/forgot-password`, `/change-password`, `/reset-password/<token>`):** Single-use 1-hour `URLSafeTimedSerializer` token containing `email` + 16-char SHA-256 prefix of `user.password_hash` (`_password_sig`), automatically invalidating the link immediately after password change.

---

## 6. Database Architecture (31 Relational Models + Dual Engine Parity)

Configure `config.py` so `get_database_uri()` checks `USE_SQLITE` first, then probes MySQL port `3306` on `127.0.0.1` (`0.8s` timeout) when `DATABASE_URL` uses `mysql`, falling back safely to `sqlite:///hostelhive.db` if MySQL is offline. Register SQLite `WAL` PRAGMAs (`journal_mode=WAL`, `busy_timeout=10000`, `synchronous=NORMAL`, `cache_size=-64000`).

Include all **31 models** (`schema.sql` & `app/models.py` kept in 100% parity):
1. `users`: `id`, `email` (unique, indexed), `password_hash`, `role`, `is_active_account`, `created_at`, `updated_at`
2. `hostels`: `id`, `name` (unique), `code` (unique), `description`, `capacity`, `warden_name`, `contact_number`, `created_at`
3. `branches`: `id`, `code` (unique), `name`
4. `student_profiles`: `id`, `user_id` (FK unique), `student_id` (unique indexed), `usn` (unique nullable indexed), `full_name`, `phone_number`, `room_number`, `branch_id` (FK), `hostel_id` (FK), `year_of_study`, `approval_status` (`pending`/`approved`/`rejected`), `rejection_reason`, `current_movement_status` (`INSIDE`/`OUTSIDE`), `profile_photo`, `created_at`, `updated_at`
5. `parent_contacts`: `id`, `user_id` (FK unique nullable), `student_id` (FK), `parent_name`, `parent_phone`, `telegram_chat_id`, `relationship`, `emergency_contact`, `is_verified`, `verified_by_warden_id` (FK), `verified_at`, `created_at`
6. `employee_profiles`: `id`, `user_id` (FK unique nullable), `employee_id` (unique indexed), `full_name`, `phone_number`, `email`, `designation`, `educational_qualification`, `technical_qualification`, `skills`, `certifications`, `work_experience_years` (`Float`), `specialization`, `assigned_hostel_id` (FK nullable), `responsibilities`, `current_workload` (`Integer`), `is_available`, `is_login_enabled`, `is_contact_only`, `status`, `created_at`
7. `staff_contacts`: `id`, `employee_profile_id` (FK nullable), `name`, `designation`, `phone_number`, `hostel_id` (FK), `duty_timing`, `assigned_block`, `is_emergency`, `is_active`, `created_at`, `updated_at`
8. `complaint_incident_groups`: `id`, `incident_title`, `hostel_id` (FK), `category`, `description`, `is_active`, `created_by_warden_id` (FK), `created_at`
9. `complaints`: `id`, `complaint_code` (unique indexed), `student_id` (FK), `hostel_id` (FK), `room_number`, `category`, `title`, `description`, `image_url`, `ai_priority`, `ai_priority_reason`, `final_priority`, `priority_overridden_by_warden`, `ai_authenticity`, `ai_authenticity_reason`, `verification_status`, `warden_decision`, `warden_decision_remarks`, `verified_by_warden_id` (FK), `verification_timestamp`, `status`, `assigned_employee_id` (FK), `deadline_hours`, `deadline_at`, `is_overdue`, `resolution_remarks`, `resolution_image_url`, `student_rating`, `student_feedback`, `incident_group_id` (FK), `created_at`, `updated_at`, `resolved_at` + helpers `check_overdue()` and `get_ai_recommended_employee()`
10. `complaint_status_history`: `id`, `complaint_id` (FK), `old_status`, `new_status`, `updated_by_user_id` (FK), `remarks`, `created_at`
11. `complaint_duplicate_suggestions`: `id`, `primary_complaint_id` (FK), `duplicate_complaint_id` (FK), `similarity_score`, `matching_reasons`, `status`, `reviewed_by_warden_id` (FK), `created_at`
12. `student_movements`: `id`, `student_id` (FK), `hostel_id` (FK), `destination`, `reason`, `expected_return_at`, `actual_exit_at`, `actual_return_at`, `movement_type`, `approval_status`, `is_active`, `is_overdue`, `created_at`
13. `movement_notification_logs`: `id`, `movement_id` (FK), `recipient_phone`, `message_type` (`exit_sms`/`return_sms`), `message_body`, `gateway_provider`, `gateway_message_id`, `delivery_status`, `error_message`, `sent_at`
14. `lost_found_items`: `id`, `report_type` (`lost`/`found`), `student_id` (FK), `item_name`, `category`, `description`, `image_url`, `location`, `event_date`, `color`, `brand`, `distinguishing_marks`, `status` (`open`/`returned`), `created_at`
15. `lost_found_ai_analysis`: `id`, `item_id` (FK unique), `detected_object_type`, `detected_category`, `detected_color`, `detected_brand`, `detected_shape`, `detected_text`, `features_summary`, `raw_ai_json`, `created_at`
16. `lost_found_matches`: `id`, `lost_item_id` (FK), `found_item_id` (FK), `match_confidence`, `match_score`, `matching_reasons`, `status` (`suggested`/`verified`/`rejected`/`handed_over`), `verified_by_warden_id` (FK), `created_at`
17. `mess_menus`: `id`, `week_start_date`, `week_end_date`, `is_published`, `published_by_warden_id` (FK), `created_at`, `updated_at`
18. `mess_menu_items`: `id`, `menu_id` (FK), `day_of_week`, `meal_type`, `items_text`, `timing_text`, `is_special`, `notes`, `updated_at`
19. `mess_menu_history`: `id`, `menu_id` (FK), `changed_by_warden_id` (FK), `change_description`, `previous_data_json`, `created_at`
20. `mess_feedback`: `id`, `student_id` (FK), `hostel_id` (FK), `meal_date`, `meal_type`, `rating`, `category`, `comments`, `is_addressed`, `warden_response`, `created_at`
21. `mess_feedback_ai_reports`: `id`, `period_type`, `start_date`, `end_date`, `total_feedbacks_analyzed`, `average_rating`, `meal_wise_performance_json`, `key_observations_json`, `hygiene_alerts_json`, `ai_recommendations`, `raw_ai_report`, `generated_by_warden_id` (FK), `created_at`
22. `tasks`: `id`, `task_code` (unique indexed), `title`, `description`, `complaint_id` (FK), `employee_id` (FK), `hostel_id` (FK), `priority`, `status` (`Assigned`/`Accepted`/`In Progress`/`Completed`/`Verified`), `deadline_at`, `completion_image_url`, `completion_remarks`, `created_by_warden_id` (FK), `created_at`, `completed_at`, `verified_at`
23. `task_updates`: `id`, `task_id` (FK), `updated_by_user_id` (FK), `status`, `remarks`, `image_url`, `created_at`
24. `announcements`: `id`, `title`, `description`, `category`, `hostel_id` (FK nullable), `publication_date`, `expiry_date`, `attachment_url`, `is_active`, `created_by_warden_id` (FK), `created_at`
25. `notifications`: `id`, `user_id` (FK), `title`, `message`, `notification_type`, `link_url`, `is_read`, `created_at`
26. `ai_warden_reports`: `id`, `report_title`, `period_type`, `start_date`, `end_date`, `metrics_summary_json`, `ai_report_markdown`, `recommendations_json`, `created_by_warden_id` (FK), `created_at`
27. `maintenance_insights`: `id`, `hostel_id` (FK), `equipment_name`, `category`, `incident_count`, `risk_level`, `observation_summary`, `preventive_recommendation`, `is_actioned`, `created_at`
28. `audit_logs`: `id`, `user_id` (FK nullable), `action`, `module`, `record_id`, `previous_value`, `new_value`, `ip_address`, `created_at`
29. `ai_interaction_logs`: `id`, `user_id`, `service_name`, `prompt_preview`, `model_used`, `is_fallback`, `response_preview`, `latency_ms`, `created_at`
30. `system_settings`: `id`, `setting_key` (unique indexed), `setting_value`, `category`, `description`, `updated_by_user_id` (FK), `updated_at`
31. `ai_module_settings`: `id`, `module_code` (unique indexed), `display_name`, `description`, `is_enabled`, `model_override`, `total_invocations`, `total_fallbacks`, `last_invoked_at`, `updated_at`

---

## 7. Complete Business Logic & AI Implementation Specifications

Every AI service must never crash the user request when `GEMINI_API_KEY` is missing, rate-limited, or offline; always provide explainable fallback output and telemetry logging via `BaseAiService` (`ai_service.py`: 0.6s socket check cached 60s, 6s request timeout, 120s per-model cooldown across configured model + fallback models, updating `AiInteractionLog` & `AiModuleSetting`).

### AI Module 1: Complaint Priority Detection (`ComplaintAiService.prioritize_complaint`)
- **Gemini JSON mode (`complaint_prioritization`):** Classifies `title + description + category` strictly into `'Highest Priority'`, `'Medium Priority'`, or `'Low Priority'` with safety reason.
- **Deterministic Fallback:** Scans lowercase text against 19 high-risk keywords (`spark`, `sparking`, `electric shock`, `short circuit`, `smoke`, `fire`, `burning smell`, `water overflow`, `flooding`, `no water`, `burst pipe`, `sewage`, `contaminated water`, `door lock broken`, `theft`, `gas leak`, `broken window glass`, `ceiling leak`, `collapse`) -> `Highest Priority`; 9 cosmetic keywords (`paint peeling`, `cupboard handle`, `curtain rod`, `mirror smudge`, `table scratch`, `squeaky chair`, `fan slight sound`, `dusty`, `tube light flickering slightly`) -> `Low Priority`; defaults `Electricity`/`Water Supply` -> `Highest Priority`, other categories -> `Medium Priority`.
- **SLA Deadlines on Submit (`app/complaints/routes.py`):** `24h` for `Water Supply`, `Electricity`, `Plumbing`, `Cleanliness`; `48h` for `Wi-Fi / Internet`, `Other`; `72h` for `Room Maintenance`, `Furniture`.

### AI Module 2: Fake & Authenticity Detection (`FakeComplaintAiService.analyze_authenticity`)
- **Gemini JSON mode (`fake_complaint_detection`):** Labels `'Likely Genuine'`, `'Needs Verification'`, or `'Potentially Suspicious'` with fairness instructions (do not penalize typos, brevity, or resident identity).
- **Fallback Rules:** Regex gibberish check (`1–3` letters, `5+` repeated characters, digits-only, symbols-only, keyboard mashes `asdf/qwer/zxcv/jkl;`), dummy test phrases (`test complaint`, `ignore this`, etc.) -> `Potentially Suspicious`; category-keyword mismatch on `>= 6` word descriptions or `>= 3` identical-title submissions within 2 hours -> `Needs Verification`.
- Flagged complaints enter `status='Pending Warden Verification'` & `verification_status='Pending Verification'` in the Warden Verification Queue instead of blocking submission.

### AI Module 3: Duplicate Complaint Detection (`DuplicateComplaintAiService.check_for_duplicates`)
- Compares each new complaint against active tickets (`Submitted/Pending/Assigned/In Progress`) in the **same hostel** from the past **7 days**.
- **Scoring (`>= 0.45` creates `ComplaintDuplicateSuggestion`, capped `0.98`):**
  - Same `category`: `+0.40`
  - Word overlap Jaccard ratio (`\b[a-z]{3,}\b`) if `>= 0.25`: `+min(ratio * 0.6, 0.5)`
  - Room proximity: exact `room_number` match `+0.20`, or same floor prefix (`room[0] == cand_room[0]`) `+0.10`.
- Also optionally enrich with Gemini clustering in `ComplaintIncidentGroup` for Warden merge actions.

### AI Module 4: Smart Employee Assignment (`EmployeeRecommendationAiService`)
Must evaluate active `EmployeeProfile` attributes (`specialization`, `assigned_hostel_id`, `work_experience_years`, `educational_qualification`, `technical_qualification`, `skills`, `certifications`, `is_available`, `current_workload`) against complaint `category` using `SPECIALIZATION_MAPPING` and compute a transparent **0.0–100.0 Match Score** with itemized human-readable reasons:
1. **Specialization Match (max `+40.0`):** Primary trade match `+40.0`; secondary mapped trade `+25.0`; fallback `+10.0`.
2. **Hostel Allocation Match (max `+25.0`):** Assigned to complaint's hostel `+25.0`; campus-wide/roving (`assigned_hostel_id is None`) `+15.0`; different hostel `+5.0`.
3. **Experience & Qualifications (max `+20.0`):** `min(work_experience_years * 3.0, 15.0)` + Technical qualification present `+5.0`.
4. **Availability & Workload (`-40.0` to `+15.0`):** `is_available=True` (`+10.0`) vs `False` (`-20.0`); workload penalty `-min(current_workload * 4.0, 20.0)`; zero-workload bonus `+5.0`.
- **Match Labels:** `Strong Match` (`>= 75.0`), `Moderate Match` (`>= 50.0`), `Low Match` (`< 50.0`). Returns sorted list descending by score; Warden chooses technician + SLA deadline + instructions to generate `Task` (`TSK-2026-...`) & increment workload.

### AI Module 5: HiveMate AI Assistant (`HiveMateAiService.answer_query`)
- Grounded RAG prompt injecting current timestamp, caller role, hostel rules knowledge (curfew 8:30/9:30 PM, quiet hours 10:30 PM–6:00 AM, 4 meals/day, 4 hostels), and live DB context:
  - For Students: profile, today's published `MessMenuItem`s, latest 3 `Complaint`s, hostel `StaffContact`s, latest 3 `Announcement`s.
  - For Wardens: hostel summary & campus open complaint count.
- Retains up to 6 conversation turns, renders rich Markdown + code copy buttons on `/hivemate/chat`, includes offline keyword fallback for mess, complaints, staff contacts, outings, rules, and lost & found.

### AI Module 6: Mess Feedback Analysis (`MessFeedbackAiService`)
- Aggregates `MessFeedback` across date window (`daily`/`weekly`/`monthly`): total count, overall mean rating, per-meal averages (`Breakfast`, `Lunch`, `Evening Snacks`, `Dinner`), complaint category counts (`taste`, `quantity`, `hygiene`, `timing`, `temperature`), and flags hygiene keywords (`hair`, `stone`, `insect`, `dirty`, `stale`, `smell`).
- Outputs structured JSON observations, hygiene alerts, and vendor recommendations saved in `MessFeedbackAiReport` (displaying parsed lists in UI, never raw JSON strings).

### AI Module 7: Lost & Found Vision & Matching (`LostFoundAiService`)
- Analyzes uploaded photo via Gemini Vision + `PIL.Image` (fallback to submitted text attributes), populating `LostFoundAiAnalysis`.
- Cross-matches opposite `report_type` (`lost` vs `found`) items (`status='open'`), generating `LostFoundMatch` (`>= 40.0` threshold, capped `100.0`):
  - Exact `category` (`+35.0`), `brand` (`+20.0`), `color` substring (`+15.0`), description keyword overlap (`+min(len(common) * 4.0, 20.0)`), event date proximity (`<=3d`: `+10.0`, `<=7d`: `+5.0`), AI-detected color match (`+5.0`).
  - Confidence tiers: `Strong Match` (`>= 75`), `Possible Match` (`>= 55`), `Low Confidence` (`>= 40`).

### AI Module 8: Warden Intelligence Reports (`WardenReportAiService`)
- Compiles resident occupancy, gate movements, overdue counts, complaint totals/resolutions/priorities/per-hostel distribution, mess feedback averages, and staff task completion into a 6-section executive Markdown report + numbered recommendations list persisted in `AiWardenReport` with printable dossier UI.

### AI Module 9: Predictive Maintenance (`PredictiveMaintenanceAiService`)
- Scans trailing **60 days** of complaints per hostel across 5 equipment clusters (`Water Pump`, `Corridor Electrical Panel`, `Drainage & Plumbing Line`, `Wi-Fi Access Points`, `Water Cooler / RO Filter`). Clusters with `>= 2` matches generate/update `MaintenanceInsight` (`count >= 4`: `High`, `== 3`: `Moderate`, `== 2`: `Low`) allowing 1-click preventive `Task` dispatch (`PRV-2026-...`).

---

## 8. Telegram & Parent Notification Workflows

- `SmsService` / `TelegramService` dispatches HTML-formatted gate exit & return alerts via Telegram Bot API (`sendMessage`) asynchronously in daemon threads during runtime (synchronous in `TESTING`), logging every attempt to `MovementNotificationLog`.
- Provides 1-Tap Deep Link (`https://t.me/<bot>?start=link_<student.id>`), QR image (`api.qrserver.com`), WhatsApp share link (`wa.me`), and background `getUpdates` poller linking `ParentContact.telegram_chat_id` automatically on `/start link_<id>` and replying to `/status` queries.
- Includes interactive `#liveSmsToast` banner on Student Dashboard upon gate exit/return.

---

## 9. Animations, Login Curtain & 3D WebGL Engine

### 9.1 Login Curtain Transitions (`login-curtain.js` + `liquid-glass.css`)
- Smooth full-screen translucent curtain overlay (`0.65s` ease `cubic-bezier(0.65, 0, 0.35, 1)`) when navigating between auth portals (`/student/login`, `/parent/login`, `/warden/login`, `/employee/login`, `/owner-console/login`, `/student/register`, `/forgot-password`, `/reset-password`). Direction computed by route index (`next` vs `prev`), tinted per target portal role, paired with preload `sessionStorage` handoff (`hh_curtain_transition`, `<4000ms` TTL) and demo-autofill `.hh-card-curtain-bar` sheen sweep. Respects `prefers-reduced-motion: reduce`.

### 9.2 Three.js 3D Campus Twin & HiveMate Mascot (`js/hostel-3d.js`)
- **Landing Campus (`#hostel3dCanvas`):** Responsive isometric camera (`PerspectiveCamera`, `PCFSoftShadowMap`, `ACESFilmicToneMapping`), central mansion block with 4 columns, pediment clock, college crest medallion, rooftop `HOSTELHIVE` marquee & summit flag, East/West lateral hostel wings with lit/dark 6-pane windows and balconies, 4 balcony student figures, procedural `1024×768` graffiti wall murals, courtyard parking bays with Chrome-Red motorcycle (`2-WHL`) and White sedan (`CAR`), animated waving Indian & Karnataka flags, Chhatrapati Shivaji Maharaj bronze equestrian statue, 4-stage scroll camera choreography, and interactive Orbit/Zoom/Preset/Reset inspection bar.
- **HiveMate Robot Mascot (`#hivemate3dCanvas`):** Floating glossy white sphere head, dark glass visor, neon lime smiling arch eyes & ear rings, top antenna, hexagonal chest badge, animated mitten hands, and rotating holo ring (`IntersectionObserver`-gated).

---

## 10. Responsive Design & Mobile-First Requirements

- **`<= 991.98px`:** Off-canvas `280px` left sidebar drawer (`100dvh`, `z-index: 1085`) with swipe-left close (`>65px`); fixed translucent `.hh-mobile-bottom-nav` (role-specific 5 tabs + `More` sheet trigger); injected sticky `.hh-mobile-options-ribbon` directly below `.hh-topbar`; `.hh-mobile-all-options-sheet` 2-column action drawer populated dynamically from sidebar nav items; `#hhHivemateFab` lifted clear of bottom nav (`calc(74px + env(safe-area-inset-bottom, 0px))`).
- **`<= 767.98px`:** Inputs forced to `font-size: 16px` (preventing iOS zoom); `.hh-table` and `.table-dark-custom` auto-tagged with `data-label` via `dashboard.js` and rendered as stacked rounded cards (`hh-mobile-card-table`); responsive chat viewport (`calc(100dvh - 142px)`). *(Ensure all tables across Student, Warden, Parent, Employee, and Founder use `.hh-table` or `.table-dark-custom` so none remain unstacked on phones.)*
- **`@media (hover: none) and (pointer: coarse)`:** Replace hover lifts with `:active { transform: scale(0.97) }`.

---

## 11. Security, Testing & Deployment Requirements

### Security Checklist
1. Global `CSRFProtect` + automatic hidden `csrf_token` injection + submit double-click lock in `main.js`.
2. Safe redirect validation (`is_safe_redirect_url` blocking protocol-relative `//`, `\`, and off-origin hosts).
3. Password strength validation (`>= 8` chars, alphabetic + numeric).
4. Upload verification (`save_verified_upload`): extension whitelist (`png, jpg, jpeg, webp`), `PIL.Image.verify()`, randomized filenames under `uploads/`, `@login_required` file serving route.
5. Sliding-window `RateLimiter` (`15 req/60s` on auth/register/reset, `20 req/60s` on AI/report POSTs, `180 req/60s` general -> `429`).
6. CSV formula-injection guard (`sanitize_csv_cell` prefixing `'=` / `'+'` / `'-'` / `'@'`).
7. OWASP headers (`X-Content-Type-Options`, `X-Frame-Options`, strict CSP, `no-store` Cache-Control on authenticated portals, HSTS on HTTPS).
8. Strict environment isolation (`.env` excluded from Git/packages; `.env.example` sanitized; never commit API keys, bot tokens, or `SECRET_KEY`).

### Testing Suite (`test_app.py`)
Write an automated `unittest` test suite covering at least **28 tests**: landing & login pages, registration validation & submission, Warden approval/rejection, Student/Employee/Parent authentication, metrics JSON API, HiveMate Q&A API, Going Out / I'm Back workflows + custom date/time validation, complaint submission, AI priority + duplicate detection + employee recommendation + task completion + Warden Work Done resolution verification, mess feedback + AI report, Lost & Found reporting + AI match, announcements, CSRF rejection (`400`), upload validation, open-redirect blocking, single-use password reset token via mocked Telegram API, CSV sanitization, security headers, and PWA + mobile asset serving.

### Deployment & Startup
1. Create Python `venv` & `pip install -r requirements.txt`.
2. Configure `.env` from `.env.example` (`USE_SQLITE=True` for local testing, or `USE_SQLITE=False` + MySQL 8 `DATABASE_URL` initialized with `schema.sql` for production; set `FLASK_ENV=production`, `SESSION_COOKIE_SECURE=True`, `SHOW_DEMO_CREDENTIALS=False` behind HTTPS WSGI server like Waitress/Gunicorn).
3. Run `python seed.py` and `python migrate_db.py`, verify with `python -m unittest test_app.py`, and launch `python run.py`.

---

## 12. Known Implementation Gaps in Existing Code (Instruction for Target Agent)

Unless instructed to keep legacy bugs identically, **cleanly resolve these known codebase discrepancies** while faithfully preserving all UI, styling, and features:
1. Fix `url_for('uploaded_file', ...)` double-prefixing in `parent/complaint_detail.html` and `parent/announcements.html` (where `image_url` stores `"/uploads/<name>"`, causing `/uploads//uploads/<name>` instead of rendering `src="{{ complaint.image_url }}"` cleanly as done in student/warden views).
2. Add missing `/warden/employees/<int:emp_id>/edit` route + modal/form referenced by `_sidebar_warden.html`, and add collision-safe unique ID generation in employee creation & preventive maintenance task creation.
3. Wire `data-meal` attributes on `student/mess.html` meal cards to pre-select `#meal_type` in `#feedbackModal`, format `rep.key_observations_json` cleanly in `warden/mess.html`, and bind live DB occupancy counts on `#hostels` cards + live health metadata on `founder/system_health.html`.
4. Add `.hh-table` to Parent and Warden Work Done tables so all tables convert into mobile cards on phones, and fix role-aware Home links + `_sidebar_role.html` support for Employee (`notifications.html`) and Founder (`lost_found`, `hive_mate`).
5. Add optional `user_telegram_chat_id` or per-user contact field so non-student password resets do not depend solely on a global env chat ID, and consider strengthening Parent portal verification beyond name+phone matching.
6. Note that `duplicate_complaint_ai.py` and `predictive_maintenance_ai.py` currently execute deterministic algorithms while `ComplaintIncidentGroup` creation UI is not yet exposed—either implement Warden incident-group merging UI + optional Gemini enrichment cleanly or keep deterministic reliability cleanly documented.
7. Remove unused DOM bindings in `landing-interactive.js` or wire them to matching hero elements, and clean up duplicate SW registration in `main.js`.

---

# Project Analysis Summary (Existing HostelHive State)

### 1. Current Technology Stack
- **Backend:** Python 3.12, Flask `3.1.3`, Flask-SQLAlchemy `3.1.1`, Flask-Login `0.6.3`, Flask-WTF `1.3.0`, Werkzeug `3.1.9`, `itsdangerous`
- **Database:** Dual SQLite (`hostelhive.db` + WAL PRAGMAs) & MySQL 8 (`PyMySQL==1.2.4`, `cryptography==51.0.1`, `schema.sql`) across **31 relational models**
- **AI & Media:** `google-generativeai==0.7.2`, `Pillow==13.0.0`, custom deterministic fallbacks
- **Alerts & HTTP:** `requests==2.34.2` (Telegram Bot API dispatcher & background poller), `python-dotenv==1.2.4`
- **Frontend:** Vanilla JS ES6+, Bootstrap `5.3.3`, Bootstrap Icons `1.11.3`, Chart.js `4.4.2`, Three.js `0.160.0`, Google Fonts (`Plus Jakarta Sans`, `Inter`, `JetBrains Mono`), custom CSS design system (`design-system.css`, `dashboard.css`, `components.css`, `liquid-glass.css`, `landing.css`, `mobile.css`), PWA Manifest + Service Worker

### 2. Implemented Features Observed in Source Code
- **5 Role Portals** (`student`, `parent`, `warden`, `employee`, `founder`) across **12 Flask blueprints** and **65 HTML templates**.
- **Student Operations:** Pending-approval onboarding, 1-tap Going Out / I'm Back with custom dates/times, Parent Telegram auto-linking & live SMS/Telegram toast, complaint filing with Web Speech voice input + verified photo upload + 5-step tracking + rating, 7-day mess menu & meal feedback, Lost & Found reporting, contacts, announcements, notifications, profile management.
- **Warden & Employee Operations:** Registration approvals, parent verification, multi-hostel movement monitor, verification queue for suspicious complaints, AI Smart Employee Recommendation scoring (`0–100`), Work Done sign-off queue, editable 7-day mess menu + AI report, editable staff contact directory, announcements broadcast, predictive maintenance preventive task dispatch, Chart.js analytics, formula-safe CSV export, Employee task progress & completion photo uploads.
- **Founder Command Center:** System metrics, user provisioning/password reset/deactivation, hostel tuning, AI module toggles/logs/latency stats, SMS retry, audit logs, system settings.
- **UI & Visuals:** 3D WebGL isometric campus with graffiti/vehicles/flags/statue + 3D HiveMate robot mascot, `0.65s` sliding login-curtain transitions, translucent obsidian dark glass + `#C8FF00` accent theme + light mode toggle, mobile bottom nav + sticky Quick-Access Ribbon + All-Options drawer.

### 3. Incomplete, Partially Wired, or Planned Features Found
- **True Optical Liquid Glass Refraction (`feDisplacementMap` / Chromatic Dispersion / Shaders):** Not present in current files; current UI uses pure CSS `backdrop-filter` translucent obsidian glass with specular top-edge borders.
- **`parent/complaint_detail.html` & `parent/announcements.html` `uploaded_file` Bug:** Both reference `url_for('uploaded_file', ...)` although the app registers `app.uploaded_file` in `app/__init__.py` (`/uploads/<path:filename>`) — Wait: in `app/__init__.py:95-96` `def uploaded_file(filename):` IS registered on `app` (`endpoint='uploaded_file'`), however if `image_url` is stored as `"/uploads/file.jpg"`, passing `/uploads/file.jpg` as `filename` produces `/uploads//uploads/file.jpg` unless stripped! *(Good catch from cross-checking `app/__init__.py` against `parent/` templates!)*
- **Missing `warden.edit_employee` Endpoint:** Referenced in `_sidebar_warden.html`, not implemented in `app/warden/routes.py` or templates.
- **Unlinked UI Controls & Minor Bugs:** `student/mess.html` `data-meal` doesn't pre-select modal select; `warden/mess.html` renders raw `key_observations_json` JSON text; `landing/index.html` hardcodes 4 hostel occupancy percentages & disables demo `GOING OUT` button; `landing-interactive.js` references missing hero simulator DOM IDs.
- **AI & Schema Deltas:** `duplicate_complaint_ai.py` and `predictive_maintenance_ai.py` run rule-based logic without calling Gemini; `lost_found_ai.py` calls `genai` directly bypassing `BaseAiService` logging/overrides; `ComplaintIncidentGroup` has no Warden create/merge route; `schema.sql` omits `parent_contacts.user_id` (patched via SQLite/live startup `ALTER TABLE` check).
- **Security/Auth Edge Cases:** Passwordless name+phone login on `/parent/login`; Telegram-only password reset relies on global chat ID for Wardens/Employees/Founders (`User` lacks a `telegram_chat_id` column).

### 4. Exact Design Characteristics
- `#050606` midnight obsidian background + `40px` hairline grid, `#F5F3EF` warm bone text, `#C8FF00` signature acid-lime CTA/active edge accent.
- Translucent dark obsidian panels (`0.24`–`0.46` alpha, `blur(8px–14px) saturate(140%)`, `1px` bright top rim border), strictly opaque modals (`#FFFFFF` light / `#0d1012` dark).
- `Plus Jakarta Sans` headings (`600` weight), `Inter` body, `JetBrains Mono` IDs/clocks/`tabular-nums`, Bootstrap Icons only.

### 5. Missing External Dependencies / Context Needed for Exact Rebuild
- External credentials not bundled in source control: `GEMINI_API_KEY`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, MySQL credentials (`DATABASE_URL`), and a production `SECRET_KEY`.
- External CDN internet access for Bootstrap `5.3.3`, Bootstrap Icons `1.11.3`, Google Fonts, Chart.js `4.4.2`, Three.js `0.160.0`, and `api.qrserver.com` (unless self-hosted into `app/static/`).
