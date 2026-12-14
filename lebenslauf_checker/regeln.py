"""Die Prüfregeln. Jede Regel bekommt das Dokument und gibt Befunde zurück.

Stufen:
- "ok":       passt
- "hinweis":  kleine Verbesserung möglich
- "warnung":  sollte man unbedingt ändern
"""

import re
from dataclasses import dataclass

from .einlesen import Dokument

ABSCHNITTE = [
    "schulbildung", "bildung", "ausbildung", "studium", "berufserfahrung", "praxiserfahrung",
    "praktika", "praktische erfahrung", "projekte", "eigene projekte", "engagement", "ehrenamt",
    "kenntnisse", "kenntnisse und interessen", "fähigkeiten", "sprachen", "interessen",
    "education", "experience", "work experience", "projects", "skills",
]
PRAXIS = ("berufserfahrung", "praxiserfahrung", "praktika", "praktische erfahrung", "experience", "work experience")

FLOSKELN = ["teamfähig", "teamfähigkeit", "belastbar", "belastbarkeit", "motiviert", "flexibel",
            "flexibilität", "zuverlässig", "zuverlässigkeit", "verlässlichkeit", "kommunikationsstark",
            "organisationstalent", "hochmotiviert", "engagiert"]
ALLGEMEINE_HOBBYS = ["lesen", "reisen", "musik hören", "freunde treffen", "kochen", "sport", "fitness", "filme"]
EMAIL_TABU = ["sexy", "cool", "boss", "killer", "baby", "gangsta", "xxx", "420", "hot", "crazy", "king", "queen"]

# Datumsformate, die in Lebensläufen vorkommen
FORMATE = {
    "MM/JJJJ": re.compile(r"\b(0[1-9]|1[0-2])/(19|20)\d{2}\b"),
    "MM.JJJJ": re.compile(r"\b(0[1-9]|1[0-2])\.(19|20)\d{2}\b"),
    "Monat JJJJ": re.compile(r"\b(Jan|Feb|Mär|Apr|Mai|Jun|Jul|Aug|Sep|Okt|Nov|Dez)[a-zä]*\.? (19|20)\d{2}\b"),
    "TT.MM.JJJJ": re.compile(r"\b\d{1,2}\.\d{1,2}\.(19|20)\d{2}\b"),
}
MONAT_JAHR = re.compile(r"\b(0[1-9]|1[0-2])[/.]((?:19|20)\d{2})\b")
NUR_JAHR = re.compile(r"\b((?:19|20)\d{2})\b")


@dataclass
class Befund:
    stufe: str
    regel: str
    text: str


def _abschnitt_name(zeile: str) -> str | None:
    name = zeile.strip().rstrip(":").lower()
    return name if name in ABSCHNITTE else None


def abschnitte(dok: Dokument) -> dict[str, list]:
    """Teilt die Zeilen nach Überschriften wie "Schulbildung" auf."""
    teile, aktuell = {}, None
    for zeile in dok.zeilen:
        name = None if zeile.stichpunkt else _abschnitt_name(zeile.text)
        if name:
            aktuell = name
            teile[aktuell] = []
        elif aktuell:
            teile[aktuell].append(zeile)
    return teile


def erstes_datum(text: str) -> tuple[int, int] | None:
    """(Jahr, Monat) des ersten Datums in einer Zeile, oder None."""
    treffer = MONAT_JAHR.search(text)
    if treffer:
        return int(treffer.group(2)), int(treffer.group(1))
    treffer = NUR_JAHR.search(text)
    return (int(treffer.group(1)), 1) if treffer else None


# ---------------------------------------------------------------- Regeln

