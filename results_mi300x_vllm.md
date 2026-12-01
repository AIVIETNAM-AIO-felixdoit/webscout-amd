# WebScout evaluation results: self-hosted vLLM on AMD MI300X

**5/6 passed**. Model: `Qwen3-30B-A3B`, served by vLLM 0.26.0 on 1x AMD Instinct MI300X (ROCm). Run on 2026-12-01.

| # | Question | Start URL | Time | Result |
|---|---|---|---|---|
| 1 | Who created the Python programming language and in what year was it first released? | yes | 4.5s | PASS |
| 2 | What open-source license is vLLM released under? | yes | 7.4s | PASS |
| 3 | Which reference MCP server is meant for fetching web content, and what does it convert pages into? | yes | 7.4s | FAIL |
| 4 | Which company develops the Qwen3 family of models? | no (web search) | 5.9s | PASS |
| 5 | What is the HTTP status code for 'I'm a teapot', and which RFC defined it? | yes | 3.9s | PASS |
| 6 | In which year was the Linux kernel first released, and by whom? | no (web search) | 6.9s | PASS |

A question passes only when every expected keyword appears in the answer (see `eval_questions.json`). The average latency is about 6s per question, including page fetching.

Example run (CLI):
```
Q: Who created Python and in what year was it first released?
Start URL: https://en.wikipedia.org/wiki/Python_(programming_language)
Time: 11.2s | Tool calls: 1
Trace:
  1. fetch -> https://en.wikipedia.org/wiki/Python_(programming_language)

Answer: Python was created by Guido van Rossum and first released in 1991.
Details: The Wikipedia page for Python states it was "Designed by Guido van Rossum" and "First appeared 20 February 1991."
Sources:
- https://en.wikipedia.org/wiki/Python_(programming_language)
```
