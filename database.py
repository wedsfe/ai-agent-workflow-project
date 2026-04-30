import sqlite3
import json
from datetime import datetime
from config import DATABASE_PATH


def init_db():
    conn = sqlite3.connect(DATABASE_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS agent_runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task TEXT NOT NULL,
            business_context TEXT,
            result TEXT NOT NULL,
            tokens_estimated INTEGER NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def save_run(task: str, business_context: str, result: dict, tokens_estimated: int):
    conn = sqlite3.connect(DATABASE_PATH)
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO agent_runs (task, business_context, result, tokens_estimated, created_at)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            task,
            business_context,
            json.dumps(result, ensure_ascii=False),
            tokens_estimated,
            datetime.now().isoformat(timespec="seconds"),
        ),
    )
    conn.commit()
    conn.close()


def list_runs(limit: int = 20):
    conn = sqlite3.connect(DATABASE_PATH)
    cur = conn.cursor()
    cur.execute("""
        SELECT id, task, business_context, result, tokens_estimated, created_at
        FROM agent_runs
        ORDER BY id DESC
        LIMIT ?
    """, (limit,))
    rows = cur.fetchall()
    conn.close()
    return [
        {
            "id": row[0],
            "task": row[1],
            "business_context": row[2],
            "result": json.loads(row[3]),
            "tokens_estimated": row[4],
            "created_at": row[5],
        }
        for row in rows
    ]


def get_stats():
    conn = sqlite3.connect(DATABASE_PATH)
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*), COALESCE(SUM(tokens_estimated), 0) FROM agent_runs")
    total_runs, total_tokens = cur.fetchone()
    conn.close()
    return {
        "total_runs": total_runs,
        "estimated_total_tokens": total_tokens,
        "estimated_monthly_tokens_if_300_runs_per_day": 300 * 30 * 2500,
    }
