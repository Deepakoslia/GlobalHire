"""
Add companies, team_roles, and company_members tables to an existing GlobalHire DB.
Run once from project root:

    python database/migrate_v2.py
"""

import os
import sys

import mysql.connector

BACKEND_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "backend")
sys.path.insert(0, os.path.abspath(BACKEND_DIR))

from config import Config  # noqa: E402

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

CREATE_MEMBERS = """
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

SEED_ROLES = [
    ("Hiring Manager", "Leads hiring decisions and job approvals"),
    ("Recruiter", "Sources and screens candidates"),
    ("HR Admin", "Manages company profile and team access"),
    ("Team Lead", "Reviews applicants for their department"),
    ("Interviewer", "Conducts technical or culture interviews"),
]

SEED_COMPANIES = [
    ("NovaTech Solutions", "Technology", "San Francisco, USA", "https://novatech.example.com",
     "Global fintech company building hiring and payments tools."),
    ("BrightWorks Ltd.", "Consulting", "London, UK", "https://brightworks.example.com",
     "Talent consultancy helping companies hire across Europe and beyond."),
    ("GlobalHire Inc.", "HR Tech", "Jaipur, India", "https://globalhire.com",
     "The platform powering modern global hiring for teams everywhere."),
]


def main():
    print("GlobalHire :: migrating to v2 (companies, roles, members)...")
    conn = mysql.connector.connect(
        host=Config.MYSQL_HOST,
        port=Config.MYSQL_PORT,
        user=Config.MYSQL_USER,
        password=Config.MYSQL_PASSWORD,
        database=Config.MYSQL_DB,
    )
    cur = conn.cursor()

    cur.execute(CREATE_COMPANIES)
    cur.execute(CREATE_TEAM_ROLES)
    cur.execute(CREATE_MEMBERS)
    conn.commit()
    print("  - Tables ready.")

    cur.execute("SELECT COUNT(*) FROM team_roles")
    (role_count,) = cur.fetchone()
    if role_count == 0:
        for name, desc in SEED_ROLES:
            cur.execute("INSERT INTO team_roles (name, description) VALUES (%s, %s)", (name, desc))
        conn.commit()
        print("  - Team roles seeded.")

    cur.execute("SELECT COUNT(*) FROM companies")
    (company_count,) = cur.fetchone()
    if company_count == 0:
        for name, industry, location, website, desc in SEED_COMPANIES:
            cur.execute(
                "INSERT INTO companies (name, industry, location, website, description) VALUES (%s,%s,%s,%s,%s)",
                (name, industry, location, website, desc),
            )
        conn.commit()
        print("  - Companies seeded.")

    cur.execute("SELECT COUNT(*) FROM company_members")
    (member_count,) = cur.fetchone()
    if member_count == 0:
        cur.execute("SELECT id, email FROM users")
        users = {email: uid for uid, email in cur.fetchall()}
        cur.execute("SELECT id, name FROM companies")
        companies = {name: cid for cid, name in cur.fetchall()}
        cur.execute("SELECT id, name FROM team_roles")
        roles = {name: rid for name, rid in cur.fetchall()}

        members = [
            (companies.get("NovaTech Solutions"), users.get("sarah@globalhire.com"), roles.get("Hiring Manager")),
            (companies.get("NovaTech Solutions"), users.get("michael@globalhire.com"), roles.get("Interviewer")),
            (companies.get("BrightWorks Ltd."), users.get("james@globalhire.com"), roles.get("Recruiter")),
            (companies.get("BrightWorks Ltd."), users.get("ananya@globalhire.com"), roles.get("Team Lead")),
            (companies.get("GlobalHire Inc."), users.get("admin@globalhire.com"), roles.get("HR Admin")),
        ]
        for company_id, user_id, role_id in members:
            if company_id and user_id and role_id:
                cur.execute(
                    "INSERT INTO company_members (company_id, user_id, team_role_id) VALUES (%s,%s,%s)",
                    (company_id, user_id, role_id),
                )
        conn.commit()
        print("  - Company members seeded.")

    cur.close()
    conn.close()
    print("Migration complete.\n")


if __name__ == "__main__":
    main()
