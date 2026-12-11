from flask import Flask, jsonify, render_template, request

from analytics import budget_status, forecast_next_month, month_summary
from categorizer import Categorizer
from database import Database

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.get("/api/summary")
def summary():
    db, month = Database(), request.args.get("month", "")
    return jsonify(summary=month_summary(db, month), categories=db.category_totals(month),
                   budgets=budget_status(db, month), forecast=forecast_next_month(db))


@app.get("/api/transactions")
def transactions():
    db = Database()
    return jsonify([dict(t) for t in db.get_transactions(request.args.get("month"))])


@app.post("/api/transactions")
def add_transaction():
    db, d = Database(), request.get_json()
    try:
        amount = float(d["amount"])
        if amount <= 0 or d["type"] not in ("revenu", "depense"):
            raise ValueError
    except (KeyError, ValueError, TypeError):
        return jsonify(error="Données invalides"), 400
    category = d.get("category") or Categorizer(db).suggest(d.get("description", "")) or "Autre"
    return jsonify(id=db.add_transaction(amount, d["type"], category, d.get("description", ""))), 201


@app.delete("/api/transactions/<int:tid>")
def delete_transaction(tid):
    return jsonify(ok=Database().delete_transaction(tid))


@app.post("/api/budgets")
def set_budget():
    d = request.get_json()
    try:
        limit_ = float(d["limit"])
        if limit_ <= 0 or not d["category"].strip():
            raise ValueError
    except (KeyError, ValueError, TypeError, AttributeError):
        return jsonify(error="Données invalides"), 400
    Database().set_budget(d["category"].strip(), limit_)
    return jsonify(ok=True), 201


if __name__ == "__main__":
    app.run(debug=True)