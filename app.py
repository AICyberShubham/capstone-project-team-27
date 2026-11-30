# ==============================================================================
# IIT Patna - Department of Computer Science & Engineering Portal
# Capstone Project Backend Server (Team 27)
# Built using Python, Flask & SQLite3 (1st/2nd-semester B.Tech student style)
# ==============================================================================

import os
from flask import Flask, request, jsonify, send_from_directory, render_template_string, session, redirect, url_for
from backend.database import get_db_connection, init_db
from backend.seed_data import seed_database

# Base directory paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PAGES_DIR = os.path.join(BASE_DIR, 'pages')
ASSETS_DIR = os.path.join(BASE_DIR, 'assets')

app = Flask(__name__)
app.secret_key = 'iitp_capstone_2026_secret_key'

# Admin Credentials
ADMIN_USERNAME = 'iitp'
ADMIN_PASSWORD = 'capstone47'

# Auto-initialize and seed database on first run
seed_database()

# Enable standard CORS for local testing
@app.after_request
def add_cors_headers(response):
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type,Authorization'
    response.headers['Access-Control-Allow-Methods'] = 'GET,POST,PUT,DELETE,OPTIONS'
    return response

# ------------------------------------------------------------------------------
# 1. Page & Static File Serving Routes
# ------------------------------------------------------------------------------

@app.route('/')
def home():
    """Serve the root index.html home page."""
    return send_from_directory(BASE_DIR, 'index.html')

@app.route('/pages/<path:filename>')
def serve_page(filename):
    """Serve HTML pages from the pages/ directory."""
    return send_from_directory(PAGES_DIR, filename)

@app.route('/assets/<path:filename>')
def serve_assets(filename):
    """Serve CSS, JS, images, and documents from the assets/ directory."""
    return send_from_directory(ASSETS_DIR, filename)

# ------------------------------------------------------------------------------
# 2. REST API Endpoints
# ------------------------------------------------------------------------------

@app.route('/api/announcements', methods=['GET', 'POST'])
def handle_announcements():
    """GET active announcements or POST a new announcement."""
    conn = get_db_connection()
    cursor = conn.cursor()

    if request.method == 'POST':
        data = request.get_json() or request.form
        title = data.get('title', '').strip()
        category = data.get('category', 'General').strip()
        link = data.get('link', '#').strip()
        date_posted = data.get('date_posted', '').strip()

        if not title:
            conn.close()
            return jsonify({'success': False, 'message': 'Announcement title is required'}), 400

        cursor.execute('''
            INSERT INTO announcements (title, category, link, date_posted, is_active)
            VALUES (?, ?, ?, ?, 1)
        ''', (title, category, link, date_posted))
        conn.commit()
        new_id = cursor.lastrowid
        conn.close()
        return jsonify({'success': True, 'message': 'Announcement added successfully!', 'id': new_id}), 201

    # GET requests
    limit = request.args.get('limit', type=int)
    query = 'SELECT * FROM announcements WHERE is_active = 1 ORDER BY id DESC'
    if limit:
        query += f' LIMIT {limit}'

    cursor.execute(query)
    rows = cursor.fetchall()
    announcements = [dict(row) for row in rows]
    conn.close()
    return jsonify({'success': True, 'count': len(announcements), 'data': announcements})


@app.route('/api/faculty', methods=['GET'])
def get_faculty():
    """GET faculty directory with optional search filter (?search=...)."""
    search_query = request.args.get('search', '').strip()
    conn = get_db_connection()
    cursor = conn.cursor()

    if search_query:
        param = f'%{search_query}%'
        cursor.execute('''
            SELECT * FROM faculty 
            WHERE name LIKE ? OR specialization LIKE ? OR designation LIKE ?
            ORDER BY id ASC
        ''', (param, param, param))
    else:
        cursor.execute('SELECT * FROM faculty ORDER BY id ASC')

    rows = cursor.fetchall()
    faculty_list = [dict(row) for row in rows]
    conn.close()
    return jsonify({'success': True, 'count': len(faculty_list), 'data': faculty_list})


