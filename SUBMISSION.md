# Submission kit (copy into the lablab form)

## Project title
WebScout: Agentic Web Retrieval on AMD MI300X

## Short description (one line)
An open-source AI agent that turns plain-language questions into exact, source-cited answers by navigating websites. It runs Qwen3 on vLLM with an AMD Instinct MI300X.

## Long description
Finding one specific fact on the web often means opening many pages: menus, docs, release notes, search results. WebScout automates this. The user asks a question in plain language and can give a start URL. A Pydantic-AI agent then runs a ReAct loop. It reasons about where the answer is likely to be, fetches pages through the Model Context Protocol (`mcp-server-fetch`), follows the most relevant links, reads long pages in chunks, and stops when it has the answer. If no URL is given, it searches the web first. Every answer is grounded in fetched content and lists the exact source URLs. A visible trace shows each step the agent took, so the user can verify how it reached the answer.

The whole stack is open source and self-hosted. Qwen3-30B-A3B is served by vLLM, with native tool calling, on a single AMD Instinct MI300X. The GPU's 192 GB of HBM3 holds the full model plus more than 100 GB of KV cache, which matters for agents whose context grows with every page they read. The project includes a CLI, a Gradio web demo, a notebook, and a small keyword-graded benchmark that covers questions with and without a start URL.

## Technologies / tags
AMD Instinct MI300X, ROCm, AMD Token Lab, vLLM, Qwen3, Pydantic-AI, MCP, Gradio, Python

## Links to fill in
- GitHub repo: https://github.com/AIVIETNAM-AIO-felixdoit/webscout-amd
- Demo URL: runs locally via demo_tokenlab.ps1 (see video)
- Video: <YouTube or Drive link>
- Slides: <PDF link>

---

## Demo video script (about 2.5 minutes)
1. **(0:00-0:20) Problem.** "Finding one specific fact on a website means clicking through menus, docs and search results. WebScout is an AI agent that does that navigation for you."
2. **(0:20-0:45) Stack.** Show the GitHub README diagram. "Qwen3 open models served on AMD GPUs, through AMD Token Lab and through vLLM on an MI300X. Pydantic-AI runs the ReAct loop, and MCP tools fetch the web."
3. **(0:45-1:30) Demo 1, multi-page navigation.** In the Gradio UI, ask the MCP fetch-server question with `https://github.com/modelcontextprotocol/servers`. Point to the trace, where the agent goes from the repo page to the Fetch README, then to the answer with sources.
4. **(1:30-2:00) Demo 2, no URL.** Ask "Which company develops the Qwen3 family of models?" with the URL empty. Show that the agent searches first, then opens the pages.
5. **(2:00-2:20) Proof on AMD.** Show the Token Lab dashboard with the request counter going up, then `results.md` (6/6 on Token Lab) and `results_mi300x_vllm.md` (5/6 on a self-hosted MI300X).
6. **(2:20-2:30) Close.** "Open models, AMD GPUs, grounded answers. Thank you!"

## Slide outline (6 slides)
1. Title: WebScout, with your name and "AMD AI League, Match 4"
2. Problem: finding specific information on the web is slow and manual
3. Solution and architecture: the diagram from the README
4. Runs on AMD: self-hosted vLLM on an MI300X (30B MoE on one GPU, about 101 GB KV cache), plus AMD Token Lab for running from any laptop
5. Results: benchmark 6/6 (Token Lab) and 5/6 (MI300X), with a screenshot of the UI
6. Next steps: a headless browser (Playwright MCP) for JavaScript-heavy sites, caching, and parallel page fetching
