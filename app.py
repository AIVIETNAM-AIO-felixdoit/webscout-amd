"""Gradio demo UI for WebScout.

Run:  python app.py            (local, http://0.0.0.0:7860)
      python app.py --share    (public gradio.live link, good for the demo video)
"""

from __future__ import annotations

import argparse

import gradio as gr

from web_agent import MODEL_NAME, ask, build_agent

AGENT = build_agent()

EXAMPLES = [
    ["Who created the Python programming language and in what year was it first released?",
     "https://en.wikipedia.org/wiki/Python_(programming_language)"],
    ["What open-source license is vLLM released under?",
     "https://github.com/vllm-project/vllm"],
    ["Which reference MCP server is meant for fetching web content, and what does it convert pages into?",
     "https://github.com/modelcontextprotocol/servers"],
    ["Which company develops the Qwen3 family of models?", ""],
]


async def run(question: str, url: str):
    if not question.strip():
        return "Please enter a question.", ""
    r = await ask(question, url, AGENT)
    trace = "\n".join(f"{i}. `{s}`" for i, s in enumerate(r.steps, 1)) or "_no tool calls_"
    trace += f"\n\n**{len(r.steps)} tool calls · {r.seconds:.1f}s · model: {MODEL_NAME} on AMD MI300X**"
    answer = f"**Error:** {r.error}" if r.error else r.answer
    return answer, trace


with gr.Blocks(title="WebScout - Web Retrieval Agent") as demo:
    gr.Markdown(
        "# WebScout\n"
        "Ask a question in plain language. The agent navigates websites and returns "
        "the exact information with sources.\n\n"
        "_Qwen3-30B-A3B · vLLM · AMD Instinct MI300X · Pydantic-AI · MCP_"
    )
    with gr.Row():
        with gr.Column(scale=3):
            q = gr.Textbox(label="Question", lines=2)
            u = gr.Textbox(label="Start URL (optional - leave empty to search the web)")
            btn = gr.Button("Retrieve", variant="primary")
            gr.Examples(EXAMPLES, inputs=[q, u])
        with gr.Column(scale=4):
            out = gr.Markdown(label="Answer")
            steps = gr.Markdown(label="Agent trace")
    btn.click(run, inputs=[q, u], outputs=[out, steps])
    q.submit(run, inputs=[q, u], outputs=[out, steps])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--share", action="store_true")
    p.add_argument("--port", type=int, default=7860)
    a = p.parse_args()
    demo.launch(server_name="0.0.0.0", server_port=a.port, share=a.share)
