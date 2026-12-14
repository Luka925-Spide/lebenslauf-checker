"""Lebenslauf aus .docx, .pdf oder .txt in eine einheitliche Form bringen."""

from dataclasses import dataclass, field
from pathlib import Path

AUFZAEHLUNG = ("•", "-", "*", "–", "▪", "◦", "")


@dataclass
class Zeile:
    text: str
    stichpunkt: bool = False


@dataclass
class Dokument:
    zeilen: list[Zeile] = field(default_factory=list)
    seiten: int | None = None  # None = unbekannt (bei .docx und .txt)

    @property
    def text(self) -> str:
        return "\n".join(z.text for z in self.zeilen)

    @property
    def woerter(self) -> int:
        return len(self.text.split())


def _zeile_aus_text(roh: str) -> Zeile | None:
    text = roh.strip()
    if not text:
        return None
    if text[0] in AUFZAEHLUNG and len(text) > 1 and text[1] == " ":
        return Zeile(text[1:].strip(), stichpunkt=True)
    return Zeile(" ".join(text.split("\t")).strip())


def aus_text(text: str) -> Dokument:
    return Dokument([z for z in map(_zeile_aus_text, text.splitlines()) if z])


def aus_docx(pfad: Path) -> Dokument:
    from docx import Document  # erst hier laden, damit .txt auch ohne python-docx geht

    dok = Document(str(pfad))
    zeilen = []
    for absatz in dok.paragraphs:
        p_pr = absatz._p.pPr
        hat_nummerierung = p_pr is not None and p_pr.numPr is not None
        listen_stil = "list" in (absatz.style.name or "").lower()
        for teil in absatz.text.split("\n"):  # weiche Zeilenumbrüche
            zeile = _zeile_aus_text(teil)
            if zeile:
                zeile.stichpunkt = zeile.stichpunkt or hat_nummerierung or listen_stil
                zeilen.append(zeile)
    return Dokument(zeilen)


def aus_pdf(pfad: Path) -> Dokument:
    from pypdf import PdfReader

    leser = PdfReader(str(pfad))
    text = "\n".join(seite.extract_text() or "" for seite in leser.pages)
    dok = aus_text(text)
    dok.seiten = len(leser.pages)
    return dok


def lade(pfad: str | Path) -> Dokument:
    pfad = Path(pfad)
    endung = pfad.suffix.lower()
    if endung == ".docx":
        return aus_docx(pfad)
    if endung == ".pdf":
        return aus_pdf(pfad)
    if endung in (".txt", ".md"):
        return aus_text(pfad.read_text(encoding="utf-8"))
    raise ValueError(f"Dateityp {endung} wird nicht unterstützt (.docx, .pdf, .txt)")
