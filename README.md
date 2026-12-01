# WebScout: Intelligent Web Information Retrieval on AMD GPUs

WebScout is an AI agent built for **AMD AI League Match 4 (Intelligent Web Information Retrieval)**. It takes a request in plain language, navigates websites, and returns the exact information the user asked for. Every answer comes with the URLs it was taken from.

It runs fully on open models served on AMD GPUs. It needs no proprietary API, and it has two runtimes:
- **Self-hosted:** Qwen3-30B-A3B served by vLLM on an AMD Instinct MI300X. It scored **5/6** on the benchmark (`results_mi300x_vllm.md`).
- **AMD Token Lab:** Qwen3.8-27B through AMD's OpenAI-compatible API for open models on AMD GPUs. It scored **6/6** (`results.md`), and the live demo uses this runtime.

## Demo video and slides
- **Demo video (1:51, no audio, captions on screen):** [media/WebScout_demo.mp4](media/WebScout_demo.mp4). It shows two live runs through the Gradio UI: multi-page navigation, and a question with no start URL. The waiting time is sped up.
- **Slides (PDF):** [media/WebScout_slides.pdf](media/WebScout_slides.pdf)

## How it works

```
User question (+ optional start URL)
        │
        ▼
 Pydantic-AI Agent  ── ReAct loop: reason → call tool → observe → repeat
        │                         │
        │                ┌────────┴─────────┐
        │                ▼                  ▼
        │        MCP: mcp-server-fetch   MCP: mcp-server-time
        │        (page → markdown,       (resolves "today",
        │         chunked reading)        "latest", dates)
        ▼
 Qwen3-30B-A3B on vLLM (OpenAI-compatible API, tool calling via hermes parser)
 running on AMD Instinct MI300X (192 GB HBM3, ROCm)
        │
        ▼
 Answer + Details + Sources (exact URLs visited)
```

**What the agent does:**
- **Multi-page navigation.** It starts from a URL, and if the answer is not on that page it follows the most relevant links. It visits up to 8 pages.
- **Search when no URL is given.** It searches DuckDuckGo first, then opens the best result.
- **Reads long pages in chunks.** It reads past truncation by calling `start_index`.
- **Grounded answers.** It answers only from pages it actually fetched. If it cannot find the information, it says so.
- **Visible trace.** Every tool call is shown, so the user can check how the answer was found.
- **Bounded cost.** Each request has a hard limit on LLM calls (`MAX_REQUESTS`).

## Why AMD MI300X

The 30B MoE model needs about 62 GB of weights, which fits on a **single** MI300X. That leaves more than 100 GB for KV cache, so vLLM can hold around 1.1M cached tokens and serve about 27 concurrent 40K-token requests. This headroom suits agents, because their prompts keep growing with every fetched page.

## Run it (AMD Developer Cloud / hackathon notebook)

1. Start vLLM in a terminal:
   ```bash
   vllm serve Qwen/Qwen3-30B-A3B --served-model-name Qwen3-30B-A3B \
     --api-key abc-123 --port 8000 \
     --enable-auto-tool-choice --tool-call-parser hermes \
     --trust-remote-code --gpu-memory-utilization 0.9
   ```
2. Install the dependencies: `pip install -r requirements.txt`
3. Pick one way to use it:
   - Notebook: open `match4_web_agent.ipynb`
   - CLI: `python web_agent.py "Who created Python?" --url https://en.wikipedia.org/wiki/Python_(programming_language)`
   - Web UI: `python app.py --share`
   - Benchmark: `python eval.py` (writes `results.md`)

### Run from any PC with AMD Token Lab (no GPU needed)
[AMD Token Lab](https://notebooks.amd.com/tokenlab) serves open models on AMD GPUs through an OpenAI-compatible API.
```powershell
setx TOKENLAB_API_KEY "..."     # once, then open a new terminal
./demo_tokenlab.ps1             # Gradio UI at http://127.0.0.1:7860 (Qwen3.8-27B)
```
CLI: set `PROVIDER=tokenlab` and `MODEL_NAME=Qwen3.8-27B`, then use `web_agent.py` or `eval.py` as usual.

There is also a Groq fallback (`demo_groq.ps1`, `PROVIDER=groq`). Its free tier has a 7K tokens/min limit, so the agent reads fewer and shorter pages in that mode.

### Configuration (environment variables)
| Variable | Default |
|---|---|
| `BASE_URL` | `http://127.0.0.1:8000/v1` |
| `OPENAI_API_KEY` | `abc-123` |
| `MODEL_NAME` | `Qwen3-30B-A3B` |
| `MAX_REQUESTS` | `20` |
| `LOCAL_TIMEZONE` | `UTC` |
| `PROVIDER` | `vllm` (or `tokenlab`, `groq`) |

## Files
| File | Purpose |
|---|---|
| `web_agent.py` | Agent, MCP tools, system prompt, and trace extraction |
| `app.py` | Gradio demo UI |
| `eval.py`, `eval_questions.json` | Keyword-graded benchmark, including questions with and without a start URL |
| `results.md` | Benchmark on AMD Token Lab, Qwen3.8-27B (6/6 passed) |
| `results_mi300x_vllm.md` | Benchmark on self-hosted vLLM, MI300X, Qwen3-30B-A3B (5/6 passed) |
| `demo_tokenlab.ps1`, `demo_groq.ps1` | One-click demo launchers for Windows |
| `match4_web_agent.ipynb` | End-to-end notebook for the AMD hackathon environment |

## Tech
AMD Instinct MI300X · ROCm · vLLM · AMD Token Lab · Qwen3 · Pydantic-AI · Model Context Protocol (MCP) · Gradio
