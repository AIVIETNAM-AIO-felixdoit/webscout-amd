# WebScout: Intelligent Web Information Retrieval on AMD MI300X

WebScout is an AI agent built for **AMD AI League Match 4 (Intelligent Web Information Retrieval)**. It takes a request in plain language, navigates websites, and returns the exact information the user asked for. Every answer comes with the URLs it was taken from.

It runs fully on open-source software: **Qwen3-30B-A3B served by vLLM on an AMD Instinct MI300X GPU**. It needs no proprietary API.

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

### Hosted fallback (no AMD GPU available)
The same agent can run on any PC against Groq's hosted Qwen3 (`qwen/qwen3.8-27b`):
```powershell
setx GROQ_API_KEY "gsk_..."     # once, then open a new terminal
./demo_groq.ps1                 # opens the Gradio UI at http://127.0.0.1:7860
```
The primary target is still vLLM on the MI300X. The benchmark in `results.md` was run there.

### Configuration (environment variables)
| Variable | Default |
|---|---|
| `BASE_URL` | `http://127.0.0.1:8000/v1` |
| `OPENAI_API_KEY` | `abc-123` |
| `MODEL_NAME` | `Qwen3-30B-A3B` |
| `MAX_REQUESTS` | `20` |
| `LOCAL_TIMEZONE` | `UTC` |
| `PROVIDER` | `vllm` (or `groq`) |

## Files
| File | Purpose |
|---|---|
| `web_agent.py` | Agent, MCP tools, system prompt, and trace extraction |
| `app.py` | Gradio demo UI |
| `eval.py`, `eval_questions.json` | Keyword-graded benchmark, including questions with and without a start URL |
| `results.md` | Benchmark results on MI300X (5/6 passed) |
| `match4_web_agent.ipynb` | End-to-end notebook for the AMD hackathon environment |

## Tech
AMD Instinct MI300X · ROCm · vLLM · Qwen3-30B-A3B · Pydantic-AI · Model Context Protocol (MCP) · Gradio
