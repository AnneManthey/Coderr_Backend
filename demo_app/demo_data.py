"""German sample content for seed_demo, shown in the frontend.

Prices, days and revisions are listed for the basic, standard and
premium package. Each package has one feature more than the one below
it. Revisions of -1 mean unlimited.
"""

DEMO_OFFERS = [
    {
        "title": "API-Anbindung",
        "description": "Ich verbinde deine App sauber mit externen Diensten.",
        "features": ["Anbindung", "Fehlerbehandlung", "Dokumentation"],
        "prices": (90, 180, 320),
        "days": (3, 5, 7),
        "revisions": (1, 3, -1),
        "image": "offer-api.png",
    },
    {
        "title": "Code-Review",
        "description": "Ich prüfe deinen Code auf Fehler und Lesbarkeit.",
        "features": ["Fehlersuche", "Lesbarkeit", "Architektur"],
        "prices": (30, 60, 110),
        "days": (1, 2, 3),
        "revisions": (1, 2, 3),
        "image": "offer-python.png",
    },
    {
        "title": "Landingpage",
        "description": "Eine Seite, die dein Angebot klar vorstellt.",
        "features": ["Responsives Design", "Kontaktformular", "Animationen"],
        "prices": (450, 800, 1400),
        "days": (7, 10, 14),
        "revisions": (1, 2, 4),
        "image": "offer-custom-website.png",
    },
    {
        "title": "Online-Shop",
        "description": "Ein kleiner Shop für deine Produkte.",
        "features": ["Produktseiten", "Warenkorb", "Newsletter"],
        "prices": (1200, 2200, 3800),
        "days": (14, 21, 30),
        "revisions": (1, 2, 3),
        "image": "offer-fullstack.png",
    },
    {
        "title": "Website-Pflege",
        "description": "Updates und Korrekturen für deine Website.",
        "features": ["Updates", "Backups", "Monitoring"],
        "prices": (70, 130, 240),
        "days": (2, 4, 6),
        "revisions": (1, 2, 3),
        "image": "offer-expert.png",
    },
    {
        "title": "Python-Backend",
        "description": "Ein Backend mit Django, passend zu deiner App.",
        "features": ["Datenmodell", "REST-API", "Tests"],
        "prices": (350, 650, 1100),
        "days": (5, 7, 10),
        "revisions": (1, 2, 3),
        "image": "offer-python.png",
    },
    {
        "title": "Full-Stack-Webanwendung",
        "description": (
            "Frontend und Backend deiner Anwendung "
            "aus einer Hand."
        ),
        "features": ["Oberfläche", "Schnittstelle", "Deployment"],
        "prices": (900, 1800, 3200),
        "days": (10, 14, 21),
        "revisions": (1, 2, 3),
        "image": "offer-webentwicklung.png",
    },
    {
        "title": "SEO-Check",
        "description": "Ich zeige dir, wie man deine Seite besser findet.",
        "features": ["Analyse", "Keyword-Liste", "Maßnahmenplan"],
        "prices": (80, 160, 300),
        "days": (1, 3, 5),
        "revisions": (1, 1, 2),
        "image": "offer-expert.png",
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
        "description": "Web-Entwicklung aus einer Hand.",
        "working_hours": "9 bis 17 Uhr",
    },
}

DEMO_PICTURES = {
    "demo_customer": "profile-kim.png",
    "demo_business": "profile-alex.png",
    "demo_lena": "profile-lena.png",
    "demo_tom": "profile-tom.png",
    "demo_mira": "profile-mira.png",
}

DEMO_LOGINS = ("demo_customer", "demo_business")


def demo_email(username: str) -> str:
    """Returns the e-mail address of a demo account."""
    return f"{username}@example.com"
