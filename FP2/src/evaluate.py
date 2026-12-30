import csv
import json
import re
import sys
from pathlib import Path

from rag import Retriever, jawab

ROOT = Path(__file__).resolve().parents[1]
HASIL = ROOT / "results"
TEST = json.loads((ROOT.parent / "data" / "testset.json").read_text(encoding="utf-8"))

def tulis_csv(nama: str, baris: list) -> None:
    HASIL.mkdir(exist_ok=True)
    with open(HASIL / nama, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=baris[0].keys())
        w.writeheader()
        w.writerows(baris)

def eval_retrieval() -> None:
    r = Retriever()
    ringkas = []
    for metode in ("bm25", "dense", "hybrid"):
        peringkat = [([e["id"] for e in r.cari(t["pertanyaan"], 10, metode)],
                      set(t["rujukan"])) for t in TEST]
        baris = {"metode": metode}
        for k in (1, 3, 5):
            kena = [len(gold & set(ids[:k])) for ids, gold in peringkat]
            baris[f"precision@{k}"] = round(sum(x / k for x in kena) / len(TEST), 3)
            baris[f"recall@{k}"] = round(
                sum(x / len(g) for x, (_, g) in zip(kena, peringkat)) / len(TEST), 3)
        baris["MRR"] = round(sum(
            next((1 / n for n, i in enumerate(ids, 1) if i in gold), 0)
            for ids, gold in peringkat) / len(TEST), 3)
        ringkas.append(baris)
        print(baris)
    tulis_csv("retrieval.csv", ringkas)

    # recall pada konteks yang benar-benar dikirim ke LLM (hybrid, k=5)
    total_tanpa = total_dengan = 0
    for t in TEST:
        hasil = r.cari(t["pertanyaan"], 5)
        gold = set(t["rujukan"])
        total_tanpa += len(gold & {e["id"] for e in hasil}) / len(gold)
        hasil += r.sanksi(hasil)
        total_dengan += len(gold & {e["id"] for e in hasil}) / len(gold)
    konteks = [{"konteks": "hybrid top-5", "recall": round(total_tanpa / len(TEST), 3)},
               {"konteks": "hybrid top-5 + ekspansi sanksi",
                "recall": round(total_dengan / len(TEST), 3)}]
    print(*konteks, sep="\n")
    tulis_csv("konteks.csv", konteks)

def sebut_pasal(jawaban: str, rujukan: list) -> float:
    """Proporsi nomor pasal rujukan yang disebut di jawaban."""
    pasal = {re.match(r"P(\d+[A-Z]?)", i)[1] for i in rujukan}
    disebut = {x.upper() for x in re.findall(r"pasal\s+(\d+[a-z]?)", jawaban, re.I)}
    return len(pasal & disebut) / len(pasal)

def eval_jawaban() -> None:
    from bert_score import score as bertscore
    from rouge_score import rouge_scorer

    r = Retriever()
    rouge = rouge_scorer.RougeScorer(["rougeL"])
    rinci = []
    for t in TEST:
        for mode, retriever in (("rag", r), ("tanpa_rag", None)):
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
    tulis_csv("jawaban.csv", rinci)

    ringkas = []
    for mode in ("rag", "tanpa_rag"):
        pilih = [x for x in rinci if x["mode"] == mode]
        baris = {"mode": mode}
        for m in ("rougeL", "bertscore_f1", "sebut_pasal"):
            baris[m] = round(sum(x[m] for x in pilih) / len(pilih), 3)
        ringkas.append(baris)
        print(baris)
    tulis_csv("ringkasan_jawaban.csv", ringkas)

if __name__ == "__main__":
    {"retrieval": eval_retrieval, "jawaban": eval_jawaban}[sys.argv[1]]()
