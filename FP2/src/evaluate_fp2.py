import sys
import time

from evaluate import TEST, sebut_pasal, tulis_csv
from rag import Retriever, jawab
from rerank import KANDIDAT, RERANKER, RerankRetriever

def ukur(nama: str, retriever) -> tuple:
    mulai = time.time()
    peringkat = [[e["id"] for e in retriever.cari(t["pertanyaan"], 10)] for t in TEST]
    detik = (time.time() - mulai) / len(TEST)
    baris = {"metode": nama}
    for k in (1, 3, 5):
        kena = [len(set(t["rujukan"]) & set(ids[:k])) for t, ids in zip(TEST, peringkat)]
        baris[f"precision@{k}"] = round(sum(x / k for x in kena) / len(TEST), 3)
        baris[f"recall@{k}"] = round(
            sum(x / len(t["rujukan"]) for x, t in zip(kena, TEST)) / len(TEST), 3)
    pertama = [next((n for n, i in enumerate(ids, 1) if i in t["rujukan"]), 0)
               for t, ids in zip(TEST, peringkat)]
    baris["MRR"] = round(sum(1 / n for n in pertama if n) / len(TEST), 3)

    # recall pada konteks yang benar-benar dikirim ke LLM (k=5 + pasal sanksi)
    total = 0
    for t, ids in zip(TEST, peringkat):
        hasil = [e for i in ids[:5] for e in retriever.dok if e["id"] == i]
        hasil += retriever.sanksi(hasil)
        total += len(set(t["rujukan"]) & {e["id"] for e in hasil}) / len(t["rujukan"])
    baris["recall_konteks"] = round(total / len(TEST), 3)
    baris["detik_per_query"] = round(detik, 2)
    return baris, pertama

def eval_retrieval_fp2() -> None:
    dasar = Retriever()
    hasil = {"hybrid (FP1)": ukur("hybrid (FP1)", dasar)}
    for nama in RERANKER:
        hasil[nama] = ukur(f"hybrid + {nama}", RerankRetriever(nama))
    ringkas = [baris for baris, _ in hasil.values()]
    print(*ringkas, sep="\n")
    tulis_csv("fp2_retrieval.csv", ringkas)

    rinci = [{"no": t["no"], "kategori": t["kategori"], "pertanyaan": t["pertanyaan"],
              **{nama: pertama[i] for nama, (_, pertama) in hasil.items()}}
             for i, t in enumerate(TEST)]
    tulis_csv("fp2_peringkat.csv", rinci)  # 0 = rujukan tidak ada di 10 teratas

    plafon = sum(
        len(set(t["rujukan"]) & {e["id"] for e in dasar.cari(t["pertanyaan"], KANDIDAT)})
        / len(t["rujukan"]) for t in TEST) / len(TEST)
    tulis_csv("fp2_plafon.csv", [{"kandidat": KANDIDAT, "recall": round(plafon, 3)}])
    print(f"recall kandidat@{KANDIDAT} (batas atas reranking): {plafon:.3f}")

def eval_jawaban_fp2(nama: str = "bge") -> None:
    from bert_score import score as bertscore
    from rouge_score import rouge_scorer

    mode_retriever = (("rag", Retriever()), ("rag_rerank", RerankRetriever(nama)))
    rouge = rouge_scorer.RougeScorer(["rougeL"])
    rinci = []
    for t in TEST:
        for mode, retriever in mode_retriever:
            teks, dok = jawab(t["pertanyaan"], retriever)
            rinci.append({
                "no": t["no"], "mode": mode, "pertanyaan": t["pertanyaan"],
                "acuan": t["jawaban"], "jawaban": teks,
                "dokumen": " ".join(e["id"] for e in dok),
                "rougeL": rouge.score(t["jawaban"], teks)["rougeL"].fmeasure,
                "sebut_pasal": sebut_pasal(teks, t["rujukan"]),
            })
        print(f"{t['no']}/{len(TEST)}", flush=True)

    _, _, f1 = bertscore([x["jawaban"] for x in rinci],
                         [x["acuan"] for x in rinci], lang="id")
    for x, nilai in zip(rinci, f1.tolist()):
        x["bertscore_f1"] = nilai
    tulis_csv("fp2_jawaban.csv", rinci)

    ringkas = []
    for mode, _ in mode_retriever:
        pilih = [x for x in rinci if x["mode"] == mode]
        baris = {"mode": mode}
        for m in ("rougeL", "bertscore_f1", "sebut_pasal"):
            baris[m] = round(sum(x[m] for x in pilih) / len(pilih), 3)
        ringkas.append(baris)
        print(baris)
    tulis_csv("fp2_ringkasan_jawaban.csv", ringkas)

if __name__ == "__main__":
    if sys.argv[1] == "retrieval":
        eval_retrieval_fp2()
    else:
        eval_jawaban_fp2(*sys.argv[2:])
