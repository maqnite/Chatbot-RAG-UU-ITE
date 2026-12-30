import json
import re
from pathlib import Path

import numpy as np
from rank_bm25 import BM25Okapi

KORPUS = Path(__file__).resolve().parents[2] / "data" / "processed" / "korpus.json"
EMBEDDING = "intfloat/multilingual-e5-small"
MODEL_LLM = "qwen2.5:7b"

STATUS = {
    "berlaku": "masih berlaku menurut UU ITE",
    "dihapus": "SUDAH DIHAPUS",
    "berakhir_kuhp": "SUDAH TIDAK BERLAKU sejak KUHP (UU 1/2023) diberlakukan 2 Januari 2026",
    "diubah": "versi lama, sudah diubah",
}

PROMPT_RAG = """Anda asisten tanya jawab UU Informasi dan Transaksi Elektronik (ITE).
Jawab dalam bahasa Indonesia, ringkas, HANYA berdasarkan konteks.
Sebutkan nomor pasal dan ayat yang dipakai serta status berlakunya.
Jika konteks tidak memuat jawabannya, katakan tidak tahu.

Konteks:
{konteks}

Pertanyaan: {pertanyaan}
Jawaban:"""

PROMPT_TANPA_RAG = """Anda asisten tanya jawab UU Informasi dan Transaksi Elektronik (ITE).
Jawab dalam bahasa Indonesia, ringkas.
Sebutkan nomor pasal dan ayat yang dipakai serta status berlakunya.

Pertanyaan: {pertanyaan}
Jawaban:"""

def label(e: dict) -> str:
    ayat = f" ayat ({e['ayat']})" if e["ayat"] else ""
    return f"Pasal {e['pasal']}{ayat} [{e['sumber']}]"

def muat_korpus() -> list:
    """Baca korpus; Pasal 1 (definisi) dipecah per angka."""
    hasil = []
    for e in json.loads(KORPUS.read_text(encoding="utf-8")):
        if e["pasal"] != "1":
            hasil.append(e)
            continue
        bagian = re.split(r"(?:^| )(\d{1,2}a?)\. (?=[A-Z])", e["teks"])
        for nomor, teks in zip(bagian[1::2], bagian[2::2]):
            hasil.append({**e, "teks": f"Definisi: {teks}",
                          "id": f"P1.{nomor}@{e['sumber'][-4:]}"})
    return hasil

def tokenisasi(teks: str) -> list:
    return re.findall(r"[a-z0-9]+", teks.lower())

class Retriever:
    def __init__(self, metode: str = "hybrid"):
        semua = muat_korpus()
        self.dok = [e for e in semua if e["status"] != "diubah"]
        self.lama = [e for e in semua if e["status"] == "diubah"]
        teks = [f"{label(e)}. {e['teks']}" for e in self.dok]
        self.bm25 = BM25Okapi([tokenisasi(t) for t in teks])
        self.metode = metode
        if metode != "bm25":
            from sentence_transformers import SentenceTransformer

            self.model = SentenceTransformer(EMBEDDING)
            self.vektor = self.model.encode(
                [f"passage: {t}" for t in teks], normalize_embeddings=True)

    def _peringkat(self, tanya: str, metode: str) -> list:
        if metode == "bm25":
            skor = self.bm25.get_scores(tokenisasi(tanya))
        else:
            q = self.model.encode([f"query: {tanya}"], normalize_embeddings=True)[0]
            skor = self.vektor @ q
        return list(np.argsort(-skor))

    def cari(self, tanya: str, k: int = 5, metode: str = None) -> list:
        metode = metode or self.metode
        if metode == "hybrid":
            # Reciprocal Rank Fusion dari BM25 dan dense
            rrf = np.zeros(len(self.dok))
            for m in ("bm25", "dense"):
                for rank, i in enumerate(self._peringkat(tanya, m)):
                    rrf[i] += 1 / (60 + rank)
            urut = list(np.argsort(-rrf))
        else:
            urut = self._peringkat(tanya, metode)
        # pasal yang disebut eksplisit di pertanyaan didahulukan
        disebut = {n.upper() for n in re.findall(r"pasal\s+(\d+[a-z]?)", tanya, re.I)}
        urut.sort(key=lambda i: self.dok[i]["pasal"] not in disebut)
        return [self.dok[i] for i in urut[:k]]

    def sanksi(self, hasil: list) -> list:
        tambahan = []
        for e in self.dok:
            if not re.fullmatch(r"4[5-9][AB]?|5[01]", e["pasal"]) or e in hasil:
                continue
            for h in hasil:
                ayat = rf" ayat \({h['ayat']}\)" if h["ayat"] else r"(?![\dA-Z])"
                if re.search(rf"dalam Pasal {h['pasal']}{ayat}", e["teks"]):
                    tambahan.append(e)
                    break
        return tambahan

    def konteks(self, hasil: list) -> str:
        blok = [f"- {label(e)} — {STATUS[e['status']]}\n{e['teks']}" for e in hasil]
        kunci = {(e["pasal"], e["ayat"]) for e in hasil if e["pasal"] != "1"}
        blok += [f"- {label(e)} — {STATUS['diubah']}\n{e['teks']}"
                 for e in self.lama if (e["pasal"], e["ayat"]) in kunci]
        return "\n\n".join(blok)

def tanya_llm(prompt: str, model: str = MODEL_LLM) -> str:
    import ollama

    return ollama.generate(
        model=model, prompt=prompt,
        options={"temperature": 0, "seed": 42, "num_ctx": 8192, "num_predict": 400},
    )["response"].strip()

def jawab(tanya: str, retriever: Retriever = None, k: int = 5) -> tuple:
    if retriever is None:
        return tanya_llm(PROMPT_TANPA_RAG.format(pertanyaan=tanya)), []
    hasil = retriever.cari(tanya, k)
    hasil += retriever.sanksi(hasil)
    prompt = PROMPT_RAG.format(konteks=retriever.konteks(hasil), pertanyaan=tanya)
    return tanya_llm(prompt), hasil
