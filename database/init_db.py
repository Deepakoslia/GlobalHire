"""
GlobalHire database initializer.

Run this ONCE (and any time you want to reset your data) before starting
the Flask app. From the project root:

    python database/init_db.py

It will:
  1. Create the `globalhire_db` database if it doesn't exist.
  2. Create the users / jobs / applications tables.
  3. Seed dummy data (an admin account, a few users, jobs, applications)
     so the site looks alive the first time you open it in the browser.
"""

import os
import sys

import mysql.connector
from werkzeug.security import generate_password_hash

BACKEND_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "backend")
sys.path.insert(0, os.path.abspath(BACKEND_DIR))

from config import Config  # noqa: E402


def get_server_connection():
    """Connect to the MySQL server (no database selected yet)."""
    return mysql.connector.connect(
        host=Config.MYSQL_HOST,
        port=Config.MYSQL_PORT,
        user=Config.MYSQL_USER,
        password=Config.MYSQL_PASSWORD,
    )


CREATE_USERS = """
CREATE TABLE IF NOT EXISTS users (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    full_name     VARCHAR(120)  NOT NULL,
    email         VARCHAR(150)  NOT NULL UNIQUE,
    password      VARCHAR(255)  NOT NULL,
    role          ENUM('user', 'admin') NOT NULL DEFAULT 'user',
    company_name  VARCHAR(150)  DEFAULT NULL,
    phone         VARCHAR(30)   DEFAULT NULL,
    location      VARCHAR(120)  DEFAULT NULL,
    bio           TEXT          DEFAULT NULL,
    skills        VARCHAR(255)  DEFAULT NULL,
    created_at    TIMESTAMP     DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;
"""

CREATE_JOBS = """
CREATE TABLE IF NOT EXISTS jobs (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    title         VARCHAR(150)  NOT NULL,
    company       VARCHAR(150)  NOT NULL,
    description   TEXT          NOT NULL,
    category      VARCHAR(80)   DEFAULT 'General',
    location      VARCHAR(120)  DEFAULT 'Remote',
    job_type      ENUM('Full-time','Part-time','Contract','Remote','Internship') NOT NULL DEFAULT 'Full-time',
    salary_min    INT           DEFAULT 0,
    salary_max    INT           DEFAULT 0,
    status        ENUM('Open','Closed') NOT NULL DEFAULT 'Open',
    posted_by     INT           NOT NULL,
    created_at    TIMESTAMP     DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (posted_by) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;
"""

CREATE_COMPANIES = """
CREATE TABLE IF NOT EXISTS companies (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    name          VARCHAR(150)  NOT NULL UNIQUE,
    industry      VARCHAR(100)  DEFAULT 'Technology',
    location      VARCHAR(120)  DEFAULT 'Remote',
    website       VARCHAR(200)  DEFAULT NULL,
    description   TEXT          DEFAULT NULL,
    status        ENUM('Active','Inactive') NOT NULL DEFAULT 'Active',
    created_at    TIMESTAMP     DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;
"""

CREATE_TEAM_ROLES = """
CREATE TABLE IF NOT EXISTS team_roles (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    name          VARCHAR(100)  NOT NULL UNIQUE,
    description   VARCHAR(255)  DEFAULT NULL,
    created_at    TIMESTAMP     DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;
"""

CREATE_COMPANY_MEMBERS = """
CREATE TABLE IF NOT EXISTS company_members (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    company_id    INT           NOT NULL,
    user_id       INT           NOT NULL,
    team_role_id  INT           NOT NULL,
    status        ENUM('Active','Inactive') NOT NULL DEFAULT 'Active',
    joined_at     TIMESTAMP     DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (team_role_id) REFERENCES team_roles(id) ON DELETE CASCADE,
    UNIQUE KEY unique_member (company_id, user_id)
) ENGINE=InnoDB;
"""

CREATE_APPLICATIONS = """
CREATE TABLE IF NOT EXISTS applications (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    job_id        INT           NOT NULL,
    user_id       INT           NOT NULL,
    cover_letter  TEXT          DEFAULT NULL,
    status        ENUM('Pending','Reviewed','Accepted','Rejected') NOT NULL DEFAULT 'Pending',
    applied_at    TIMESTAMP     DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (job_id) REFERENCES jobs(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    UNIQUE KEY unique_application (job_id, user_id)
) ENGINE=InnoDB;
"""


