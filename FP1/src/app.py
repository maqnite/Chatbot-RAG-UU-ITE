import gradio as gr

from rag import STATUS, Retriever, jawab, label

retriever = Retriever()

def proses(tanya: str):
    if not tanya.strip():
        return "", "", ""
    dengan, dok = jawab(tanya, retriever)
    tanpa, _ = jawab(tanya)
    sumber = "\n\n".join(f"**{label(e)}** ({STATUS[e['status']]})\n\n{e['teks']}" for e in dok)
    return dengan, tanpa, sumber

with gr.Blocks(title="Chatbot UU ITE") as demo:
    gr.Markdown("# Chatbot UU ITE\nBerdasarkan UU 11/2008, UU 19/2016, dan UU 1/2024. "
                "Isi KUHP tidak dicakup. Bukan nasihat hukum.")
    tanya = gr.Textbox(label="Pertanyaan")
    tombol = gr.Button("Tanya", variant="primary")
    with gr.Row():
        dengan = gr.Textbox(label="Dengan RAG", lines=12)
        tanpa = gr.Textbox(label="Tanpa RAG", lines=12)
    with gr.Accordion("Pasal yang diambil", open=False):
        sumber = gr.Markdown()
    for pemicu in (tombol.click, tanya.submit):
        pemicu(proses, tanya, [dengan, tanpa, sumber])

if __name__ == "__main__":
    demo.launch(share=True, debug=True)  # share=True membuat tautan publik sementara
