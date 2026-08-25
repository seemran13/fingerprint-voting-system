-- Fingerprint Voting System — MySQL schema
-- Note: the app also creates these tables automatically via SQLAlchemy
-- on startup (see app/main.py). This file is provided for reference and
-- for anyone who wants to provision the DB by hand before first run.

CREATE DATABASE IF NOT EXISTS fingerprint_voting CHARACTER SET utf8mb4;
USE fingerprint_voting;

CREATE TABLE IF NOT EXISTS elections (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS candidates (
    id INT AUTO_INCREMENT PRIMARY KEY,
    election_id INT NOT NULL,
    name VARCHAR(255) NOT NULL,
    party VARCHAR(255) DEFAULT '',
    symbol VARCHAR(255) DEFAULT '',
    photo_path VARCHAR(512) DEFAULT '',
    vote_count INT DEFAULT 0,
    FOREIGN KEY (election_id) REFERENCES elections(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS voters (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(255) NOT NULL,
    voter_id_number VARCHAR(100) NOT NULL UNIQUE,
    age INT,
    gender VARCHAR(20),
    fingerprint_path VARCHAR(512) NOT NULL,
    fingerprint_template LONGTEXT NOT NULL,
    registered_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS votes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    election_id INT NOT NULL,
    voter_id INT NOT NULL,
    candidate_id INT NOT NULL,
    cast_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    match_score FLOAT DEFAULT 0,
    FOREIGN KEY (election_id) REFERENCES elections(id),
    FOREIGN KEY (voter_id) REFERENCES voters(id),
    FOREIGN KEY (candidate_id) REFERENCES candidates(id),
    UNIQUE KEY unique_vote_per_election (voter_id, election_id)
);

CREATE TABLE IF NOT EXISTS audit_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    event_type VARCHAR(100) NOT NULL,
    detail TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