def main():
    print("GlobalHire :: initializing database...")
    try:
        server_conn = get_server_connection()
    except mysql.connector.Error as err:
        print("\n[ERROR] Could not connect to MySQL server.")
        print(f"        {err}")
        print("\nCheck that:")
        print("  1. MySQL server is installed and running.")
        print("  2. MYSQL_USER / MYSQL_PASSWORD in your .env (or backend/config.py) are correct.")
        sys.exit(1)

    cur = server_conn.cursor()
    cur.execute(f"CREATE DATABASE IF NOT EXISTS {Config.MYSQL_DB} "
                f"CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
    server_conn.commit()
    cur.close()
    server_conn.close()
    print(f"  - Database '{Config.MYSQL_DB}' ready.")

    conn = mysql.connector.connect(
        host=Config.MYSQL_HOST,
        port=Config.MYSQL_PORT,
        user=Config.MYSQL_USER,
        password=Config.MYSQL_PASSWORD,
        database=Config.MYSQL_DB,
    )
    cur = conn.cursor()

    cur.execute(CREATE_USERS)
    cur.execute(CREATE_COMPANIES)
    cur.execute(CREATE_TEAM_ROLES)
    cur.execute(CREATE_COMPANY_MEMBERS)
    cur.execute(CREATE_JOBS)
    cur.execute(CREATE_APPLICATIONS)
    conn.commit()
    print("  - Tables created (users, companies, roles, members, jobs, applications).")

    cur.execute("SELECT COUNT(*) FROM users")
    (user_count,) = cur.fetchone()

    if user_count > 0:
        print("  - User data already exists, seeding companies/roles/members if needed.")
        seed_org(cur, conn)
    else:
        seed(cur, conn)
        print("  - Dummy data seeded successfully.")

    cur.close()
    conn.close()

    print("\nAll set! Start the app with:")
    print("    python backend/app.py")
    print("Then open http://127.0.0.1:5000/ in your browser.\n")
    print("Demo accounts:")
    print("    Admin:  admin@globalhire.com / admin123")
    print("    User:   sarah@globalhire.com / password123")


def seed(cur, conn):
    users = [
        ("User", "admin@globalhire.com", "admin123", "admin", "GlobalHire Inc.",
         "+91 90000 00001", "Jaipur, India", "Platform administrator for GlobalHire.", "Management,Operations"),
        ("Sarah Johnson", "sarah@globalhire.com", "password123", "user", "NovaTech Solutions",
         "+1 415 555 0101", "San Francisco, USA", "Product-minded engineering manager hiring across the globe.",
         "Leadership,Hiring,Product"),
        ("Michael Chen", "michael@globalhire.com", "password123", "user", None,
         "+1 647 555 0110", "Toronto, Canada", "Full-stack developer looking for remote opportunities.",
         "React,Node.js,Python,SQL"),
        ("Ananya Rao", "ananya@globalhire.com", "password123", "user", None,
         "+91 98765 43210", "Bengaluru, India", "UI/UX designer passionate about clean, human-centered design.",
         "Figma,UI Design,Prototyping"),
        ("James Wilson", "james@globalhire.com", "password123", "user", "BrightWorks Ltd.",
         "+44 20 7946 0011", "London, UK", "Talent acquisition lead building distributed teams.",
         "Recruiting,HR,Negotiation"),
    ]

    user_ids = {}
    for full_name, email, password, role, company, phone, location, bio, skills in users:
        hashed = generate_password_hash(password)
        cur.execute(
            """INSERT INTO users
               (full_name, email, password, role, company_name, phone, location, bio, skills)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            (full_name, email, hashed, role, company, phone, location, bio, skills),
        )
        user_ids[email] = cur.lastrowid
    conn.commit()

    jobs = [
        ("Senior Frontend Engineer", "NovaTech Solutions",
         "Build beautiful, performant interfaces with React and TypeScript for our global fintech product. "
         "Work closely with design and backend teams in a fully remote environment.",
         "Engineering", "Remote", "Full-time", 90000, 130000, "sarah@globalhire.com"),
        ("Backend Engineer (Python/Flask)", "NovaTech Solutions",
         "Design and maintain scalable APIs powering our hiring platform. Experience with MySQL and "
         "cloud infrastructure is a plus.",
         "Engineering", "Remote", "Full-time", 85000, 120000, "sarah@globalhire.com"),
        ("Product Designer", "BrightWorks Ltd.",
         "Own the end-to-end design process for our recruiter tools, from research to high-fidelity prototypes.",
         "Design", "London, UK", "Full-time", 60000, 85000, "james@globalhire.com"),
        ("Talent Acquisition Specialist", "BrightWorks Ltd.",
         "Source and engage top global talent for our fast-growing client portfolio. Great communication "
         "skills required.",
         "Human Resources", "Hybrid - London", "Full-time", 45000, 65000, "james@globalhire.com"),
        ("Remote Customer Success Manager", "NovaTech Solutions",
         "Help our global customers succeed with onboarding, training, and proactive support.",
         "Customer Success", "Remote", "Full-time", 55000, 75000, "sarah@globalhire.com"),
        ("Junior Data Analyst", "BrightWorks Ltd.",
         "Analyze hiring funnel data to help our clients make better recruiting decisions. Great entry-level role.",
         "Data", "London, UK", "Internship", 25000, 32000, "james@globalhire.com"),
        ("DevOps Engineer", "NovaTech Solutions",
         "Own CI/CD pipelines and cloud infrastructure (AWS) supporting a globally distributed engineering team.",
         "Engineering", "Remote", "Contract", 70000, 100000, "sarah@globalhire.com"),
        ("Marketing Content Writer", "BrightWorks Ltd.",
         "Craft compelling content for our careers blog and social channels to attract global talent.",
         "Marketing", "Remote", "Part-time", 20000, 35000, "james@globalhire.com"),
        ("Mobile App Developer (Flutter)", "NovaTech Solutions",
         "Build cross-platform mobile experiences for job seekers on the go.",
         "Engineering", "Remote", "Full-time", 75000, 105000, "sarah@globalhire.com"),
        ("HR Operations Coordinator", "BrightWorks Ltd.",
         "Support onboarding, payroll coordination, and compliance across multiple countries.",
         "Human Resources", "London, UK", "Full-time", 40000, 55000, "james@globalhire.com"),
    ]

    job_ids = []
    for title, company, description, category, location, job_type, smin, smax, poster_email in jobs:
        cur.execute(
            """INSERT INTO jobs
               (title, company, description, category, location, job_type, salary_min, salary_max, posted_by)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            (title, company, description, category, location, job_type, smin, smax, user_ids[poster_email]),
        )
        job_ids.append(cur.lastrowid)
    conn.commit()

    applications = [
        (job_ids[0], "michael@globalhire.com", "I've spent 5 years building React apps and would love to join NovaTech.", "Pending"),
        (job_ids[1], "michael@globalhire.com", "Flask and MySQL are my daily drivers — excited about this role.", "Reviewed"),
        (job_ids[2], "ananya@globalhire.com", "My portfolio focuses on fintech and B2B SaaS design systems.", "Accepted"),
        (job_ids[4], "ananya@globalhire.com", "I love helping customers succeed and have 2 years of CS experience.", "Pending"),
    ]
    for job_id, email, cover_letter, status in applications:
        cur.execute(
            """INSERT INTO applications (job_id, user_id, cover_letter, status)
               VALUES (%s, %s, %s, %s)""",
            (job_id, user_ids[email], cover_letter, status),
        )
    conn.commit()
    seed_org(cur, conn)


def seed_org(cur, conn):
    roles = [
        ("Hiring Manager", "Leads hiring decisions and job approvals"),
        ("Recruiter", "Sources and screens candidates"),
        ("HR Admin", "Manages company profile and team access"),
        ("Team Lead", "Reviews applicants for their department"),
        ("Interviewer", "Conducts technical or culture interviews"),
    ]
    cur.execute("SELECT COUNT(*) FROM team_roles")
    if cur.fetchone()[0] == 0:
        for name, desc in roles:
            cur.execute("INSERT INTO team_roles (name, description) VALUES (%s, %s)", (name, desc))
        conn.commit()

    companies = [
        ("NovaTech Solutions", "Technology", "San Francisco, USA", "https://novatech.example.com",
         "Global fintech company building hiring and payments tools."),
        ("BrightWorks Ltd.", "Consulting", "London, UK", "https://brightworks.example.com",
         "Talent consultancy helping companies hire across Europe and beyond."),
        ("GlobalHire Inc.", "HR Tech", "Jaipur, India", "https://globalhire.com",
         "The platform powering modern global hiring for teams everywhere."),
    ]
    cur.execute("SELECT COUNT(*) FROM companies")
    if cur.fetchone()[0] == 0:
        for name, industry, location, website, desc in companies:
            cur.execute(
                "INSERT INTO companies (name, industry, location, website, description) VALUES (%s,%s,%s,%s,%s)",
                (name, industry, location, website, desc),
            )
        conn.commit()

    cur.execute("SELECT COUNT(*) FROM company_members")
    if cur.fetchone()[0] == 0:
        cur.execute("SELECT id, email FROM users")
        users = {email: uid for uid, email in cur.fetchall()}
        cur.execute("SELECT id, name FROM companies")
        cos = {name: cid for cid, name in cur.fetchall()}
        cur.execute("SELECT id, name FROM team_roles")
        rmap = {name: rid for name, rid in cur.fetchall()}
        members = [
            (cos.get("NovaTech Solutions"), users.get("sarah@globalhire.com"), rmap.get("Hiring Manager")),
            (cos.get("NovaTech Solutions"), users.get("michael@globalhire.com"), rmap.get("Interviewer")),
            (cos.get("BrightWorks Ltd."), users.get("james@globalhire.com"), rmap.get("Recruiter")),
            (cos.get("BrightWorks Ltd."), users.get("ananya@globalhire.com"), rmap.get("Team Lead")),
            (cos.get("GlobalHire Inc."), users.get("admin@globalhire.com"), rmap.get("HR Admin")),
        ]
        for cid, uid, rid in members:
            if cid and uid and rid:
                cur.execute(
                    "INSERT INTO company_members (company_id, user_id, team_role_id) VALUES (%s,%s,%s)",
                    (cid, uid, rid),
                )
        conn.commit()


if __name__ == "__main__":
    main()
