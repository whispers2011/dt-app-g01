"""Fachbegriff-Quiz Cloud: 5 Fragen zu den Begriffen des Nachmittags.

Leitplanken: Flask-Objekt heisst ``app``, ``/health`` liefert "ok",
Port 8080, APP_VERSION im Footer, Daten nur im Speicher.
"""

import os

from flask import Flask, render_template_string, request

app = Flask(__name__)

QUESTIONS = [
    {
        "frage": "Was ist ein Image?",
        "optionen": [
            "Eine laufende Instanz der App",
            "Ein fertig gepacktes Paket aus App und allem, was sie braucht",
            "Die Bauanleitung für den Container",
            "Ein Bild im GitHub-Repository",
        ],
        "richtig": 1,
        "erklaerung": "Das Image ist das «tiefgekühlte Fertiggericht»: App plus alle Abhängigkeiten, bereit zum Starten.",
    },
    {
        "frage": "Was beschreibt ein Dockerfile?",
        "optionen": [
            "Das Lager für Images in Azure",
            "Die Liste aller Tests",
            "Die Bauanleitung für das Image",
            "Die Einstellungen einer virtuellen Maschine",
        ],
        "richtig": 2,
        "erklaerung": "Das Dockerfile ist das «Rezept»: Schritt für Schritt, wie das Image gebaut wird.",
    },
    {
        "frage": "Worin unterscheidet sich ein Container von einer VM?",
        "optionen": [
            "Er bringt ein eigenes Gast-Betriebssystem mit",
            "Er teilt den Kernel des Hosts und startet in Sekunden",
            "Er braucht zwingend einen Hypervisor",
            "Er ist typischerweise mehrere Gigabytes gross",
        ],
        "richtig": 1,
        "erklaerung": "Container sind isolierte Prozesse, die den Kernel teilen: Megabytes statt Gigabytes, Sekunden statt Minuten.",
    },
    {
        "frage": "Wofür ist die Azure Container Registry (ACR) da?",
        "optionen": [
            "Sie führt die Tests aus",
            "Sie speichert die Versionsgeschichte des Codes",
            "Sie betreibt die App unter einer öffentlichen URL",
            "Sie ist das Lager für Images",
        ],
        "richtig": 3,
        "erklaerung": "Die Registry ist der «Tiefkühlschrank»: Dort liegen die Images, getaggt mit der Commit-ID.",
    },
    {
        "frage": "Was passiert, wenn in der Pipeline ein Test fehlschlägt?",
        "optionen": [
            "Die Pipeline stoppt und die alte Version läuft weiter",
            "Die neue Version wird trotzdem ausgerollt",
            "Die Container App wird gelöscht",
            "Azure korrigiert den Code automatisch",
        ],
        "richtig": 0,
        "erklaerung": "Das ist das Sicherheitsnetz: Ohne grüne Tests wird nichts gebaut und nichts ausgeliefert.",
    },
]

# Nur im Speicher: Bei jeder neuen Revision beginnt die Statistik wieder bei 0.
STATS = {"runden": 0, "punkte": 0}

LAYOUT = """<!doctype html>
<html lang="de">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Fachbegriff-Quiz Cloud</title>
  <link rel="icon" href="data:,">
  <style>
    :root { --gruen: #4a9038; --dunkel: #1e3a5f; --hell: #f2f7f0; --rot: #c62828; }
    * { box-sizing: border-box; }
    body { font-family: system-ui, -apple-system, "Segoe UI", sans-serif; margin: 0;
           background: #eef1ec; color: #262626; line-height: 1.5; }
    header { background: var(--gruen); color: #fff; padding: 1.5rem 1rem; text-align: center; }
    header h1 { margin: 0; font-size: 1.6rem; }
    header p { margin: .25rem 0 0; opacity: .9; }
    main { max-width: 720px; margin: 1.5rem auto; padding: 0 1rem; }
    .karte { background: #fff; border-radius: 8px; padding: 1.25rem; margin-bottom: 1rem;
             box-shadow: 0 1px 3px rgba(0,0,0,.08); }
    .karte h2 { margin: 0 0 .75rem; font-size: 1.05rem; color: var(--dunkel); }
    label { display: block; padding: .5rem .75rem; margin: .35rem 0; border: 1px solid #d6ddd3;
            border-radius: 6px; cursor: pointer; }
    label:hover { background: var(--hell); }
    input[type=radio] { margin-right: .5rem; accent-color: var(--gruen); }
    button, .knopf { background: var(--dunkel); color: #fff; border: 0; border-radius: 6px;
                     padding: .75rem 1.5rem; font-size: 1rem; cursor: pointer; text-decoration: none;
                     display: inline-block; }
    button:hover, .knopf:hover { opacity: .9; }
    .statistik { background: var(--hell); border-left: 4px solid var(--gruen); }
    .ergebnis { text-align: center; font-size: 1.3rem; }
    .ergebnis strong { font-size: 2.5rem; color: var(--gruen); display: block; }
    .richtig { border-left: 4px solid var(--gruen); }
    .falsch { border-left: 4px solid var(--rot); }
    .status { font-weight: 600; }
    .richtig .status { color: var(--gruen); }
    .falsch .status { color: var(--rot); }
    .erklaerung { color: #555; font-size: .95rem; margin: .5rem 0 0; }
    footer { text-align: center; color: #666; font-size: .8rem; padding: 1.5rem 1rem 2rem; }
  </style>
</head>
<body>
  <header>
    <h1>Fachbegriff-Quiz Cloud</h1>
    <p>5 Fragen zu Chat · Code · Container · Cloud</p>
  </header>
  <main>
    {{ inhalt | safe }}
  </main>
  <footer>Version {{ version }}</footer>
</body>
</html>"""

