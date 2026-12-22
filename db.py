import sqlite3

def initialize_db():
    with sqlite3.connect("deadlines.db") as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS email_results (
                email_id TEXT PRIMARY KEY,
                has_deadline INTEGER NOT NULL,
                title TEXT,
                description TEXT,
                due_date TEXT,
                due_time TEXT
            )
        """)

def is_processed(email_id):
    with sqlite3.connect("deadlines.db") as conn:
        result = conn.execute(
            "SELECT 1 FROM email_results WHERE email_id = ?",
            (email_id,)
        ).fetchone()

        return result is not None
    
def save_result(email_id, result):
    with sqlite3.connect("deadlines.db") as conn:
        conn.execute("""
            INSERT OR IGNORE INTO email_results
            (email_id, has_deadline, title, description, due_date, due_time)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            email_id,
            result["has_deadline"],
            result.get("title"),
            result.get("description"),
            result.get("due_date"),
            result.get("due_time")
        ))

def get_deadlines():
    with sqlite3.connect("deadlines.db") as conn:
        return conn.execute("""
            SELECT title, description, due_date, due_time
            FROM email_results
            WHERE has_deadline = 1
            ORDER BY due_date ASC, due_time ASC
        """).fetchall()