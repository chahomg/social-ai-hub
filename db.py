import sqlite3
from datetime import datetime

DB_NAME = "social_ai.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS missions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    goal TEXT,
                    strategy_json TEXT,
                    status TEXT DEFAULT 'active',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )""")
    c.execute("""CREATE TABLE IF NOT EXISTS intel_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    mission_id INTEGER,
                    platform TEXT,
                    post_content TEXT,
                    ai_reply_draft TEXT,
                    collected_comments TEXT,
                    is_sent INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )""")
    conn.commit()
    conn.close()

def save_mission(goal, strategy_json):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("UPDATE missions SET status = 'archived' WHERE status = 'active'")
    c.execute("INSERT INTO missions (goal, strategy_json, status) VALUES (?, ?, 'active')", (goal, strategy_json))
    mission_id = c.lastrowid
    conn.commit()
    conn.close()
    return mission_id

def get_active_mission():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT id, goal, strategy_json, created_at FROM missions WHERE status = 'active' ORDER BY id DESC LIMIT 1")
    row = c.fetchone()
    conn.close()
    return row

def add_intel_log(mission_id, platform, post_content, ai_reply_draft, collected_comments=""):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""INSERT INTO intel_logs (mission_id, platform, post_content, ai_reply_draft, collected_comments)
                 VALUES (?, ?, ?, ?, ?)""", (mission_id, platform, post_content, ai_reply_draft, collected_comments))
    conn.commit()
    conn.close()

def get_intel_logs(mission_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT id, platform, post_content, ai_reply_draft, collected_comments, is_sent, created_at FROM intel_logs WHERE mission_id = ? ORDER BY id DESC", (mission_id,))
    rows = c.fetchall()
    conn.close()
    return rows
