import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT.parent / "data"
OUT = DATA / "processed"

# Baris kop, nomor halaman, nomor salinan, dan kata penyambung antarhalaman.
NOISE = [
    r"^S\s*K\s*No.*$",
    r"^PRES\S*$",
    r"^R\s?E\s?P\s?\S*B\s?L\s?I\s?\S*.*(IND|INIB)\S*$",
    r"^[-–]\s*\d+\s*[-–]$",
    r"^.{0,60}(\.\s?\.\s?\.)$",
    r"^SALINAN$",
]


def join_spaced_letters(line: str) -> str:
    return re.sub(
        r"(?<!\S)(?:[A-Za-z,.] ){3,}[A-Za-z,.](?!\S)",
        lambda m: m.group(0).replace(" ", ""),
        line,
    )


def clean(text: str) -> str:
    lines = []
    for line in text.splitlines():
        line = re.sub(r"\s+", " ", join_spaced_letters(line)).strip()
        if line and not any(re.match(p, line) for p in NOISE):
            lines.append(line)
    return "\n".join(lines)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for pdf in sorted(DATA.glob("*.pdf")):
        pages = [clean(p.extract_text() or "") for p in PdfReader(pdf).pages]
        out = OUT / f"{pdf.stem}.txt"
        out.write_text(
            "\n".join(f"=== hal {i} ===\n{t}" for i, t in enumerate(pages, 1)),
            encoding="utf-8",
        )
        print(out.name, len(pages), "halaman")


if __name__ == "__main__":
    main()
