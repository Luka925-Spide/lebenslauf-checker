from pathlib import Path

import pytest

from lebenslauf_checker.__main__ import main
from lebenslauf_checker.einlesen import aus_text, lade
from lebenslauf_checker.regeln import (chronologie, datumsformat, floskeln, form, interessen,
                                       kontakt, noten, pruefe, punktzahl, stichpunkte_pro_station)

BEISPIELE = Path(__file__).parent.parent / "beispiele"


def stufen(befunde):
    return [b.stufe for b in befunde]


def test_stichpunkte_werden_erkannt():
    dok = aus_text("Überschrift\n• erster Punkt\n- zweiter Punkt\nnormale Zeile")
    assert [z.stichpunkt for z in dok.zeilen] == [False, True, True, False]


def test_kontakt_unserioese_mail():
    befunde = kontakt(aus_text("partyking99@example.com | 0151 2345678"))
    assert "warnung" in stufen(befunde)


def test_kontakt_ok():
    befunde = kontakt(aus_text("erika.beispiel@example.com | +49 151 23456789"))
    assert stufen(befunde) == ["ok"]


def test_gemischte_datumsformate():
    assert stufen(datumsformat(aus_text("09/2020 bis 07/2021\n03.2023 bis 04.2023"))) == ["warnung"]


def test_einheitliches_datumsformat():
    assert stufen(datumsformat(aus_text("09/2020 bis 07/2021\n03/2023 bis 04/2023"))) == ["ok"]


def test_falsche_reihenfolge():
    text = "Praxiserfahrung\nFirma A  03/2020 bis 04/2020\nFirma B  seit 09/2026"
    befunde = chronologie(aus_text(text))
    assert stufen(befunde) == ["warnung"]


def test_richtige_reihenfolge():
    text = "Praxiserfahrung\nFirma B  seit 09/2026\nFirma A  03/2020 bis 04/2020"
    assert stufen(chronologie(aus_text(text))) == ["ok"]


def test_station_ohne_stichpunkte():
    text = "Praxiserfahrung\nFirma A  03/2024\n• Punkt 1\n• Punkt 2\nFirma B  03/2023\nKenntnisse"
    befunde = stichpunkte_pro_station(aus_text(text))
    assert len(befunde) == 1 and "Firma B" in befunde[0].text


def test_floskeln():
    assert stufen(floskeln(aus_text("• teamfähig und belastbar"))) == ["hinweis"]


def test_form():
    befunde = form(aus_text("• hab Regale  eingeräumt ."))
    assert len(befunde) == 3


def test_noten_fehlen():
    assert stufen(noten(aus_text("Abitur 2026"))) == ["hinweis"]
    assert noten(aus_text("Abitur, Note 1,7")) == []


def test_allgemeine_hobbys():
    assert stufen(interessen(aus_text("Interessen\nLesen, Reisen"))) == ["hinweis"]
    assert interessen(aus_text("Interessen\nVolleyball (Verein, seit 2017)")) == []


def test_beispiel_schwach_bekommt_wenig_punkte():
    befunde = pruefe(lade(BEISPIELE / "lebenslauf_schwach.txt"))
    assert punktzahl(befunde) < 60


def test_beispiel_gut_bekommt_viele_punkte():
    befunde = pruefe(lade(BEISPIELE / "lebenslauf_gut.txt"))
    assert punktzahl(befunde) >= 90, [b for b in befunde if b.stufe != "ok"]


def test_docx(tmp_path):
    docx = pytest.importorskip("docx")
    dok = docx.Document()
    dok.add_paragraph("Praxiserfahrung")
    dok.add_paragraph("Firma A\tseit 09/2026")
    dok.add_paragraph("Kunden beraten", style="List Bullet")
    pfad = tmp_path / "cv.docx"
    dok.save(pfad)
    zeilen = lade(pfad).zeilen
    assert zeilen[2].stichpunkt and not zeilen[1].stichpunkt


def test_unbekannter_dateityp(tmp_path, capsys):
    (tmp_path / "cv.odt").write_text("x")
    assert main([str(tmp_path / "cv.odt")]) == 2
