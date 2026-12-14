# Lebenslauf-Checker

Prüft einen Lebenslauf (.docx, .pdf oder .txt) auf typische Fehler, die Recruiter sofort sehen, und gibt eine Liste mit Verbesserungen und eine Punktzahl von 0 bis 100 aus.

## Beispiel

```bash
python -m lebenslauf_checker beispiele/lebenslauf_schwach.txt
```

```
[!!]   Kontakt       E-Mail wirkt unseriös (king). Besser vorname.nachname@...
[!!]   Datumsformat  Gemischte Datumsformate: MM/JJJJ, MM.JJJJ. Überall gleich schreiben, z. B. MM/JJJJ.
[!!]   Reihenfolge   "Schulbildung": "Mustergymnasium  2023 bis heute" steht zu weit unten. Neuestes zuerst!
[!!]   Stichpunkte   Keine Stichpunkte bei "Supermarkt Muster  Aushilfe  Sommer 2022"
[TIPP] Floskeln      Eigenschaften statt Taten: belastbar, teamfähig. Zeig lieber, was du gemacht hast.
[TIPP] Interessen    Zu allgemein: lesen, reisen, freunde treffen. Konkret werden: Niveau, Verein, seit wann.
...
Punktzahl: 26/100
```

Die Beispiel-Lebensläufe in `beispiele/` sind erfunden.

## Was geprüft wird

| Regel | Prüft |
|---|---|
| Kontakt | E-Mail und Telefonnummer vorhanden, E-Mail-Adresse seriös |
| Länge | Eine Seite (bei PDF genau, sonst über die Wortzahl geschätzt) |
| Datumsformat | Überall dasselbe Format, z. B. MM/JJJJ |
| Reihenfolge | In jedem Abschnitt das Neueste zuerst |
| Stichpunkte | Jede Station in der Praxiserfahrung hat Stichpunkte |
| Floskeln | Eigenschaften wie "teamfähig" statt konkreter Tätigkeiten |
| Zahlen | Genug Stichpunkte mit Zahlen (Teamgröße, Kunden, Prozent) |
| Form | Kleinschreibung am Anfang, doppelte Leerzeichen, Leerzeichen vor Satzzeichen |
| Noten | Abschluss ohne Note |
| Interessen | Zu allgemeine Hobbys ohne Details |

Abschnitte werden über Überschriften wie "Schulbildung", "Praxiserfahrung" oder "Projekte" erkannt.

## Benutzung

```bash
pip install -r requirements.txt
python -m lebenslauf_checker mein_lebenslauf.pdf
python -m lebenslauf_checker mein_lebenslauf.docx --nur-probleme
```

Der Rückgabewert ist 0 ab 70 Punkten, sonst 1. So kann man den Check auch in Skripten nutzen.

## Grenzen

Der Checker arbeitet mit festen Regeln und Mustern, nicht mit KI. Er versteht keine Inhalte und ersetzt keinen Menschen, der den Lebenslauf liest. Ungewöhnliche Layouts, zum Beispiel mehrere Spalten im PDF, können zu falschen Treffern führen.

## Tests

```bash
python -m pytest
```

## Aufbau

```
lebenslauf_checker/
  einlesen.py   .docx, .pdf und .txt einlesen, Stichpunkte erkennen
  regeln.py     alle Prüfregeln und die Punktzahl
  __main__.py   Kommandozeile
beispiele/      ein schwacher und ein guter Beispiel-Lebenslauf (erfunden)
tests/          16 automatische Tests
```

## Entwicklung

Entwickelt von Luka Neumann als eigenes Lernprojekt. Bei der Umsetzung hat mich KI (Claude) unterstützt, die ich auch zum Programmierenlernen nutze.
