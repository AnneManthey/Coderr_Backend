"""German sample content for seed_demo, shown in the frontend.

Prices, days and revisions are listed for the basic, standard and
premium package. Each package has one feature more than the one below
it. Revisions of -1 mean unlimited.
"""

DEMO_OFFERS = [
    {
        "title": "Logo-Design",
        "description": "Ein Logo, das zu dir und deinem Angebot passt.",
        "features": ["Logo-Entwurf", "Visitenkarte", "Briefpapier"],
        "prices": (90, 180, 320),
        "days": (3, 5, 7),
        "revisions": (1, 3, -1),
    },
    {
        "title": "Textkorrektur",
        "description": "Ich prüfe deine Texte auf Fehler und Stil.",
        "features": ["Rechtschreibung", "Stil", "Gliederung"],
        "prices": (30, 60, 110),
        "days": (1, 2, 3),
        "revisions": (1, 2, 3),
    },
    {
        "title": "Landingpage",
        "description": "Eine Seite, die dein Angebot klar vorstellt.",
        "features": ["Responsives Design", "Kontaktformular", "Animationen"],
        "prices": (450, 800, 1400),
        "days": (7, 10, 14),
        "revisions": (1, 2, 4),
    },
    {
        "title": "Online-Shop",
        "description": "Ein kleiner Shop für deine Produkte.",
        "features": ["Produktseiten", "Warenkorb", "Newsletter"],
        "prices": (1200, 2200, 3800),
        "days": (14, 21, 30),
        "revisions": (1, 2, 3),
    },
    {
        "title": "Social-Media-Grafiken",
        "description": "Einheitliche Grafiken für deine Kanäle.",
        "features": ["Beiträge", "Stories", "Vorlagen"],
        "prices": (70, 130, 240),
        "days": (2, 4, 6),
        "revisions": (1, 2, 3),
    },
    {
        "title": "Produktfotografie",
        "description": "Fotos, auf denen deine Produkte gut aussehen.",
        "features": ["Freisteller", "Detailaufnahmen", "Szenenbilder"],
        "prices": (150, 280, 520),
        "days": (5, 7, 10),
        "revisions": (1, 2, 3),
    },
    {
        "title": "Erklärvideo",
        "description": "Ein kurzes Video, das deine Idee verständlich macht.",
        "features": ["Animation", "Sprecher", "Untertitel"],
        "prices": (400, 750, 1300),
        "days": (10, 14, 21),
        "revisions": (1, 2, 3),
    },
    {
        "title": "SEO-Check",
        "description": "Ich zeige dir, wie man deine Seite besser findet.",
        "features": ["Analyse", "Keyword-Liste", "Maßnahmenplan"],
        "prices": (80, 160, 300),
        "days": (1, 3, 5),
        "revisions": (1, 1, 2),
    },
]

DEMO_REVIEWS = [
    ("demo_customer", 5, "Schnell, freundlich und genau wie besprochen."),
    ("demo_lena", 4, "Gutes Ergebnis, eine kleine Rückfrage war nötig."),
    ("demo_tom", 5, "Ich komme gern wieder."),
    ("demo_mira", 3, "Solide Arbeit, die Lieferung kam etwas spät."),
]

DEMO_PROFILES = {
    "demo_business": {
        "location": "Leipzig",
        "description": "Design, Web und Text aus einer Hand.",
        "working_hours": "9 bis 17 Uhr",
    },
}

DEMO_LOGINS = ("demo_customer", "demo_business")


def demo_email(username: str) -> str:
    """Returns the e-mail address of a demo account."""
    return f"{username}@example.com"