QUIZ = """
<div class="karte statistik">
  {% if stats.runden %}
    Bisher {{ stats.runden }} Runde(n) in dieser Revision, Durchschnitt
    {{ "%.1f" | format(stats.punkte / stats.runden) }} von {{ fragen | length }} Punkten.
  {% else %}
    Noch keine Runde in dieser Revision gespielt. Seid die Ersten!
  {% endif %}
</div>
<form method="post" action="/auswertung">
  {% for f in fragen %}{% set i = loop.index0 %}
  <div class="karte">
    <h2>{{ loop.index }}. {{ f.frage }}</h2>
    {% for o in f.optionen %}
    <label><input type="radio" name="q{{ i }}" value="{{ loop.index0 }}">{{ o }}</label>
    {% endfor %}
  </div>
  {% endfor %}
  <button type="submit">Auswerten</button>
</form>
"""

AUSWERTUNG = """
<div class="karte ergebnis">
  Ihr habt <strong>{{ punkte }} / {{ ergebnisse | length }}</strong> {{ kommentar }}
</div>
{% for e in ergebnisse %}
<div class="karte {{ 'richtig' if e.ok else 'falsch' }}">
  <h2>{{ loop.index }}. {{ e.frage }}</h2>
  <p class="status">{{ "Richtig" if e.ok else "Falsch" }}</p>
  {% if not e.ok %}<p>Eure Antwort: {{ e.gewaehlt }}</p>{% endif %}
  <p>Lösung: <b>{{ e.loesung }}</b></p>
  <p class="erklaerung">{{ e.erklaerung }}</p>
</div>
{% endfor %}
<a class="knopf" href="/">Nochmals spielen</a>
"""


def render(inhalt_template, **kwargs):
    inhalt = render_template_string(inhalt_template, **kwargs)
    return render_template_string(
        LAYOUT, inhalt=inhalt, version=os.environ.get("APP_VERSION", "lokal")
    )


def bewerte(antworten):
    """Vergleicht die Formular-Antworten mit den Lösungen."""
    ergebnisse = []
    for i, f in enumerate(QUESTIONS):
        wahl = antworten.get(f"q{i}", "")
        gewaehlt = (
            f["optionen"][int(wahl)]
            if wahl.isdigit() and int(wahl) < len(f["optionen"])
            else "keine Antwort"
        )
        ergebnisse.append(
            {
                "frage": f["frage"],
                "ok": wahl == str(f["richtig"]),
                "gewaehlt": gewaehlt,
                "loesung": f["optionen"][f["richtig"]],
                "erklaerung": f["erklaerung"],
            }
        )
    return ergebnisse


@app.get("/")
def index():
    return render(QUIZ, fragen=QUESTIONS, stats=STATS)


@app.post("/auswertung")
def auswertung():
    ergebnisse = bewerte(request.form)
    punkte = sum(e["ok"] for e in ergebnisse)
    STATS["runden"] += 1
    STATS["punkte"] += punkte
    if punkte == len(QUESTIONS):
        kommentar = "– perfekt, bereit für die Cloud!"
    elif punkte >= 3:
        kommentar = "– gut gemacht!"
    else:
        kommentar = "– schaut euch die Erklärungen an."
    return render(AUSWERTUNG, ergebnisse=ergebnisse, punkte=punkte, kommentar=kommentar)


@app.get("/health")
def health():
    return "ok"


if __name__ == "__main__":
    # Nur für lokale Tests; im Container startet gunicorn die App.
    app.run(host="0.0.0.0", port=8080)
