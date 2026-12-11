import re
from collections import Counter

KEYWORDS = {
    "Alimentation": ["carrefour", "auchan", "supermarche", "pain", "boulangerie", "courses", "epicerie"],
    "Restaurant": ["restaurant", "pizza", "burger", "cafe", "sushi", "snack"],
    "Transport": ["essence", "carburant", "taxi", "uber", "bus", "metro", "train", "parking"],
    "Logement": ["loyer", "electricite", "gaz", "eau", "internet"],
    "Santé": ["pharmacie", "medecin", "docteur", "dentiste"],
    "Loisirs": ["cinema", "netflix", "spotify", "sport", "voyage"],
    "Salaire": ["salaire", "paie"],
}


def normalize(text):
    return text.lower().translate(str.maketrans("àâçéèêëîïôûùü", "aaceeeeiioouu"))


class Categorizer:
    def __init__(self, db=None):
        self.db = db

    def suggest(self, description):
        words = re.findall(r"[a-z0-9]+", normalize(description))
        if not words:
            return None
        if self.db:  # 1) apprentissage : on regarde ce que l'utilisateur a déjà fait
            votes = Counter()
            for w in words:
                if len(w) < 3:
                    continue
                for r in self.db.conn.execute(
                        "SELECT category, COUNT(*) c FROM transactions WHERE lower(description) LIKE ? "
                        "GROUP BY category", (f"%{w}%",)):
                    votes[r["category"]] += r["c"]
            if votes and votes.most_common(1)[0][1] >= 2:
                return votes.most_common(1)[0][0]
        scores = Counter()  # 2) sinon, mots-clés
        for cat, kws in KEYWORDS.items():
            scores[cat] = sum(1 for k in kws if k in words)
        best = scores.most_common(1)[0]
        return best[0] if best[1] > 0 else None