# Submission kit (copy into the lablab form)

## Project title
WebScout: Agentic Web Retrieval on AMD MI300X

## Short description (one line)
An open-source AI agent that turns plain-language questions into exact, source-cited answers by navigating websites. It runs Qwen3 on vLLM with an AMD Instinct MI300X.

## Long description
Finding one specific fact on the web often means opening many pages: menus, docs, release notes, search results. WebScout automates this. The user asks a question in plain language and can give a start URL. A Pydantic-AI agent then runs a ReAct loop. It reasons about where the answer is likely to be, fetches pages through the Model Context Protocol (`mcp-server-fetch`), follows the most relevant links, reads long pages in chunks, and stops when it has the answer. If no URL is given, it searches the web first. Every answer is grounded in fetched content and lists the exact source URLs. A visible trace shows each step the agent took, so the user can verify how it reached the answer.

The whole stack is open source and self-hosted. Qwen3-30B-A3B is served by vLLM, with native tool calling, on a single AMD Instinct MI300X. The GPU's 192 GB of HBM3 holds the full model plus more than 100 GB of KV cache, which matters for agents whose context grows with every page they read. The project includes a CLI, a Gradio web demo, a notebook, and a small keyword-graded benchmark that covers questions with and without a start URL.

## Technologies / tags
AMD Instinct MI300X, ROCm, AMD Developer Cloud, vLLM, Qwen3, Pydantic-AI, MCP, Gradio, Python

## Links to fill in
- GitHub repo: https://github.com/AIVIETNAM-AIO-felixdoit/webscout-amd
- Demo URL: <gradio.live link, or "runs in AMD notebook, see video">
- Video: <YouTube or Drive link>
- Slides: <PDF link>

---

## Demo video script (about 2.5 minutes)
1. **(0:00–0:20) Problem.** "Finding one specific fact on a website means clicking through menus, docs and search results. WebScout is an AI agent that does that navigation for you."
2. **(0:20–0:45) Stack.** Show the terminal with vLLM running on the MI300X (the `Application startup complete` line, `rocm-smi`). "Qwen3-30B served by vLLM on an AMD MI300X, Pydantic-AI as the agent framework, and MCP tools for web fetching."
3. **(0:45–1:30) Demo 1, multi-page navigation.** In the Gradio UI, ask the MCP servers question with the GitHub URL. Point to the trace showing which pages it opened, and to the answer with sources.
4. **(1:30–2:00) Demo 2, no URL.** Ask "Which company develops the Qwen3 family of models?" with the URL empty. Show that the agent searches first, then opens a result.
5. **(2:00–2:20) Benchmark.** Show `results.md` with the X/6 passed table.
6. **(2:20–2:30) Close.** "Fully open-source and self-hosted on AMD. Thank you!"

## Slide outline (6 slides)
1. Title: WebScout, with your name and "AMD AI League, Match 4"
2. Problem: finding specific information on the web is slow and manual
3. Solution and architecture: the diagram from the README
4. Why AMD MI300X: one GPU, 30B MoE, about 101 GB KV cache, about 27 concurrent 40K-token requests
5. Demo and results: screenshot plus the benchmark table
6. Next steps: a headless browser (Playwright MCP) for JavaScript-heavy sites, caching, and parallel page fetching
