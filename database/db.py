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
    """Create the tables if they do not exist yet. Safe to call on every start."""
    with get_connection() as conn:
        for statement in ALL_TABLES:
            conn.execute(statement)


# ---------- Business profile ----------

def save_business_profile(profile: dict) -> int:
    """Insert a new profile, or update it if it already has an id. Returns the id."""
    fields = ["name", "industry", "description", "audience",
              "brand_voice", "language", "objective", "cta"]
    values = [profile.get(f, "") for f in fields]
    with get_connection() as conn:
        if profile.get("id"):
            assignments = ", ".join(f"{f} = ?" for f in fields)
            conn.execute(
                f"UPDATE business_profiles SET {assignments}, "
                "updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                values + [profile["id"]],
            )
            return profile["id"]
        placeholders = ", ".join("?" for _ in fields)
        cursor = conn.execute(
            f"INSERT INTO business_profiles ({', '.join(fields)}) VALUES ({placeholders})",
            values,
        )
        return cursor.lastrowid


def get_business_profile(profile_id: int | None = None) -> dict | None:
    """One profile by id, or the most recently saved one."""
    with get_connection() as conn:
        if profile_id:
            row = conn.execute(
                "SELECT * FROM business_profiles WHERE id = ?", (profile_id,)
            ).fetchone()
        else:
            row = conn.execute(
                "SELECT * FROM business_profiles ORDER BY updated_at DESC LIMIT 1"
            ).fetchone()
    return dict(row) if row else None


def get_business_profiles() -> list[dict]:
    """All saved business profiles, newest first."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM business_profiles ORDER BY updated_at DESC"
        ).fetchall()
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


def update_project(project_id: int, generated_content=None, status=None) -> None:
    """Update a project's generated content and/or approval status."""
    with get_connection() as conn:
        if generated_content is not None:
            conn.execute(
                "UPDATE projects SET generated_content = ?, "
                "updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (json.dumps(generated_content), project_id),
            )
        if status is not None:
            conn.execute(
                "UPDATE projects SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (status, project_id),
            )


def get_projects() -> list[dict]:
    """All projects, newest first, with generated content parsed back to a dict."""
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM projects ORDER BY created_at DESC").fetchall()
    projects = []
    for row in rows:
        project = dict(row)
        if project["generated_content"]:
            project["generated_content"] = json.loads(project["generated_content"])
        projects.append(project)
    return projects


def get_project(project_id: int) -> dict | None:
    """One project by id, or None."""
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()
    if not row:
        return None
    project = dict(row)
    if project["generated_content"]:
        project["generated_content"] = json.loads(project["generated_content"])
    return project


def delete_project(project_id: int) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM projects WHERE id = ?", (project_id,))


def dashboard_counts() -> dict:
    """Numbers for the dashboard cards."""
    with get_connection() as conn:
        total = conn.execute("SELECT COUNT(*) FROM projects").fetchone()[0]
        rows = conn.execute(
            "SELECT generated_content FROM projects WHERE generated_content IS NOT NULL"
        ).fetchall()
    captions = linkedin = carousels = 0
    for (raw,) in rows:
        data = json.loads(raw)
        captions += len(data.get("instagram_captions", []))
        linkedin += 1 if data.get("linkedin_post") else 0
        carousels += 1 if data.get("carousel") else 0
    return {"projects": total, "captions": captions,
            "linkedin": linkedin, "carousels": carousels}