@app.route('/api/events', methods=['GET'])
def get_events():
    """GET events filtered by type (?type=upcoming or ?type=past)."""
    event_type = request.args.get('type', '').strip().lower()
    conn = get_db_connection()
    cursor = conn.cursor()

    if event_type in ['upcoming', 'past']:
        cursor.execute('SELECT * FROM events WHERE event_type = ? ORDER BY id ASC', (event_type,))
    else:
        cursor.execute('SELECT * FROM events ORDER BY id ASC')

    rows = cursor.fetchall()
    events_list = [dict(row) for row in rows]
    conn.close()
    return jsonify({'success': True, 'count': len(events_list), 'data': events_list})


@app.route('/api/events/register', methods=['POST'])
def register_event():
    """Register a student for an upcoming event."""
    data = request.get_json() or request.form
    student_name = data.get('student_name', '').strip()
    roll_number = data.get('roll_number', '').strip()
    email = data.get('email', '').strip()
    department = data.get('department', 'CSE').strip()
    event_name = data.get('event_name', '').strip()

    # Validation
    if not (student_name and roll_number and email and event_name):
        return jsonify({
            'success': False, 
            'message': 'Please fill all required fields (Name, Roll No, Email, Event).'
        }), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO event_registrations (student_name, roll_number, email, department, event_name)
        VALUES (?, ?, ?, ?, ?)
    ''', (student_name, roll_number, email, department, event_name))
    conn.commit()
    registration_id = cursor.lastrowid
    conn.close()

    return jsonify({
        'success': True,
        'registration_id': registration_id,
        'message': f'Registration confirmed for {student_name} ({event_name})! A verification has been logged.'
    }), 201


@app.route('/api/contact', methods=['POST'])
def submit_contact():
    """Submit a student query or grievance redressal form."""
    data = request.get_json() or request.form
    student_name = (data.get('student_name') or data.get('name') or '').strip()
    email = data.get('email', '').strip()
    category = data.get('category', 'General Query').strip()
    subject = data.get('subject', '').strip()
    message = data.get('message', '').strip()

    # Validation
    if not (student_name and email and subject and message):
        return jsonify({
            'success': False,
            'message': 'Please provide your Name, Email, Subject, and Message.'
        }), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO student_queries (student_name, email, category, subject, message)
        VALUES (?, ?, ?, ?, ?)
    ''', (student_name, email, category, subject, message))
    conn.commit()
    ticket_id = cursor.lastrowid
    conn.close()

    return jsonify({
        'success': True,
        'ticket_id': ticket_id,
        'query_id': ticket_id,
        'message': f'Thank you {student_name}. Your inquiry (Ticket #{ticket_id}) has been recorded. The department office will respond soon.'
    }), 201


@app.route('/api/courses', methods=['GET'])
def get_courses():
    """GET courses list with optional program filter (?program=B.Tech, M.Tech, Ph.D.)."""
    program = request.args.get('program', '').strip()
    conn = get_db_connection()
    cursor = conn.cursor()

    if program:
        cursor.execute('SELECT * FROM courses WHERE program = ? ORDER BY id ASC', (program,))
    else:
        cursor.execute('SELECT * FROM courses ORDER BY id ASC')

    rows = cursor.fetchall()
    courses_list = [dict(row) for row in rows]
    conn.close()
    return jsonify({'success': True, 'count': len(courses_list), 'data': courses_list})


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """GET high-level portal statistics."""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('SELECT COUNT(*) FROM faculty')
    faculty_count = cursor.fetchone()[0]

    cursor.execute('SELECT COUNT(*) FROM event_registrations')
    registrations_count = cursor.fetchone()[0]

    cursor.execute('SELECT COUNT(*) FROM events')
    events_count = cursor.fetchone()[0]

    cursor.execute('SELECT COUNT(*) FROM student_queries')
    queries_count = cursor.fetchone()[0]

    conn.close()
    return jsonify({
        'success': True,
        'data': {
            'faculty_count': faculty_count,
            'event_registrations': registrations_count,
            'total_events': events_count,
            'student_queries': queries_count
        }
    })

# ------------------------------------------------------------------------------
# 3. Simple Student-Style Admin Dashboard
# ------------------------------------------------------------------------------

