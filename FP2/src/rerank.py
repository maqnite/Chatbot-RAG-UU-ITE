import re

from sentence_transformers import CrossEncoder

from rag import Retriever, label

RERANKER = {
    "minilm": "cross-encoder/mmarco-mMiniLMv2-L12-H384-v1",
    "bge": "BAAI/bge-reranker-v2-m3",
}
KANDIDAT = 20  # ditetapkan di awal, tidak disetel pada data uji

class RerankRetriever(Retriever):
    def __init__(self, nama: str = "bge"):
        super().__init__("hybrid")
        self.reranker = CrossEncoder(RERANKER[nama], max_length=512)
    def cari(self, tanya: str, k: int = 5, metode: str = None) -> list:
        kandidat = super().cari(tanya, KANDIDAT, "hybrid")
        skor = self.reranker.predict(
            [(tanya, f"{label(e)}. {e['teks']}") for e in kandidat],
            show_progress_bar=False)
        urut = sorted(range(len(kandidat)), key=lambda i: -skor[i])
        # sama seperti FP1: pasal yang disebut di pertanyaan didahulukan
        disebut = {n.upper() for n in re.findall(r"pasal\s+(\d+[a-z]?)", tanya, re.I)}
        urut.sort(key=lambda i: kandidat[i]["pasal"] not in disebut)
        return [kandidat[i] for i in urut[:k]]