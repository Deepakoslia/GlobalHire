-- GlobalHire database schema (v2)
-- Includes companies, team roles, and company members.

CREATE DATABASE IF NOT EXISTS globalhire_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE globalhire_db;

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

CREATE TABLE IF NOT EXISTS team_roles (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    name          VARCHAR(100)  NOT NULL UNIQUE,
    description   VARCHAR(255)  DEFAULT NULL,
    created_at    TIMESTAMP     DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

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
