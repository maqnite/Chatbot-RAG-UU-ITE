import gradio as gr

from rag import STATUS, Retriever, jawab, label
from rerank import RerankRetriever

dasar = Retriever()
rerank = RerankRetriever("bge")

def proses(tanya: str):
    if not tanya.strip():
        return "", "", "", ""
    keluaran = [jawab(tanya, r) for r in (dasar, rerank)]
    sumber = ["\n\n".join(f"**{label(e)}** ({STATUS[e['status']]})\n\n{e['teks']}" for e in dok)
              for _, dok in keluaran]
    return keluaran[0][0], keluaran[1][0], sumber[0], sumber[1]

with gr.Blocks(title="Chatbot UU ITE: Reranking") as demo:
    gr.Markdown("# Chatbot UU ITE: tanpa dan dengan reranking\nBerdasarkan UU 11/2008, UU 19/2016, "
                "dan UU 1/2024. Isi KUHP tidak dicakup. Bukan nasihat hukum.")
    tanya = gr.Textbox(label="Pertanyaan")
    tombol = gr.Button("Tanya", variant="primary")
    with gr.Row():
        a = gr.Textbox(label="RAG hybrid (FP1)", lines=12)
        b = gr.Textbox(label="RAG hybrid + reranking (FP2)", lines=12)
    with gr.Accordion("Pasal yang diambil, urut peringkat", open=False):
        with gr.Row():
            sa = gr.Markdown()
            sb = gr.Markdown()
    for pemicu in (tombol.click, tanya.submit):
        pemicu(proses, tanya, [a, b, sa, sb])

if __name__ == "__main__":
    demo.launch(share=True, debug=True)  # share=True membuat tautan publik sementara
