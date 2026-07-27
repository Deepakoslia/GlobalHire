# GlobalHire 🌍 — Global Hiring Platform

A full-stack, Deel-inspired hiring platform built with **Flask + MySQL** on the backend and **HTML/CSS/JavaScript** on the frontend. Green & black modern SaaS theme, fully responsive, with authentication, job postings, applications, and role-based dashboards (User & Admin).

---

## 📁 Project Structure

```
GlobalHire/
├── backend/                 # Python / Flask application
│   ├── app.py                # Main Flask app — all routes & APIs
│   ├── config.py             # Configuration (reads .env)
│   └── db.py                 # MySQL connection pool + query helpers
│
├── database/                 # Database layer
│   ├── schema.sql             # Reference SQL schema
│   └── init_db.py             # Creates DB, tables & seeds dummy data
│
├── frontend/                 # Frontend (HTML / CSS / JS)
│   ├── templates/             # Jinja2 HTML templates
│   │   ├── base.html
│   │   ├── index.html
│   │   ├── login.html
│   │   ├── signup.html
│   │   ├── jobs.html
│   │   ├── job_detail.html
│   │   ├── post_job.html
│   │   ├── dashboard_user.html
│   │   ├── dashboard_admin.html
│   │   ├── profile.html
│   │   ├── 404.html / 403.html / db_error.html
│   └── static/
│       ├── css/style.css      # Green & black design system
│       ├── js/script.js       # Interactivity & animations
│       └── img/
│
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🚀 Quick Start (Run Locally in Browser)

### 1. Install prerequisites

- **Python 3.9+** — [python.org](https://www.python.org/downloads/)
- **MySQL Server** (or MySQL via [XAMPP](https://www.apachefriends.org/) / [MySQL Installer](https://dev.mysql.com/downloads/installer/)) — must be running locally.

### 2. Install Python dependencies

From the project root (`GlobalHire/`):

```bash
pip install -r requirements.txt
```

This installs `flask`, `mysql-connector-python`, `Werkzeug`, and `python-dotenv`.

### 3. Configure your database credentials

Copy `.env.example` to `.env` in the project root and edit if your MySQL user/password differ from the defaults (`root` / empty password):

```bash
copy .env.example .env        # Windows
# or
cp .env.example .env          # macOS/Linux
```

```
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=
MYSQL_DB=globalhire_db
```

### 4. Initialize the database

This creates the `globalhire_db` database, all tables, and seeds demo data:

```bash
python database/init_db.py
```

You should see output ending with demo login credentials.

### 5. Run the app

```bash
python backend/app.py
```

### 6. Open in your browser

```
http://127.0.0.1:5000/
```

That's it — GlobalHire is live! 🎉

---

## 🔑 Demo Accounts

| Role  | Email                     | Password      |
|-------|---------------------------|---------------|
| Admin | admin@globalhire.com       | admin123      |
| User  | sarah@globalhire.com       | password123   |
| User  | michael@globalhire.com     | password123   |
| User  | ananya@globalhire.com      | password123   |
| User  | james@globalhire.com       | password123   |

---

## ✨ Features

- **Landing page** with hero, stats, features, "how it works", testimonials and CTA
- **Signup / Login / Logout** with hashed passwords (Werkzeug) & server-side sessions
- **Job listings** with search + filters (keyword, category, location, job type)
- **Job detail page** with apply flow (cover letter) and application tracking
- **Post a Job** — any logged-in user can publish a listing
- **User Dashboard** — manage your posted jobs & track your applications
- **Admin Dashboard** — manage all users, jobs & applications platform-wide
- **Profile page** — update personal info, bio, skills & password
- **JSON REST APIs** — `/api/jobs`, `/api/jobs/<id>`, `/api/applications`, `/api/users/me`
- **Responsive, animated Green & Black UI** inspired by Deel

---

## 🛠 Troubleshooting

**"Could not connect to MySQL server"**
Make sure MySQL is installed and the service is running (`services.msc` on Windows, or start XAMPP's MySQL module), and that the credentials in `.env` are correct.

**"Access denied for user 'root'@'localhost'"**
Update `MYSQL_PASSWORD` in your `.env` file to match your actual MySQL root password.

**Port 5000 already in use**
Stop whatever else is using port 5000, or edit the last line of `backend/app.py`:
`app.run(debug=True, port=5001)`

**Tables already exist but look empty**
Run `python database/init_db.py` again — it only seeds demo data if the `users` table is empty. To fully reset, drop the `globalhire_db` database in MySQL and re-run the script.

---

## 🧱 Tech Stack

- **Backend:** Flask (Python), Werkzeug security, session-based auth
- **Database:** MySQL (via `mysql-connector-python`)
- **Frontend:** HTML5, CSS3 (custom design system, no frameworks), vanilla JavaScript
- **Fonts:** Inter (Google Fonts)
