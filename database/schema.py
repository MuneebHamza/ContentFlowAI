"""Table definitions for ContentFlow AI.

Keeping the SQL here, separate from the functions that use it,
means the database design can be read in one place.
"""

CREATE_BUSINESS_PROFILES = """
CREATE TABLE IF NOT EXISTS business_profiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    industry TEXT,
    description TEXT,
    audience TEXT,
    brand_voice TEXT,
    language TEXT,
    objective TEXT,
    cta TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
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

ALL_TABLES = [CREATE_BUSINESS_PROFILES, CREATE_PROJECTS]