ADMIN_LOGIN_HTML = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>IIT Patna CSE - Admin Login</title>
    <link rel="stylesheet" href="/assets/css/style.css">
    <style>
        .login-wrap {
            min-height: calc(100vh - 200px);
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 40px 15px;
        }
        .login-card {
            background: #ffffff;
            width: 100%;
            max-width: 420px;
            padding: 35px 30px;
            border-radius: 10px;
            box-shadow: 0 8px 30px rgba(15, 43, 92, 0.15);
            border-top: 5px solid #0f2b5c;
        }
        .login-header {
            text-align: center;
            margin-bottom: 25px;
        }
        .login-header img {
            height: 60px;
            margin-bottom: 12px;
        }
        .login-header h2 {
            font-size: 1.3rem;
            color: #0f2b5c;
            margin-bottom: 4px;
        }
        .login-header p {
            font-size: 0.88rem;
            color: #666;
        }
        .alert-error {
            background: #ffebee;
            color: #c62828;
            border: 1px solid #ffcdd2;
            padding: 10px 14px;
            border-radius: 6px;
            font-size: 0.88rem;
            margin-bottom: 20px;
        }
    </style>
</head>
<body>

<div class="width-100 top-header inner-page-header">
    <div class="container">
        <div class="logo">
            <img src="/assets/images/logo/primary-logo.png" alt="IIT Patna Logo">
            <div class="logo-text">
                <h3>भारतीय प्रौद्योगिकी संस्थान पटना</h3>
                <h3>Department of Computer Science &amp; Engineering</h3>
            </div>
        </div>
        <nav>
            <ul class="main-menu">
                <li><a href="/">Back to Portal</a></li>
            </ul>
        </nav>
    </div>
</div>

<div class="login-wrap">
    <div class="login-card">
        <div class="login-header">
            <img src="/assets/images/logo/primary-logo.png" alt="IIT Patna">
            <h2>Department Admin Portal</h2>
            <p>Enter your administrative credentials to continue</p>
        </div>

        {% if error %}
        <div class="alert-error">
            ⚠️ {{ error }}
        </div>
        {% endif %}

        <form method="POST" action="/admin/login">
            <div class="form-group">
                <label class="form-label" for="username">Admin ID / Username</label>
                <input type="text" id="username" name="username" class="form-input" placeholder="Enter Admin ID" required autofocus>
            </div>

            <div class="form-group" style="margin-top: 14px;">
                <label class="form-label" for="password">Password</label>
                <input type="password" id="password" name="password" class="form-input" placeholder="Enter Admin Password" required>
            </div>

            <div style="margin-top: 22px;">
                <button type="submit" class="btn-submit" style="width: 100%; justify-content: center;">
                    🔒 Log In to Admin Panel
                </button>
            </div>
        </form>

        <div style="margin-top: 20px; text-align: center;">
            <a href="/" style="font-size: 0.88rem; color: #1b4fa0; text-decoration: none;">&larr; Return to Department Website</a>
        </div>
    </div>
</div>

<footer class="site-footer">
    <div class="footer-container">
        <p>&copy; 2026 IIT Patna CSE Department Portal &bull; Team 27 Capstone Project</p>
    </div>
</footer>

