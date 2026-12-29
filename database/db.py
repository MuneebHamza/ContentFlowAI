"""Database access for ContentFlow AI (SQLite).

Every other module talks to the database only through these
functions, so SQL never leaks into the UI code.
"""
import json
import sqlite3

import config
from database.schema import ALL_TABLES


def get_connection() -> sqlite3.Connection:
    """Open a connection where rows behave like dictionaries."""
    conn = sqlite3.connect(config.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create tables if needed. Safe on every start; also migrates old DBs."""
    with get_connection() as conn:
        for statement in ALL_TABLES:
            conn.execute(statement)
        cols = [r[1] for r in conn.execute("PRAGMA table_info(business_profiles)")]
        if "user_id" not in cols:
            conn.execute("ALTER TABLE business_profiles ADD COLUMN user_id INTEGER")


# ---------- Users ----------

def create_user(email: str, password_hash: str) -> int:
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO users (email, password_hash) VALUES (?, ?)",
            (email, password_hash))
        return cur.lastrowid


def get_user_by_email(email: str) -> dict | None:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    return dict(row) if row else None


def generations_today(user_id: int) -> int:
    """How many projects this user created today (UTC date)."""
    with get_connection() as conn:
        return conn.execute(
            "SELECT COUNT(*) FROM projects p JOIN business_profiles b "
            "ON p.business_id = b.id WHERE b.user_id = ? "
            "AND date(p.created_at) = date('now')", (user_id,)).fetchone()[0]


# ---------- Business profile ----------

def save_business_profile(profile: dict, user_id: int) -> int:
    """Insert a new profile, or update it if it already has an id. Returns the id."""
    fields = ["name", "industry", "description", "audience",
              "brand_voice", "language", "objective", "cta"]
    values = [profile.get(f, "") for f in fields]
    with get_connection() as conn:
        if profile.get("id"):
            assignments = ", ".join(f"{f} = ?" for f in fields)
            conn.execute(
                f"UPDATE business_profiles SET {assignments}, "
                "updated_at = CURRENT_TIMESTAMP WHERE id = ? AND user_id = ?",
                values + [profile["id"], user_id],
            )
            return profile["id"]
        placeholders = ", ".join("?" for _ in fields)
        cursor = conn.execute(
            f"INSERT INTO business_profiles (user_id, {', '.join(fields)}) "
            f"VALUES (?, {placeholders})",
            [user_id] + values,
        )
        return cursor.lastrowid


def get_business_profile(profile_id: int | None, user_id: int) -> dict | None:
    """One of this user's profiles by id, or their most recent one."""
    with get_connection() as conn:
        if profile_id:
            row = conn.execute(
                "SELECT * FROM business_profiles WHERE id = ? AND user_id = ?",
                (profile_id, user_id)).fetchone()
        else:
            row = conn.execute(
                "SELECT * FROM business_profiles WHERE user_id = ? "
                "ORDER BY updated_at DESC LIMIT 1", (user_id,)).fetchone()
    return dict(row) if row else None


def get_business_profiles(user_id: int) -> list[dict]:
    """This user's business profiles, newest first."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM business_profiles WHERE user_id = ? "
            "ORDER BY updated_at DESC", (user_id,)).fetchall()
    return [dict(row) for row in rows]


# ---------- Projects ----------

def save_project(business_id, input_type, original_content,
                 generated_content=None, source_url=None, status="draft") -> int:
    """Save one content project. Generated content is stored as JSON text."""
    generated_json = json.dumps(generated_content) if generated_content else None
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO projects (business_id, input_type, source_url, "
            "original_content, generated_content, status) VALUES (?, ?, ?, ?, ?, ?)",
            (business_id, input_type, source_url, original_content, generated_json, status),
        )
        return cursor.lastrowid


def update_project(project_id: int, user_id: int, generated_content=None, status=None) -> None:
    """Update a project's generated content and/or approval status."""
    with get_connection() as conn:
        if generated_content is not None:
            conn.execute(
                "UPDATE projects SET generated_content = ?, "
                "updated_at = CURRENT_TIMESTAMP WHERE id = ? AND business_id IN "
                "(SELECT id FROM business_profiles WHERE user_id = ?)",
                (json.dumps(generated_content), project_id, user_id),
            )
        if status is not None:
            conn.execute(
                "UPDATE projects SET status = ?, updated_at = CURRENT_TIMESTAMP "
                "WHERE id = ? AND business_id IN "
                "(SELECT id FROM business_profiles WHERE user_id = ?)",
                (status, project_id, user_id),
            )


def get_projects(user_id: int) -> list[dict]:
    """This user's projects, newest first."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT p.* FROM projects p JOIN business_profiles b "
            "ON p.business_id = b.id WHERE b.user_id = ? "
            "ORDER BY p.created_at DESC", (user_id,)).fetchall()
    projects = []
    for row in rows:
        project = dict(row)
        if project["generated_content"]:
            project["generated_content"] = json.loads(project["generated_content"])
        projects.append(project)
    return projects


def get_project(project_id: int, user_id: int) -> dict | None:
    """One of this user's projects by id, or None."""
    with get_connection() as conn:
        row = conn.execute(
            "SELECT p.* FROM projects p JOIN business_profiles b "
            "ON p.business_id = b.id WHERE p.id = ? AND b.user_id = ?",
            (project_id, user_id)).fetchone()
    if not row:
        return None
    project = dict(row)
    if project["generated_content"]:
        project["generated_content"] = json.loads(project["generated_content"])
    return project


def delete_project(project_id: int, user_id: int) -> None:
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM projects WHERE id = ? AND business_id IN "
            "(SELECT id FROM business_profiles WHERE user_id = ?)",
            (project_id, user_id))


def dashboard_counts(user_id: int) -> dict:
    """Numbers for this user's dashboard cards."""
    with get_connection() as conn:
        total = conn.execute(
            "SELECT COUNT(*) FROM projects p JOIN business_profiles b "
            "ON p.business_id = b.id WHERE b.user_id = ?", (user_id,)).fetchone()[0]
        rows = conn.execute(
            "SELECT p.generated_content FROM projects p JOIN business_profiles b "
            "ON p.business_id = b.id WHERE b.user_id = ? "
            "AND p.generated_content IS NOT NULL", (user_id,)).fetchall()
    captions = linkedin = carousels = 0
    for (raw,) in rows:
        data = json.loads(raw)
        captions += len(data.get("instagram_captions", []))
        linkedin += 1 if data.get("linkedin_post") else 0
        carousels += 1 if data.get("carousel") else 0
    return {"projects": total, "captions": captions,
            "linkedin": linkedin, "carousels": carousels}
