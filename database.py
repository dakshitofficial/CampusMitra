
import sqlite3
from pathlib import Path
from datetime import datetime

DB_NAME = Path(__file__).parent / "campus.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


def create_table():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_name TEXT DEFAULT '',
            roll_number TEXT DEFAULT '',
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            category TEXT NOT NULL,
            location TEXT NOT NULL,
            priority TEXT DEFAULT 'Medium',
            status TEXT DEFAULT 'Pending',
            stars_awarded INTEGER DEFAULT 0,
            created_at TEXT NOT NULL,
            image_path TEXT DEFAULT ''
        )
    """)

    cursor.execute("PRAGMA table_info(complaints)")
    existing_columns = [row[1] for row in cursor.fetchall()]

    new_columns = {
        "student_name": "TEXT DEFAULT ''",
        "roll_number": "TEXT DEFAULT ''",
        "stars_awarded": "INTEGER DEFAULT 0",
        "image_path": "TEXT DEFAULT ''"
    }

    for column, definition in new_columns.items():
        if column not in existing_columns:
            cursor.execute(
                f"ALTER TABLE complaints ADD COLUMN {column} {definition}"
            )

    conn.commit()
    conn.close()


def add_complaint(student_name, roll_number, title,
                  description, category, location, priority,
                  image_path=""):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO complaints
        (student_name, roll_number, title, description,
         category, location, priority, status,
         created_at, image_path)
        VALUES (?, ?, ?, ?, ?, ?, ?, 'Pending', ?, ?)
    """, (
        student_name,
        roll_number,
        title,
        description,
        category,
        location,
        priority,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        image_path
    ))

    complaint_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return complaint_id


def get_complaints():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, student_name, roll_number, title,
               description, category, location, priority,
               status, stars_awarded, created_at, image_path
        FROM complaints
        ORDER BY id DESC
    """)

    rows = cursor.fetchall()
    conn.close()

    return rows


def update_complaint_status(complaint_id, status):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE complaints
        SET status = ?,
            stars_awarded = CASE
                WHEN ? = 'Resolved' AND stars_awarded = 0
                THEN 5
                ELSE stars_awarded
            END
        WHERE id = ?
    """, (status, status, complaint_id))

    conn.commit()
    conn.close()


def update_complaint_priority(complaint_id, priority):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE complaints
        SET priority = ?
        WHERE id = ?
    """, (priority, complaint_id))

    conn.commit()
    conn.close()


def delete_complaint(complaint_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM complaints WHERE id = ?",
        (complaint_id,)
    )

    conn.commit()
    conn.close()


def get_student_stars(roll_number):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COALESCE(SUM(stars_awarded), 0)
        FROM complaints
        WHERE roll_number = ?
    """, (roll_number,))

    stars = cursor.fetchone()[0]
    conn.close()

    return stars


def get_leaderboard():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT student_name, roll_number,
               SUM(stars_awarded) AS total_stars
        FROM complaints
        GROUP BY roll_number, student_name
        HAVING SUM(stars_awarded) > 0
        ORDER BY total_stars DESC
    """)

    rows = cursor.fetchall()
    conn.close()

    return rows
