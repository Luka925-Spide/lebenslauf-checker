"""Startpunkt: python -m lebenslauf_checker <datei>

Prüft einen Lebenslauf (.docx, .pdf oder .txt) und gibt eine Liste mit
Verbesserungen und eine Punktzahl von 0 bis 100 aus.
"""

import argparse
import sys

from .einlesen import lade
from .regeln import pruefe, punktzahl

SYMBOL = {"ok": "[OK]  ", "hinweis": "[TIPP]", "warnung": "[!!]  "}
REIHENFOLGE = {"warnung": 0, "hinweis": 1, "ok": 2}


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Lebenslauf-Checker")
    p.add_argument("datei", help="Lebenslauf als .docx, .pdf oder .txt")
    p.add_argument("--nur-probleme", action="store_true", help="OK-Punkte ausblenden")
    a = p.parse_args(argv)

    try:
        dok = lade(a.datei)
    except (ValueError, FileNotFoundError) as fehler:
        print(f"Fehler: {fehler}", file=sys.stderr)
        return 2

    befunde = sorted(pruefe(dok), key=lambda b: REIHENFOLGE[b.stufe])
    print(f"Lebenslauf-Check: {a.datei}\n")
    for b in befunde:
        if a.nur_probleme and b.stufe == "ok":
            continue
        print(f"{SYMBOL[b.stufe]} {b.regel:<13} {b.text}")

    punkte = punktzahl(befunde)
    print(f"\nPunktzahl: {punkte}/100")
    return 0 if punkte >= 70 else 1


if __name__ == "__main__":
    sys.exit(main())
