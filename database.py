"""Data storage and smart matching for the Lost and Found system."""
import sqlite3
from datetime import date
from difflib import SequenceMatcher


class Database:
    def __init__(self, path="lost_found.db"):
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row
        with self.conn:
            self.conn.execute("""CREATE TABLE IF NOT EXISTS items(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT NOT NULL, name TEXT NOT NULL, category TEXT NOT NULL,
                location TEXT NOT NULL, description TEXT, contact TEXT NOT NULL,
                date TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'Open')""")

    def add(self, type_, name, category, location, description, contact):
        with self.conn:
            cur = self.conn.execute(
                "INSERT INTO items(type,name,category,location,description,contact,date) "
                "VALUES(?,?,?,?,?,?,?)",
                (type_, name, category, location, description, contact,
                 date.today().isoformat()))
        return cur.lastrowid

    def search(self, keyword=""):
        like = f"%{keyword}%"
        return self.conn.execute(
            "SELECT * FROM items WHERE name LIKE ? OR category LIKE ? "
            "OR location LIKE ? OR description LIKE ? ORDER BY id DESC",
            (like,) * 4).fetchall()

    def get(self, item_id):
        return self.conn.execute("SELECT * FROM items WHERE id=?", (item_id,)).fetchone()

    def mark_returned(self, item_id):
        with self.conn:
            self.conn.execute("UPDATE items SET status='Returned' WHERE id=?", (item_id,))

    def delete(self, item_id):
        with self.conn:
            self.conn.execute("DELETE FROM items WHERE id=?", (item_id,))

    def matches(self, item_id):
        """Return (score, item) pairs from the opposite list, best first."""
        item = self.get(item_id)
        if item is None or item["status"] != "Open":
            return []
        other = "Found" if item["type"] == "Lost" else "Lost"
        rows = self.conn.execute(
            "SELECT * FROM items WHERE type=? AND status='Open' AND category=?",
            (other, item["category"])).fetchall()

        def similar(a, b):
            return SequenceMatcher(None, (a or "").lower(), (b or "").lower()).ratio()

        scored = []
        for row in rows:
            score = round(100 * (0.5 * similar(item["name"], row["name"])
                                 + 0.3 * similar(item["location"], row["location"])
                                 + 0.2 * similar(item["description"], row["description"])))
            if score >= 40:
                scored.append((score, row))
        return sorted(scored, key=lambda pair: pair[0], reverse=True)
