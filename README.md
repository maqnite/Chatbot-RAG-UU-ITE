# Chatbot RAG UU ITE

Final Project T-NLP. Maqila Sulaiman Abu Zakaria (6026252008).

Chatbot tanya jawab UU Informasi dan Transaksi Elektronik berbasis RAG, berdasarkan UU 11/2008, UU 19/2016, dan UU 1/2024. Isi KUHP tidak dicakup. Chatbot ini bukan nasihat hukum.

- **FP1:** RAG dibandingkan dengan LLM tanpa RAG.
- **FP2:** RAG dengan reranking cross-encoder dibandingkan dengan RAG FP1.

## Struktur folder

```
data/            3 PDF UU ITE, processed/korpus.json, testset.json
preprocessing/   colab_preprocessing.ipynb, src/ (extract.py, consolidate.py, amandemen/)
FP1/             src/, results/, presentasi_FP1.pptx
FP2/             src/, results/, presentasi_FP2.pptx
```

## Dataset

| Berkas | Isi |
|---|---|
| `data/*.pdf` | Teks UU 11/2008, UU 19/2016, UU 1/2024 |
| `data/processed/korpus.json` | 241 entri, satu per ayat per versi: 157 berlaku, 69 diubah, 13 berakhir sejak KUHP, 2 dihapus |
| `data/testset.json` | 40 pertanyaan dengan jawaban acuan dan pasal rujukan |

## Cara menjalankan di Google Colab

### 1. Preprocessing (opsional, `korpus.json` sudah tersedia)

Buka `preprocessing/colab_preprocessing.ipynb`, lalu jalankan berurutan. Unggah saat diminta:

1. Tiga PDF dari `data/`.
2. `UU_19_2016.txt` dan `UU_1_2024.txt` dari `preprocessing/src/amandemen/`.

Hasilnya `korpus.json`. GPU tidak diperlukan.

### 2. FP1 dan FP2

| Tugas | Notebook |
|---|---|
| FP1 | `FP1/src/colab_uu_ite_json.ipynb` |
| FP2 | `FP2/src/colab_uu_ite_fp2_json.ipynb` |

1. Pilih **Runtime > Change runtime type > T4 GPU**.
2. Jalankan sel berurutan.
3. Unggah `data/processed/korpus.json` dan `data/testset.json` saat diminta.

LLM yang dipakai adalah `qwen2.5:7b` melalui Ollama. Sel terakhir membuka demo Gradio dengan tautan publik sementara.

## Cara menjalankan di komputer lokal

Diperlukan Python, [Ollama](https://ollama.com), dan model `qwen2.5:7b` (`ollama pull qwen2.5:7b`).

Preprocessing, dari folder `preprocessing/`:

```
pip install pypdf
python src/extract.py
python src/consolidate.py
```

FP1, dari folder `FP1/`:

```
pip install -r src/requirements.txt
python src/evaluate.py retrieval
python src/evaluate.py jawaban
python src/app.py
```

FP2, dari folder `FP2/`:

```
pip install -r src/requirements.txt
python src/evaluate_fp2.py retrieval
python src/evaluate_fp2.py jawaban
python src/app_fp2.py
```

Menjalankan evaluasi akan menimpa CSV di `results/`.

## Hasil

FP1, 40 pertanyaan:

| Mode | ROUGE-L | BERTScore F1 | Pasal rujukan disebut |
|---|---|---|---|
| RAG | 0,415 | 0,780 | 0,787 |
| Tanpa RAG | 0,169 | 0,692 | 0,075 |

FP2, jawaban:

| Mode | ROUGE-L | BERTScore F1 | Pasal rujukan disebut |
|---|---|---|---|
| RAG (FP1) | 0,401 | 0,776 | 0,787 |
| RAG + reranking BGE | 0,425 | 0,786 | 0,775 |

Reranking menaikkan recall@5 retrieval dari 0,750 menjadi 0,863, tetapi perbaikan pada jawaban tidak terbukti. Angka RAG FP1 berbeda sedikit antar-run walau `temperature` 0.

## Link video

- FP1: (isi)
- FP2: (isi)
