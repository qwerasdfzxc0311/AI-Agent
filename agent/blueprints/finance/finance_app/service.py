from .db import connect

class FinanceService:
    def __init__(self, path="finance.db"):
        self.path = path

    def add_account(self, name):
        name = name.strip()
        if not name:
            return "hisob nomi bo'sh"
        with connect(self.path) as conn:
            try:
                conn.execute("INSERT INTO accounts(name) VALUES (?)", (name,))
            except Exception:
                return "hisob allaqachon bor: " + name
        return "hisob qo'shildi: " + name

    def add_tx(self, account, amount, category, note=""):
        try:
            amount = int(str(amount).replace(" ", ""))
        except ValueError:
            return "summa butun son bo'lsin"
        with connect(self.path) as conn:
            row = conn.execute("SELECT id FROM accounts WHERE name = ?", (account,)).fetchone()
            if row is None:
                return "hisob topilmadi: " + account
            conn.execute(
                "INSERT INTO txs(account_id, amount, category, note) VALUES (?,?,?,?)",
                (row["id"], amount, category, note),
            )
        kind = "kirim" if amount >= 0 else "chiqim"
        return kind + " yozildi: " + str(amount)

    def accounts_text(self):
        with connect(self.path) as conn:
            rows = conn.execute(
                """
                SELECT a.name, COALESCE(SUM(t.amount), 0) AS balance
                FROM accounts a
                LEFT JOIN txs t ON t.account_id = a.id
                GROUP BY a.id
                ORDER BY a.name
                """
            ).fetchall()
        if not rows:
            return "hisob yo'q"
        return "\n".join(r["name"] + ": " + str(r["balance"]) for r in rows)

    def txs_text(self):
        with connect(self.path) as conn:
            rows = conn.execute(
                """
                SELECT t.id, a.name, t.amount, t.category, t.note
                FROM txs t JOIN accounts a ON a.id = t.account_id
                ORDER BY t.id DESC LIMIT 30
                """
            ).fetchall()
        if not rows:
            return "tranzaksiya yo'q"
        lines = []
        for r in rows:
            lines.append(str(r["id"]) + " " + r["name"] + " " + str(r["amount"]) + " " + r["category"] + " " + (r["note"] or ""))
        return "\n".join(lines)

    def report_text(self):
        with connect(self.path) as conn:
            rows = conn.execute(
                "SELECT category, SUM(amount) AS total FROM txs GROUP BY category ORDER BY total"
            ).fetchall()
            total = conn.execute("SELECT COALESCE(SUM(amount), 0) AS s FROM txs").fetchone()["s"]
        lines = ["Jami: " + str(total), "Kategoriyalar:"]
        if not rows:
            lines.append("(bo'sh)")
        for r in rows:
            lines.append(r["category"] + ": " + str(r["total"]))
        lines.append("")
        lines.append(self.accounts_text())
        return "\n".join(lines)
