"""German sample content for seed_demo, shown in the frontend.

Prices, days and revisions are listed for the basic, standard and
premium package. Each package has one feature more than the one below
it. Revisions of -1 mean unlimited.
"""

DEMO_OFFERS = [
    {
        "title": "API-Anbindung",
        "description": (
            "Ich verbinde deine Web-App zuverlässig mit externen Diensten, "
            "zum Beispiel für Zahlungen, Karten oder Newsletter. Mit "
            "Erfahrung in REST-Schnittstellen sorge ich für sichere Abläufe "
            "und verständliche Fehlermeldungen."
        ),
        "features": ["Anbindung", "Fehlerbehandlung", "Dokumentation"],
        "prices": (90, 180, 320),
        "days": (3, 5, 7),
        "revisions": (1, 3, -1),
        "image": "offer-api.png",
    },
    {
        "title": "Code-Review",
        "description": (
            "Ich prüfe deinen Code gründlich auf Fehler, Lesbarkeit und "
            "Aufbau. Mit Erfahrung in Python und TypeScript zeige ich dir "
            "konkret, was du verbessern kannst und warum."
        ),
        "features": ["Fehlersuche", "Lesbarkeit", "Architektur"],
        "prices": (30, 60, 110),
        "days": (1, 2, 3),
        "revisions": (1, 2, 3),
        "image": "offer-python.png",
    },
    {
        "title": "Landingpage",
        "description": (
            "Ich entwickle eine moderne und schnelle Landingpage für dein "
            "Angebot. Mit Erfahrung in Angular und SCSS setze ich dein Design "
            "so um, dass es auf allen Geräten gut aussieht."
        ),
        "features": ["Responsives Design", "Kontaktformular", "Animationen"],
        "prices": (450, 800, 1400),
        "days": (7, 10, 14),
        "revisions": (1, 2, 4),
        "image": "offer-custom-website.png",
    },
    {
        "title": "Online-Shop",
        "description": (
            "Ich entwickle einen übersichtlichen und erweiterbaren "
            "Online-Shop für deine Produkte. Mit Erfahrung in Angular und "
            "Django achte ich auf kurze Ladezeiten und einen einfachen Weg "
            "bis zur Bestellung."
        ),
        "features": ["Produktseiten", "Warenkorb", "Newsletter"],
        "prices": (1200, 2200, 3800),
        "days": (14, 21, 30),
        "revisions": (1, 2, 3),
        "image": "offer-fullstack.png",
    },
    {
        "title": "Website-Pflege",
        "description": (
            "Ich halte deine Website aktuell, sicher und erreichbar. Mit "
            "Erfahrung in der Wartung von Web-Apps kümmere ich mich um "
            "Updates, Backups und kleine Korrekturen."
        ),
        "features": ["Updates", "Backups", "Monitoring"],
        "prices": (70, 130, 240),
        "days": (2, 4, 6),
        "revisions": (1, 2, 3),
        "image": "offer-expert.png",
    },
    {
        "title": "Python-Backend",
        "description": (
            "Ich entwickle robuste und skalierbare Backend-Lösungen für deine "
            "Web-App. Mit Erfahrung in Python und Django optimiere ich deine "
            "Server-Seite für maximale Leistung und Sicherheit."
        ),
        "features": ["Datenmodell", "REST-API", "Tests"],
        "prices": (350, 650, 1100),
        "days": (5, 7, 10),
        "revisions": (1, 2, 3),
        "image": "offer-python.png",
    },
    {
        "title": "Full-Stack-Webanwendung",
        "description": (
            "Ich entwickle Frontend und Backend deiner Web-App aus einer "
            "Hand. Mit Erfahrung in Angular und Django begleite ich dein "
            "Projekt von der ersten Idee bis zur fertigen Anwendung."
        ),
        "features": ["Oberfläche", "Schnittstelle", "Deployment"],
        "prices": (900, 1800, 3200),
        "days": (10, 14, 21),
        "revisions": (1, 2, 3),
        "image": "offer-webentwicklung.png",
    },
    {
        "title": "SEO-Check",
        "description": (
            "Ich untersuche, wie gut deine Website bei Suchmaschinen gefunden "
            "wird. Mit Erfahrung in Technik und Inhalten zeige ich dir, "
            "welche Änderungen am meisten bringen."
        ),
        "features": ["Analyse", "Keyword-Liste", "Maßnahmenplan"],
        "prices": (80, 160, 300),
        "days": (1, 3, 5),
        "revisions": (1, 1, 2),
        "image": "offer-expert.png",
    },
]

# Reviewer, stars, age in days and text.
DEMO_REVIEWS = [
    (
        "demo_customer",
        5,
        130,
        "Sehr zufrieden mit dem Ergebnis – kreatives Design, schnelle "
        "Umsetzung, jederzeit gerne wieder!",
    ),
    (
        "demo_lena",
        4,
        12,
        "Schnelle und professionelle Arbeit. Das Design ist modern und "
        "funktioniert perfekt auf allen Geräten!",
    ),
    (
        "demo_tom",
        4,
        45,
        "Tolle Zusammenarbeit! Das Frontend sieht super aus und ist "
        "komplett responsiv.",
    ),
    (
        "demo_mira",
        5,
        200,
        "Das Ergebnis war über meine Erwartungen hinaus, ich habe die "
        "Zusammenarbeit mit Alex wirklich genossen. Großartige Arbeit, "
        "und ein großes Problem ist gelöst.",
    ),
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
