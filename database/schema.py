"""Table definitions for ContentFlow.

Keeping the SQL here, separate from the functions that use it,
means the database design can be read in one place.
"""

CREATE_USERS = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
"""

CREATE_BUSINESS_PROFILES = """
CREATE TABLE IF NOT EXISTS business_profiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    name TEXT NOT NULL,
    industry TEXT,
    description TEXT,
    audience TEXT,
    brand_voice TEXT,
    language TEXT,
    objective TEXT,
    cta TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id)
);
"""

CREATE_PROJECTS = """
CREATE TABLE IF NOT EXISTS projects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    business_id INTEGER,
    input_type TEXT NOT NULL,
    source_url TEXT,
    original_content TEXT NOT NULL,
    generated_content TEXT,
    status TEXT DEFAULT 'draft',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (business_id) REFERENCES business_profiles (id)
);
"""

ALL_TABLES = [CREATE_USERS, CREATE_BUSINESS_PROFILES, CREATE_PROJECTS]
