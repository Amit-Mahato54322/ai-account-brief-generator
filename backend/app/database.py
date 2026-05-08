import sqlite3
from pathlib import Path
from typing import Any


DATABASE_PATH = Path(__file__).resolve().parents[1] / "account_briefs.sqlite3"


def get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db() -> None:
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company_name TEXT NOT NULL,
                website TEXT,
                product_area TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS briefs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                account_id INTEGER,
                raw_notes TEXT NOT NULL,
                company_summary TEXT,
                pain_points TEXT,
                discovery_questions TEXT,
                product_angle TEXT,
                follow_up_email TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(account_id) REFERENCES accounts(id)
            )
            """
        )
        connection.commit()


def create_account(company_name: str, website: str | None, product_area: str | None) -> int:
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO accounts (company_name, website, product_area)
            VALUES (?, ?, ?)
            """,
            (company_name, website, product_area),
        )
        connection.commit()
        return int(cursor.lastrowid)


def create_brief(
    account_id: int,
    raw_notes: str,
    generated_sections: dict[str, str],
) -> dict[str, Any]:
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO briefs (
                account_id,
                raw_notes,
                company_summary,
                pain_points,
                discovery_questions,
                product_angle,
                follow_up_email
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                account_id,
                raw_notes,
                generated_sections.get("company_summary", ""),
                generated_sections.get("pain_points", ""),
                generated_sections.get("discovery_questions", ""),
                generated_sections.get("product_angle", ""),
                generated_sections.get("follow_up_email", ""),
            ),
        )
        connection.commit()
        return get_brief_by_id(int(cursor.lastrowid)) or {}


def get_all_briefs() -> list[dict[str, Any]]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT
                briefs.id,
                briefs.account_id,
                accounts.company_name,
                accounts.website,
                accounts.product_area,
                briefs.raw_notes,
                briefs.company_summary,
                briefs.pain_points,
                briefs.discovery_questions,
                briefs.product_angle,
                briefs.follow_up_email,
                briefs.created_at
            FROM briefs
            JOIN accounts ON accounts.id = briefs.account_id
            ORDER BY briefs.created_at DESC, briefs.id DESC
            """
        ).fetchall()
        return [_row_to_brief(row) for row in rows]


def get_brief_by_id(brief_id: int) -> dict[str, Any] | None:
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT
                briefs.id,
                briefs.account_id,
                accounts.company_name,
                accounts.website,
                accounts.product_area,
                briefs.raw_notes,
                briefs.company_summary,
                briefs.pain_points,
                briefs.discovery_questions,
                briefs.product_angle,
                briefs.follow_up_email,
                briefs.created_at
            FROM briefs
            JOIN accounts ON accounts.id = briefs.account_id
            WHERE briefs.id = ?
            """,
            (brief_id,),
        ).fetchone()
        return _row_to_brief(row) if row else None


def _row_to_brief(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "id": row["id"],
        "account_id": row["account_id"],
        "company_name": row["company_name"],
        "website": row["website"],
        "product_area": row["product_area"],
        "raw_notes": row["raw_notes"],
        "generated_sections": {
            "company_summary": row["company_summary"] or "",
            "pain_points": row["pain_points"] or "",
            "discovery_questions": row["discovery_questions"] or "",
            "product_angle": row["product_angle"] or "",
            "follow_up_email": row["follow_up_email"] or "",
        },
        "created_at": row["created_at"],
    }
