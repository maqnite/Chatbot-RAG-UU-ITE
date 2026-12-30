import json
import re
from collections import Counter
from pathlib import Path

SRC = Path(__file__).resolve().parent
PROCESSED = SRC.parent.parent / "data" / "processed"

# Pasal II UU 1/2024. None berarti seluruh pasal.
BERAKHIR_KUHP = {
    "27": ["1"], "27A": None, "28": ["2", "3"], "36": None,
    "45": ["1", "2", "4", "5", "6", "7"], "45A": ["2", "3"],
}


def parse_2008() -> dict:
    text = (PROCESSED / "UU_11_2008_ITE.txt").read_text(encoding="utf-8")
    text = re.sub(r"^=== hal \d+ ===\n", "", text, flags=re.M)
    body = text[: re.search(r"^PENJELASAN", text, flags=re.M).start()]
    body = body[: re.search(r"^(?:Agar setiap|Disahkan di Jakarta)", body, flags=re.M).start()]
    parts = re.split(r"^Pasal (\d+)$", body, flags=re.M)
    pasal = {}
    for nomor, isi in zip(parts[1::2], parts[2::2]):
        # buang judul BAB / Bagian yang menempel di akhir pasal
        isi = re.split(r"^(?:BAB [IVXL]+|Bagian (?:K\w+))\b.*$", isi, flags=re.M)[0]
        pasal[nomor] = isi.strip()
    return pasal


def parse_amandemen(nama: str) -> dict:
    text = (SRC / "amandemen" / nama).read_text(encoding="utf-8")
    parts = re.split(r"^## Pasal (\w+)$", text, flags=re.M)
    return {n: isi.strip() for n, isi in zip(parts[1::2], parts[2::2])}


def split_ayat(isi: str) -> dict:
    """{'1': teks, ...}; pasal tanpa ayat memakai kunci ''."""
    parts = re.split(r"^\(\s*(\d+[a-d]?)\s*\)\s*", isi, flags=re.M)
    if len(parts) == 1:
        return {"": isi}
    return {a: t.strip() for a, t in zip(parts[1::2], parts[2::2])}


# Sisa salah potong kata yang tidak tertangkap aturan otomatis.
PERBAIKAN = {"da n/atau": "dan/atau", "menduku ng": "mendukung", "perb ankan": "perbankan",
             "penerb angan": "penerbangan", "Undang - Undang": "Undang-Undang",
             "kehati- hatian": "kehati-hatian", "Perundang- undangan": "Perundang-undangan",
             "Undang- Undang": "Undang-Undang"}


def join_broken_words(entries: list) -> None:
    semua = Counter(w.lower() for e in entries for w in re.findall(r"[A-Za-z]+", e["teks"]))
    bersih = {w.lower() for e in entries if e["sumber"] != "UU 11/2008"
              for w in re.findall(r"[A-Za-z]+", e["teks"])}
    vocab = bersih | {w for w, n in semua.items() if n >= 3}
    sah = {w for w in vocab if len(w) >= 3} | {"di", "ke"}
    # pecahan yang sering muncul sehingga lolos sebagai "kata"
    sah -= {"ang", "ukan", "nsu", "memenu", "rang"}

    def rapikan(teks: str) -> str:
        token = teks.split(" ")
        hasil, i = [], 0
        while i < len(token):
            for j in range(min(len(token), i + 10), i + 1, -1):
                potong = token[i:j]
                inti = potong[:-1] + [potong[-1].rstrip(".,;:/")]
                gabung = "".join(inti)
                if (all(t.isalpha() for t in inti) and gabung.lower() in vocab
                        and any(t.lower() not in sah for t in inti)):
                    hasil.append(gabung + potong[-1][len(inti[-1]):])
                    i = j
                    break
            else:
                hasil.append(token[i])
                i += 1
        teks = " ".join(hasil)
        teks = re.sub(r"\s*/\s*atau\b", "/atau", teks)
        return re.sub(r"\(\s*(\w+)\s*\)", r"(\1)", teks)

    for e in entries:
        if e["sumber"] == "UU 11/2008":
            e["teks"] = rapikan(e["teks"]).split(" Agar setiap")[0]
            for salah, benar in PERBAIKAN.items():
                e["teks"] = e["teks"].replace(salah, benar)


def urutan(entry):
    m = re.match(r"(\d+)([A-Z]?)", entry["pasal"])
    a = re.match(r"(\d*)([a-d]?)", entry["ayat"])
    return (int(m[1]), m[2], int(a[1] or 0), a[2], entry["sumber"][-4:])


def main() -> None:
    versi = [
        ("UU 11/2008", parse_2008()),
        ("UU 19/2016", parse_amandemen("UU_19_2016.txt")),
        ("UU 1/2024", parse_amandemen("UU_1_2024.txt")),
    ]
    entries, aktif = [], {}
    for sumber, pasal in versi:
        for nomor, isi in pasal.items():
            baru = split_ayat(isi)
            for lama in aktif.get(nomor, []):
                lama["status"] = "diubah" if lama["ayat"] in baru else "dihapus"
                lama["digantikan_oleh"] = sumber
            aktif[nomor] = []
            for ayat, teks in baru.items():
                e = {"pasal": nomor, "ayat": ayat, "sumber": sumber,
                     "status": "berlaku", "digantikan_oleh": None,
                     "teks": re.sub(r"\s+", " ", teks)}
                entries.append(e)
                aktif[nomor].append(e)

    for nomor, daftar in BERAKHIR_KUHP.items():
        for e in aktif[nomor]:
            if daftar is None or e["ayat"] in daftar:
                e["status"] = "berakhir_kuhp"

    join_broken_words(entries)
    entries.sort(key=urutan)
    for e in entries:
        ayat = f"-{e['ayat']}" if e["ayat"] else ""
        e["id"] = f"P{e['pasal']}{ayat}@{e['sumber'][-4:]}"

    assert len({e["id"] for e in entries}) == len(entries), "id ganda"
    (PROCESSED / "korpus.json").write_text(
        json.dumps(entries, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(entries), "entri", dict(Counter(e["status"] for e in entries)))
    hilang = sorted(set(map(str, range(1, 55))) - set(versi[0][1]), key=int)
    print("Pasal UU 2008 tidak terbaca:", hilang)


if __name__ == "__main__":
    main()
