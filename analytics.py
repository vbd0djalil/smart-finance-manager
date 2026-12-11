import calendar
import statistics
from collections import defaultdict
from datetime import date


def month_summary(db, month):
    income = sum(t["amount"] for t in db.get_transactions(month, "revenu"))
    expense = sum(t["amount"] for t in db.get_transactions(month, "depense"))
    return {"revenus": income, "depenses": expense, "solde": income - expense,
            "taux_epargne": (income - expense) / income * 100 if income else 0.0}


def budget_status(db, month):
    spent = dict(db.category_totals(month))
    out = []
    for cat, limit_ in db.get_budgets().items():
        pct = spent.get(cat, 0) / limit_ * 100
        level = "OK" if pct < 80 else "ATTENTION" if pct < 100 else "DEPASSE"
        out.append({"categorie": cat, "depense": spent.get(cat, 0), "limite": limit_,
                    "pourcentage": pct, "niveau": level})
    return sorted(out, key=lambda b: -b["pourcentage"])


def forecast_next_month(db):
    """Régression linéaire simple sur les dépenses mensuelles."""
    totals = defaultdict(float)
    for m, t, v in db.monthly_totals():
        if t == "depense":
            totals[m] += v
    ys = [totals[m] for m in sorted(totals)]
    if not ys:
        return None
    if len(ys) < 3:
        return statistics.mean(ys)
    xs = list(range(len(ys)))
    mx, my = statistics.mean(xs), statistics.mean(ys)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return max(0.0, my - slope * mx + slope * len(ys))


def detect_anomalies(db, threshold=2.0):
    """Dépense inhabituelle = montant > moyenne + 2 écarts-types de sa catégorie."""
    by_cat = defaultdict(list)
    for t in db.get_transactions(type_="depense"):
        by_cat[t["category"]].append(t)
    found = []
    for cat, txs in by_cat.items():
        if len(txs) < 5:
            continue
        amounts = [t["amount"] for t in txs]
        mean, sd = statistics.mean(amounts), statistics.pstdev(amounts)
        found += [t for t in txs if sd and (t["amount"] - mean) / sd > threshold]
    return found