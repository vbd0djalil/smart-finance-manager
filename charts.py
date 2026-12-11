import matplotlib.pyplot as plt


def pie_expenses(db, month):
    data = db.category_totals(month)
    if not data:
        print("Aucune dépense ce mois-ci.")
        return
    labels, values = zip(*data)
    plt.pie(values, labels=labels, autopct="%1.1f%%")
    plt.title(f"Dépenses par catégorie - {month}")
    plt.savefig("depenses.png")
    plt.show()