</body>
</html>
'''

ADMIN_HTML = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>CSE Department Portal - Admin Dashboard</title>
    <link rel="stylesheet" href="/assets/css/style.css">
    <style>
        .admin-box {
            background: #ffffff;
            border-radius: 8px;
            padding: 24px;
            margin-bottom: 24px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.08);
            border-top: 4px solid #1b4fa0;
        }
        .admin-form input, .admin-form select, .admin-form textarea {
            width: 100%;
            padding: 10px;
            margin: 8px 0 16px;
            border: 1px solid #ccc;
            border-radius: 4px;
            box-sizing: border-box;
            font-size: 14px;
        }
        .btn-submit {
            background: #1b4fa0;
            color: #fff;
            padding: 10px 20px;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            font-weight: bold;
        }
        .btn-submit:hover {
            background: #0f2b5c;
        }
        .tag-pill {
            display: inline-block;
            padding: 4px 10px;
            background: #e8f0fe;
            color: #1b4fa0;
            border-radius: 12px;
            font-size: 12px;
            font-weight: bold;
        }
    </style>
</head>
<body>

<div class="width-100 top-header inner-page-header">
    <div class="container">
        <div class="logo">
            <img src="/assets/images/logo/primary-logo.png" alt="IIT Patna Logo">
            <div class="logo-text">
                <h3>भारतीय प्रौद्योगिकी संस्थान पटना</h3>
                <h3>Department of Computer Science &amp; Engineering</h3>
            </div>
        </div>
        <nav>
            <ul class="main-menu" style="display: flex; align-items: center; gap: 12px;">
                <li><span style="color: #ffd166; font-size: 13px; font-weight: bold;">👤 Admin: iitp</span></li>
                <li><a href="/">Portal Home</a></li>
                <li><a href="/admin">Refresh</a></li>
                <li><a href="/admin/logout" style="background: #dc3545; color: #fff; padding: 6px 12px; border-radius: 4px; font-weight: bold; text-decoration: none;">Logout</a></li>
            </ul>
        </nav>
    </div>
</div>

<div class="container" style="padding-top: 30px; padding-bottom: 50px;">
    
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 25px;">
        <div>
            <h1 style="color: #0f2b5c; margin-bottom: 6px;">Department Portal Admin Dashboard</h1>
            <p style="color: #555; margin: 0;">Manage announcements, view event registrations, and monitor student queries.</p>
        </div>
        <a href="/" class="profile-btn" style="background: #1b4fa0;">Visit Website</a>
    </div>

    <!-- Quick Stats Grid -->
    <div class="stats-grid" style="margin-bottom: 30px;">
        <div class="stat-box">
            <div class="stat-number">{{ stats.faculty_count }}</div>
            <div class="stat-label">Faculty Listed</div>
        </div>
        <div class="stat-box">
            <div class="stat-number">{{ stats.event_registrations }}</div>
            <div class="stat-label">Event Registrations</div>
        </div>
        <div class="stat-box">
            <div class="stat-number">{{ stats.student_queries }}</div>
            <div class="stat-label">Student Inquiries</div>
        </div>
        <div class="stat-box">
            <div class="stat-number">{{ stats.total_events }}</div>
            <div class="stat-label">Total Events</div>
        </div>
    </div>

    <!-- Section 1: Add New Announcement -->
    <div class="admin-box">
        <h2>Post New Department Announcement</h2>
        <p>Broadcast notices instantly to the homepage news ticker and noticeboard.</p>
        <form action="/api/announcements" method="POST" class="admin-form">
            <label><strong>Announcement Headline:</strong></label>
            <input type="text" name="title" placeholder="e.g. Schedule for B.Tech Minor Project Evaluations released" required>
            
            <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 15px;">
                <div>
                    <label><strong>Category:</strong></label>
                    <select name="category">
                        <option value="Academics">Academics</option>
                        <option value="Admissions">Admissions</option>
                        <option value="Events">Events</option>
                        <option value="Research">Research</option>
                        <option value="Placements">Placements</option>
                    </select>
                </div>
                <div>
                    <label><strong>Target Link:</strong></label>
                    <input type="text" name="link" value="pages/academic.html" placeholder="e.g. pages/academic.html">
                </div>
                <div>
                    <label><strong>Date:</strong></label>
                    <input type="date" name="date_posted" required>
                </div>
            </div>
            
            <button type="submit" class="btn-submit">Publish Announcement</button>
        </form>
    </div>

    <!-- Section 2: Student Event Registrations -->
    <div class="admin-box">
        <h2>Recent Event Registrations</h2>
        <p>All student registrations received through the upcoming events portal:</p>
        <table class="custom-table">
            <thead>
                <tr>
                    <th>ID</th>
                    <th>Student Name</th>
                    <th>Roll Number</th>
                    <th>Email</th>
                    <th>Department</th>
                    <th>Event Selected</th>
                    <th>Timestamp</th>
                </tr>
            </thead>
            <tbody>
                {% if registrations %}
                    {% for reg in registrations %}
                    <tr>
                        <td>#{{ reg.id }}</td>
                        <td><strong>{{ reg.student_name }}</strong></td>
                        <td>{{ reg.roll_number }}</td>
                        <td><a href="mailto:{{ reg.email }}">{{ reg.email }}</a></td>
                        <td>{{ reg.department }}</td>
                        <td><span class="tag-pill">{{ reg.event_name }}</span></td>
                        <td>{{ reg.registered_at }}</td>
                    </tr>
                    {% endfor %}
                {% else %}
                    <tr>
                        <td colspan="7" style="text-align: center; color: #777;">No event registrations recorded yet. Register via the Upcoming Events page!</td>
                    </tr>
                {% endif %}
            </tbody>
        </table>
    </div>

    <!-- Section 3: Student Inquiries & Grievances -->
    <div class="admin-box">
        <h2>Student Inquiries &amp; Grievance Submissions</h2>
        <p>Messages and questions submitted by students via the Internal Portal:</p>
        <table class="custom-table">
            <thead>
                <tr>
                    <th>Ticket</th>
                    <th>Student Name</th>
                    <th>Email</th>
                    <th>Category</th>
                    <th>Subject</th>
                    <th>Message Details</th>
                    <th>Date</th>
                    <th>Status</th>
                </tr>
            </thead>
            <tbody>
                {% if queries %}
                    {% for q in queries %}
                    <tr>
                        <td><strong>#{{ q.id }}</strong></td>
                        <td>{{ q.student_name }}</td>
                        <td><a href="mailto:{{ q.email }}">{{ q.email }}</a></td>
                        <td><span class="tag-pill">{{ q.category }}</span></td>
                        <td>{{ q.subject }}</td>
                        <td>{{ q.message }}</td>
                        <td>{{ q.submitted_at }}</td>
                        <td><span style="color: green; font-weight: bold;">{{ q.status }}</span></td>
                    </tr>
                    {% endfor %}
                {% else %}
                    <tr>
                        <td colspan="8" style="text-align: center; color: #777;">No student inquiries recorded yet. Submissions from the Internal portal appear here!</td>
                    </tr>
                {% endif %}
            </tbody>
        </table>
    </div>

</div>

<footer class="site-footer">
    <div class="footer-container">
        <p>&copy; 2026 IIT Patna CSE Department Portal &bull; Team 27 Capstone Project</p>
    </div>
</footer>

</body>
</html>
'''

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    """Handle administrative authentication with username and password."""
    if session.get('admin_logged_in'):
        return redirect('/admin')

    error = None
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            session['admin_username'] = username
            return redirect('/admin')
        else:
            error = 'Invalid Admin ID or Password. Please try again.'

    return render_template_string(ADMIN_LOGIN_HTML, error=error)


