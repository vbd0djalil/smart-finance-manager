from analytics import budget_status, detect_anomalies, forecast_next_month, month_summary
from categorizer import Categorizer
from database import Database


def ask_float(msg):
    while True:
        try:
            v = float(input(msg).replace(",", "."))
            if v > 0:
                return v
        except ValueError:
            pass
        print("Entrez un nombre positif.")


def add(db, cat, type_):
    amount = ask_float("Montant : ")
    desc = input("Description : ").strip()
    suggestion = cat.suggest(desc)
    category = input(f"Catégorie [{suggestion or 'Autre'}] : ").strip() or suggestion or "Autre"
    db.add_transaction(amount, type_, category, desc)
    print("✅ Enregistré.")


def show(db):
    month = input("Mois (AAAA-MM) : ").strip()
    s = month_summary(db, month)
    print(f"Revenus {s['revenus']:.2f} | Dépenses {s['depenses']:.2f} | "
          f"Solde {s['solde']:.2f} | Épargne {s['taux_epargne']:.1f}%")
    for c, v in db.category_totals(month):
        print(f"  {c:<15}{v:>10.2f}")
    for b in budget_status(db, month):
        print(f"  Budget {b['categorie']}: {b['pourcentage']:.0f}% {b['niveau']}")


def main():
    db = Database()
    cat = Categorizer(db)
    while True:
        print("\n1 Dépense | 2 Revenu | 3 Bilan | 4 Budget | 5 Prévisions | 0 Quitter")
        c = input("Choix : ").strip()
        if c == "1":
            add(db, cat, "depense")
        elif c == "2":
            add(db, cat, "revenu")
        elif c == "3":
            show(db)
        elif c == "4":
            db.set_budget(input("Catégorie : "), ask_float("Limite mensuelle : "))
        elif c == "5":
            f = forecast_next_month(db)
            print("Dépenses prévues le mois prochain :", "pas assez de données" if f is None else f"{f:.2f}")
            for a in detect_anomalies(db):
                print(f"  Dépense inhabituelle : {a['date']} {a['category']} {a['amount']:.2f}")
        elif c == "0":
            break


if __name__ == "__main__":
    main()