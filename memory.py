"""
Memory — SQLite-backed conversation history and knowledge store.
Persists across sessions so the agent remembers past interactions.
"""
import sqlite3
import json
import os
from datetime import datetime


class Memory:
    def __init__(self, db_path="data/memory.db"):
        os.makedirs(os.path.dirname(db_path) or '.', exist_ok=True)
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT,
                messages TEXT DEFAULT '[]',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS knowledge (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic TEXT,
                content TEXT,
                source TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS experiments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                hypothesis TEXT,
                methodology TEXT,
                results TEXT,
                conclusion TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
        conn.close()

    # ── Conversation CRUD ──────────────────────────────────────────

    def create_conversation(self, title="New Conversation"):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.execute(
            "INSERT INTO conversations (title, messages) VALUES (?, ?)",
            (title, json.dumps([]))
        )
        conv_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return conv_id

    def add_message(self, conv_id, role, content):
        conn = sqlite3.connect(self.db_path)
        row = conn.execute(
            "SELECT messages FROM conversations WHERE id=?", (conv_id,)
        ).fetchone()
        if row:
            messages = json.loads(row[0])
            messages.append({
                "role": role,
                "content": content,
                "timestamp": datetime.now().isoformat()
            })
            conn.execute(
                "UPDATE conversations SET messages=?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
                (json.dumps(messages), conv_id)
            )
            conn.commit()
        conn.close()

    def get_conversation(self, conv_id):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT * FROM conversations WHERE id=?", (conv_id,)
        ).fetchone()
        conn.close()
        if row:
            data = dict(row)
            data['messages'] = json.loads(data['messages'])
            return data
        return None

    def get_all_conversations(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT id, title, created_at, updated_at "
            "FROM conversations ORDER BY updated_at DESC"
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def update_title(self, conv_id, title):
        conn = sqlite3.connect(self.db_path)
        conn.execute("UPDATE conversations SET title=? WHERE id=?", (title, conv_id))
        conn.commit()
        conn.close()

    def delete_conversation(self, conv_id):
        conn = sqlite3.connect(self.db_path)
        conn.execute("DELETE FROM conversations WHERE id=?", (conv_id,))
        conn.commit()
        conn.close()

    def get_recent_messages(self, conv_id, count=10):
        conv = self.get_conversation(conv_id)
        if conv and conv['messages']:
            return conv['messages'][-count:]
        return []

    # ── Knowledge Store ────────────────────────────────────────────

    def store_knowledge(self, topic, content, source=""):
        conn = sqlite3.connect(self.db_path)
        conn.execute(
            "INSERT INTO knowledge (topic, content, source) VALUES (?, ?, ?)",
            (topic, content, source)
        )
        conn.commit()
        conn.close()

    def search_knowledge(self, query):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT * FROM knowledge WHERE topic LIKE ? OR content LIKE ? "
            "ORDER BY created_at DESC LIMIT 10",
            (f"%{query}%", f"%{query}%")
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def get_all_knowledge(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT * FROM knowledge ORDER BY created_at DESC LIMIT 50"
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]
