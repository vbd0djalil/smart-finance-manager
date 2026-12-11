import csv


def export_csv(db, path):
    rows = db.get_transactions()
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["date", "type", "montant", "categorie", "description"])
        for t in rows:
            w.writerow([t["date"], t["type"], t["amount"], t["category"], t["description"]])
    return len(rows)


def import_csv(db, path):
    ok = bad = 0
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            try:
                db.add_transaction(float(r["montant"]), r["type"], r["categorie"] or "Autre",
                                   r["description"], r["date"])
                ok += 1
            except Exception:
                bad += 1
    return ok, bad