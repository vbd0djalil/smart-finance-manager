import sqlite3
from datetime import date


class Database:
    def __init__(self, path="finance.db"):
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                amount REAL NOT NULL CHECK(amount > 0),
                type TEXT NOT NULL CHECK(type IN ('revenu','depense')),
                category TEXT NOT NULL,
                description TEXT DEFAULT ''
            );
            CREATE TABLE IF NOT EXISTS budgets (
                category TEXT PRIMARY KEY,
                monthly_limit REAL NOT NULL CHECK(monthly_limit > 0)
            );
        """)
        self.conn.commit()

    def add_transaction(self, amount, type_, category, description="", date_=None):
        cur = self.conn.execute(
            "INSERT INTO transactions(date, amount, type, category, description) VALUES (?,?,?,?,?)",
            (date_ or date.today().isoformat(), amount, type_, category, description))
        self.conn.commit()
        return cur.lastrowid

    def delete_transaction(self, tid):
        cur = self.conn.execute("DELETE FROM transactions WHERE id=?", (tid,))
        self.conn.commit()
        return cur.rowcount > 0

    def get_transactions(self, month=None, type_=None):
        sql, params = "SELECT * FROM transactions WHERE 1=1", []
        if month:
            sql += " AND substr(date,1,7)=?"
            params.append(month)
        if type_:
            sql += " AND type=?"
            params.append(type_)
        return self.conn.execute(sql + " ORDER BY date DESC, id DESC", params).fetchall()

    def category_totals(self, month, type_="depense"):
        rows = self.conn.execute(
            "SELECT category, SUM(amount) t FROM transactions "
            "WHERE substr(date,1,7)=? AND type=? GROUP BY category ORDER BY t DESC", (month, type_))
        return [(r["category"], r["t"]) for r in rows]

    def monthly_totals(self):
        rows = self.conn.execute(
            "SELECT substr(date,1,7) m, type, SUM(amount) t FROM transactions GROUP BY m, type ORDER BY m")
        return [(r["m"], r["type"], r["t"]) for r in rows]

    def set_budget(self, category, limit_):
        self.conn.execute(
            "INSERT INTO budgets(category, monthly_limit) VALUES (?,?) "
            "ON CONFLICT(category) DO UPDATE SET monthly_limit=excluded.monthly_limit", (category, limit_))
        self.conn.commit()

    def get_budgets(self):
        return {r["category"]: r["monthly_limit"] for r in self.conn.execute("SELECT * FROM budgets")}