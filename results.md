# WebScout evaluation results

**6/6 passed** - Qwen3.8-27B via AMD Token Lab (open models served on AMD GPUs). Run on 2026-12-01.

| # | Question | Start URL | Tool calls | Time | Result |
|---|---|---|---|---|---|
| 1 | Who created the Python programming language and in what year was it first released? | yes | 1 | 25.3s | PASS |
| 2 | What open-source license is vLLM released under? | yes | 1 | 15.6s | PASS |
| 3 | Which reference MCP server is meant for fetching web content, and what does it convert pages into? | yes | 2 | 29.2s | PASS |
| 4 | Which company develops the Qwen3 family of models? | no (search) | 5 | 79.3s | PASS |
| 5 | What is the HTTP status code for 'I'm a teapot', and which RFC defined it? | yes | 3 | 40.5s | PASS |
| 6 | In which year was the Linux kernel first released, and by whom? | no (search) | 2 | 123.0s | PASS |

## Details

### 1. PASS
```
Q: Who created the Python programming language and in what year was it first released?
Start URL: https://en.wikipedia.org/wiki/Python_(programming_language)
Time: 25.3s | Tool calls: 1
Trace:
  1. fetch -> https://en.wikipedia.org/wiki/Python_(programming_language)

Answer: Python was created by Guido van Rossum, and it was first released on 20 February 1991.

Details: The Wikipedia infobox lists "Designed by: Guido van Rossum" and "First appeared: 20 February 1991." The language is now maintained by the Python Software Foundation.

Sources:
- https://en.wikipedia.org/wiki/Python_(programming_language)
```
### 2. PASS
```
Q: What open-source license is vLLM released under?
Start URL: https://github.com/vllm-project/vllm
Time: 15.6s | Tool calls: 1
Trace:
  1. fetch -> https://github.com/vllm-project/vllm

Answer: vLLM is released under the Apache-2.0 license (Apache License 2.0).
Details: The GitHub repository for vllm-project/vllm lists "Apache-2.0 license" in its Resources section, and the repo includes a LICENSE file reflecting this.
Sources:
- https://github.com/vllm-project/vllm
```
### 3. PASS
```
Q: Which reference MCP server is meant for fetching web content, and what does it convert pages into?
Start URL: https://github.com/modelcontextprotocol/servers
Time: 29.2s | Tool calls: 2
Trace:
  1. fetch -> https://github.com/modelcontextprotocol/servers
  2. fetch -> https://raw.githubusercontent.com/modelcontextprotocol/servers/main/src/fetch/README.md

Answer: The **Fetch** reference MCP server is meant for fetching web content, and it converts web pages' HTML into **markdown** (for easier consumption by LLMs).
Details: The main servers repository lists "Fetch – Web content fetching and conversion for efficient LLM usage" among its reference servers, and the Fetch server's README states it "enables LLMs to retrieve and process content from web pages, converting HTML to markdown for easier consumption." Its `fetch` tool also supports a `raw` option to get content without the markdown conversion.
Sources:
- https://github.com/modelcontextprotocol/servers
- https://raw.githubusercontent.com/modelcontextprotocol/servers/main/src/fetch/README.md
```
### 4. PASS
```
Q: Which company develops the Qwen3 family of models?
Time: 79.3s | Tool calls: 5
Trace:
  1. fetch -> https://qwenlm.github.io/
  2. fetch -> https://html.duckduckgo.com/html/?q=Qwen3+family+models+which+company+develops
  3. fetch -> https://qwen.ai/
  4. fetch -> https://qwen.ai/blog
  5. fetch -> https://en.wikipedia.org/wiki/Qwen

Answer: Alibaba Cloud (a subsidiary of Alibaba Group) develops the Qwen3 family of models.

Details: The Qwen (Tongyi Qianwen) model family, including Qwen3, is developed by Alibaba Cloud. The official Qwen blog (qwen.ai) posts updates signed by the "Qwen Team," and the Wikipedia infobox lists Alibaba Cloud as the developer.

Sources:
- https://en.wikipedia.org/wiki/Qwen
- https://qwenlm.github.io/
```
### 5. PASS
```
Q: What is the HTTP status code for 'I'm a teapot', and which RFC defined it?
Start URL: https://developer.mozilla.org/en-US/docs/Web/HTTP/Status
Time: 40.5s | Tool calls: 3
Trace:
  1. fetch -> https://developer.mozilla.org/en-US/docs/Web/HTTP/Status
  2. fetch -> https://developer.mozilla.org/en-US/docs/Web/HTTP/Status (from char 5000)
  3. fetch -> https://developer.mozilla.org/en-US/docs/Web/HTTP/Status/418

Answer: 418 "I'm a teapot" — it was originally defined in RFC 2324 (the "Hyper Text Coffee Pot Control Protocol", an April Fools' RFC from 1998), and later formally reserved in RFC 9110.

Details: The code indicates that the server refuses to brew coffee because it is, permanently, a teapot. A combined coffee/tea pot that is temporarily out of coffee should instead return 503.

Sources:
- https://developer.mozilla.org/en-US/docs/Web/HTTP/Status
- https://developer.mozilla.org/en-US/docs/Web/HTTP/Status/418
```
### 6. PASS
```
Q: In which year was the Linux kernel first released, and by whom?
Time: 123.0s | Tool calls: 2
Trace:
  1. fetch -> https://html.duckduckgo.com/html/?q=Linux+kernel+first+released+year+who
  2. fetch -> https://en.wikipedia.org/wiki/Linux_kernel

Answer: The Linux kernel was first released in 1991 by Linus Torvalds.
Details: Linus Torvalds, then a computer science student at the University of Helsinki, posted version 0.01 on September 17, 1991, and announced the first "official" release, version 0.02, on October 5, 1991. He originally announced the project as a free, hobby UNIX-like OS on the Usenet newsgroup comp.os.minix on August 25, 1991.
Sources:
- https://en.wikipedia.org/wiki/Linux_kernel
```