@app.route('/admin/logout')
def admin_logout():
    """Clear administrative session and redirect to login."""
    session.pop('admin_logged_in', None)
    session.pop('admin_username', None)
    return redirect('/admin/login')


@app.route('/admin')
def admin_dashboard():
    """Render the simple student-crafted administrative dashboard (Protected)."""
    if not session.get('admin_logged_in'):
        return redirect('/admin/login')

    conn = get_db_connection()
    cursor = conn.cursor()

    # Get registrations
    cursor.execute('SELECT * FROM event_registrations ORDER BY id DESC')
    registrations = [dict(row) for row in cursor.fetchall()]

    # Get queries
    cursor.execute('SELECT * FROM student_queries ORDER BY id DESC')
    queries = [dict(row) for row in cursor.fetchall()]

    # Get stats
    cursor.execute('SELECT COUNT(*) FROM faculty')
    faculty_count = cursor.fetchone()[0]

    cursor.execute('SELECT COUNT(*) FROM events')
    total_events = cursor.fetchone()[0]

    conn.close()

    stats = {
        'faculty_count': faculty_count,
        'event_registrations': len(registrations),
        'student_queries': len(queries),
        'total_events': total_events
    }

    return render_template_string(ADMIN_HTML, stats=stats, registrations=registrations, queries=queries)

# ------------------------------------------------------------------------------
# 4. Local Development Server Execution
# ------------------------------------------------------------------------------

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print(f"==================================================")
    print(f"IIT Patna CSE Portal Backend Server - Team 27")
    print(f"Starting server on: http://127.0.0.1:{port}")
    print(f"Admin Dashboard:    http://127.0.0.1:{port}/admin")
    print(f"API Endpoint:       http://127.0.0.1:{port}/api/announcements")
    print(f"==================================================")
    app.run(host='0.0.0.0', port=port, debug=True)