def kontakt(dok: Dokument) -> list[Befund]:
    befunde = []
    mail = re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", dok.text)
    if not mail:
        befunde.append(Befund("warnung", "Kontakt", "Keine E-Mail-Adresse gefunden"))
    else:
        lokal = mail.group().split("@")[0].lower()
        tabu = [w for w in EMAIL_TABU if w in lokal]
        if tabu:
            befunde.append(Befund("warnung", "Kontakt",
                                  f"E-Mail wirkt unseriös ({', '.join(tabu)}). Besser vorname.nachname@..."))
        else:
            befunde.append(Befund("ok", "Kontakt", f"E-Mail vorhanden: {mail.group()}"))
    if not re.search(r"(\+\d{2}|\b0\d{2,4})[\d /-]{6,}", dok.text):
        befunde.append(Befund("warnung", "Kontakt", "Keine Telefonnummer gefunden"))
    return befunde


def laenge(dok: Dokument) -> list[Befund]:
    if dok.seiten is not None:
        if dok.seiten == 1:
            return [Befund("ok", "Länge", "Genau eine Seite")]
        stufe = "warnung" if dok.seiten > 2 else "hinweis"
        return [Befund(stufe, "Länge", f"{dok.seiten} Seiten. Für Schüler und Berufseinsteiger reicht eine Seite.")]
    if dok.woerter > 650:
        return [Befund("hinweis", "Länge",
                       f"{dok.woerter} Wörter, wahrscheinlich mehr als eine Seite (geschätzt, als PDF genauer)")]
    return [Befund("ok", "Länge", f"{dok.woerter} Wörter, passt vermutlich auf eine Seite")]


def datumsformat(dok: Dokument) -> list[Befund]:
    gefunden = {name: muster.findall(dok.text) for name, muster in FORMATE.items()}
    benutzt = [name for name, treffer in gefunden.items() if treffer]
    if len(benutzt) > 1:
        return [Befund("warnung", "Datumsformat",
                       f"Gemischte Datumsformate: {', '.join(benutzt)}. Überall gleich schreiben, z. B. MM/JJJJ.")]
    if benutzt:
        return [Befund("ok", "Datumsformat", f"Einheitlich {benutzt[0]}")]
    return [Befund("hinweis", "Datumsformat", "Keine Monatsangaben gefunden. Besser MM/JJJJ angeben.")]


def chronologie(dok: Dokument) -> list[Befund]:
    befunde = []
    for name, zeilen in abschnitte(dok).items():
        if name.startswith(("kenntnisse", "fähigkeiten", "sprachen", "interessen", "skills")):
            continue
        daten = []
        for zeile in zeilen:
            if zeile.stichpunkt:
                continue
            datum = (9999, 12) if re.search(r"\bseit\b|\bheute\b", zeile.text, re.I) else erstes_datum(zeile.text)
            if datum:
                daten.append((datum, zeile.text))
        for (neuer, _), (aelter, text) in zip(daten, daten[1:]):
            if aelter > neuer:
                befunde.append(Befund("warnung", "Reihenfolge",
                                      f'"{name.title()}": "{text[:60]}" steht zu weit unten. Neuestes zuerst!'))
                break
    return befunde or [Befund("ok", "Reihenfolge", "Umgekehrt chronologisch (Neuestes oben)")]


def stichpunkte_pro_station(dok: Dokument) -> list[Befund]:
    befunde = []
    for name, zeilen in abschnitte(dok).items():
        if name not in PRAXIS:
            continue
        station, anzahl = None, 0
        for zeile in zeilen + [None]:  # None = Ende des Abschnitts
            ist_station = zeile is not None and not zeile.stichpunkt and erstes_datum(zeile.text)
            if zeile is None or ist_station:
                if station and anzahl == 0:
                    befunde.append(Befund("warnung", "Stichpunkte", f'Keine Stichpunkte bei "{station[:50]}"'))
                elif station and anzahl == 1:
                    befunde.append(Befund("hinweis", "Stichpunkte", f'Nur ein Stichpunkt bei "{station[:50]}"'))
                if zeile is not None:
                    station, anzahl = zeile.text, 0
            elif zeile.stichpunkt:
                anzahl += 1
    return befunde or [Befund("ok", "Stichpunkte", "Jede Station hat Stichpunkte")]


def floskeln(dok: Dokument) -> list[Befund]:
    gefunden = sorted({f for f in FLOSKELN if re.search(rf"\b{f}\b", dok.text, re.I)})
    if gefunden:
        return [Befund("hinweis", "Floskeln",
                       f"Eigenschaften statt Taten: {', '.join(gefunden)}. Zeig lieber, was du gemacht hast.")]
    return [Befund("ok", "Floskeln", "Keine leeren Floskeln")]


def zahlen(dok: Dokument) -> list[Befund]:
    punkte = [z.text for z in dok.zeilen if z.stichpunkt]
    if len(punkte) < 5:
        return []
    mit_zahl = sum(bool(re.search(r"\d", p)) for p in punkte)
    anteil = 100 * mit_zahl / len(punkte)
    if anteil < 20:
        return [Befund("hinweis", "Zahlen", f"Nur {mit_zahl} von {len(punkte)} Stichpunkten haben Zahlen. "
                                           "Zahlen (Teamgröße, Kunden, Prozent) machen Leistung greifbar.")]
    return [Befund("ok", "Zahlen", f"{mit_zahl} von {len(punkte)} Stichpunkten enthalten Zahlen")]


def form(dok: Dokument) -> list[Befund]:
    befunde = []
    klein = [z.text for z in dok.zeilen if z.stichpunkt and z.text[0].islower()]
    if klein:
        befunde.append(Befund("hinweis", "Form", f'{len(klein)} Stichpunkt(e) fangen klein an, z. B. "{klein[0][:40]}"'))
    # Nur in Stichpunkten zählen: in Kopfzeilen sind Abstände oft gewollt (Spalten)
    punkte = "\n".join(z.text for z in dok.zeilen if z.stichpunkt)
    doppelt = len(re.findall(r"\S  +\S", punkte))
    if doppelt:
        befunde.append(Befund("hinweis", "Form", f"{doppelt} doppelte(s) Leerzeichen in Stichpunkten"))
    vor_zeichen = len(re.findall(r"\w [,.;:!?](\s|$)", dok.text))
    if vor_zeichen:
        befunde.append(Befund("hinweis", "Form", f"{vor_zeichen} Leerzeichen vor Satzzeichen"))
    return befunde or [Befund("ok", "Form", "Keine Formfehler gefunden")]


def noten(dok: Dokument) -> list[Befund]:
    hat_abschluss = re.search(r"abitur|abschluss|fachhochschulreife|bachelor|master", dok.text, re.I)
    hat_note = re.search(r"\b[1-4][,.]\d\b|\bnote\b|\b(mathematik|englisch|deutsch|informatik)\w* [1-4]\b",
                         dok.text, re.I)
    if hat_abschluss and not hat_note:
        return [Befund("hinweis", "Noten",
                       "Keine Note gefunden. Gute Noten angeben, sonst denkt der Leser, sie sind schlecht.")]
    return []


def interessen(dok: Dokument) -> list[Befund]:
    for name, zeilen in abschnitte(dok).items():
        for zeile in zeilen:
            if not zeile.text.lower().startswith(("interessen", "hobbys")) and "interessen" not in name:
                continue
            ohne_klammern = re.sub(r"\([^)]*\)", "", zeile.text.lower())
            allgemein = [h for h in ALLGEMEINE_HOBBYS if re.search(rf"\b{h}\b", ohne_klammern)
                         and not re.search(rf"\b{h}\w*\s*\(", zeile.text.lower())]
            if allgemein:
                return [Befund("hinweis", "Interessen",
                               f"Zu allgemein: {', '.join(allgemein)}. Konkret werden: Niveau, Verein, seit wann.")]
    return []


ALLE_REGELN = [kontakt, laenge, datumsformat, chronologie, stichpunkte_pro_station,
               floskeln, zahlen, form, noten, interessen]


def pruefe(dok: Dokument) -> list[Befund]:
    return [befund for regel in ALLE_REGELN for befund in regel(dok)]


def punktzahl(befunde: list[Befund]) -> int:
    abzug = sum(10 if b.stufe == "warnung" else 4 if b.stufe == "hinweis" else 0 for b in befunde)
    return max(0, 100 - abzug)
