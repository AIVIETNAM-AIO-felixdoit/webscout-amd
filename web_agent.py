"""WebScout - an intelligent web information retrieval agent.

Stack: Qwen3-30B-A3B served by vLLM on an AMD Instinct MI300X GPU,
Pydantic-AI for the agent loop (ReAct), and MCP servers for tools
(web fetch + current time).

Usage (CLI):
    python web_agent.py "Who created Python?" --url https://en.wikipedia.org/wiki/Python_(programming_language)

Usage (Jupyter, inside an async cell):
    from web_agent import build_agent, ask, show
    agent = build_agent()
    show(await ask("Who created Python?", "https://en.wikipedia.org/wiki/Python_(programming_language)", agent))
"""

from __future__ import annotations

import argparse
import asyncio
import os
import re
import sys
import time
from dataclasses import dataclass, field

from pydantic_ai import Agent
from pydantic_ai.exceptions import ModelHTTPError
from pydantic_ai.mcp import MCPServerStdio
from pydantic_ai.messages import ToolCallPart
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider
from pydantic_ai.usage import UsageLimits

# ---------------------------------------------------------------------------
# Configuration (override with environment variables)
# ---------------------------------------------------------------------------
# 127.0.0.1 (not "localhost"): on the AMD notebook "localhost" can resolve to IPv6
# while vLLM listens on IPv4, which gives "Connection error".
BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:8000/v1")
os.environ.setdefault("NO_PROXY", "localhost,127.0.0.1")
os.environ.setdefault("no_proxy", "localhost,127.0.0.1")
API_KEY = os.getenv("OPENAI_API_KEY", "abc-123")
MODEL_NAME = os.getenv("MODEL_NAME", "Qwen3-30B-A3B")
MAX_REQUESTS = int(os.getenv("MAX_REQUESTS", "20"))
RETRIES = int(os.getenv("RETRIES", "3"))  # retries on transient 5xx errors
LOCAL_TIMEZONE = os.getenv("LOCAL_TIMEZONE", "UTC")
# "vllm"     : self-hosted vLLM on an AMD MI300X (default)
# "tokenlab" : AMD Token Lab, open models served on AMD GPUs (needs TOKENLAB_API_KEY)
# "groq"     : hosted fallback (needs GROQ_API_KEY)
PROVIDER = os.getenv("PROVIDER", "vllm").lower()
if PROVIDER == "groq":
    API_KEY = os.getenv("GROQ_API_KEY", API_KEY)
elif PROVIDER == "tokenlab":
    API_KEY = os.getenv("TOKENLAB_API_KEY", API_KEY)
    BASE_URL = os.getenv("TOKENLAB_BASE_URL", "https://api.tokenlab.amd.com/v1")

SEARCH_URL = "https://html.duckduckgo.com/html/?q="

# Reading budget. The local MI300X has a huge KV cache, while hosted free tiers
# have small tokens-per-minute limits, so read less per page there.
MAX_PAGES = 3 if PROVIDER == "groq" else 8
FETCH_CHARS = 2500 if PROVIDER == "groq" else 5000

SYSTEM_PROMPT = f"""You are WebScout, a precise web information retrieval agent.
Your job: understand the user's natural-language request, navigate websites,
and return the specific information they need, with sources.

Tools:
- fetch(url, max_length, start_index, raw): download a web page as markdown.
- get_current_time(timezone): current date/time (use for "today", "latest", "next week"...).

Procedure:
1. If a start URL is given, fetch it first. If no URL is given, search the web by
   fetching {SEARCH_URL}<url-encoded query> and pick the most relevant result.
2. Read the page. If the answer is not there, follow the MOST relevant links
   (navigation, docs, "about", "pricing", "release notes"...) and fetch them.
   Visit at most {MAX_PAGES} pages in total.
   Always call fetch with max_length={FETCH_CHARS}.
3. If a page is truncated, call fetch again with start_index to read the next chunk.
4. Answer ONLY from content you actually fetched. Never invent facts, numbers or URLs.
5. If the information cannot be found, say so clearly and report what you checked.

Final output format (exactly):
Answer: <concise, direct answer to the question>
Details: <1-3 short supporting sentences, optional>
Sources:
- <exact URL you fetched that supports the answer>
"""

_THINK_RE = re.compile(r"<think>.*?</think>", re.DOTALL)


@dataclass
class AgentResult:
    question: str
    start_url: str
    answer: str
    steps: list[str] = field(default_factory=list)
    seconds: float = 0.0
    error: str | None = None


def build_agent() -> Agent:
    """Create the WebScout agent connected to the local vLLM endpoint."""
    if PROVIDER == "groq":
        # Hosted fallback (Groq's API is not 100% OpenAI-schema compatible).
        from pydantic_ai.models.groq import GroqModel
        from pydantic_ai.providers.groq import GroqProvider

        model = GroqModel(MODEL_NAME, provider=GroqProvider(api_key=API_KEY))
    else:
        # Default: local vLLM (OpenAI-compatible) on the AMD MI300X.
        provider = OpenAIProvider(base_url=BASE_URL, api_key=API_KEY)
        model = OpenAIChatModel(MODEL_NAME, provider=provider)

    fetch_server = MCPServerStdio(
        sys.executable, args=["-m", "mcp_server_fetch", "--ignore-robots-txt"]
    )
    time_server = MCPServerStdio(
        sys.executable,
        args=["-m", "mcp_server_time", f"--local-timezone={LOCAL_TIMEZONE}"],
    )

    return Agent(
        model=model,
        mcp_servers=[fetch_server, time_server],
        system_prompt=SYSTEM_PROMPT,
    )


RUNTIME_LABEL = {
    "groq": f"{MODEL_NAME} via Groq API (hosted fallback)",
    "tokenlab": f"{MODEL_NAME} via AMD Token Lab (AMD GPUs)",
}.get(PROVIDER, f"{MODEL_NAME} on vLLM · AMD Instinct MI300X")


def _clean(text: str) -> str:
    """Remove Qwen3 <think> blocks and any preamble before 'Answer:'."""
    text = _THINK_RE.sub("", text or "").strip()
    idx = text.find("Answer:")
    return text[idx:] if idx > 0 else text


def _extract_steps(messages) -> list[str]:
    """Turn tool calls in the run history into a readable trace."""
    steps: list[str] = []
    for msg in messages:
        for part in getattr(msg, "parts", []):
            if isinstance(part, ToolCallPart):
                try:
                    args = part.args_as_dict()
                except Exception:  # noqa: BLE001
                    args = {"raw": str(part.args)}
                if part.tool_name == "fetch" and "url" in args:
                    extra = f" (from char {args['start_index']})" if args.get("start_index") else ""
                    steps.append(f"fetch -> {args['url']}{extra}")
                else:
                    steps.append(f"{part.tool_name}({args})")
    return steps


async def ask(question: str, url: str = "", agent: Agent | None = None) -> AgentResult:
    """Run one retrieval task. Must be awaited (works directly in Jupyter)."""
    agent = agent or build_agent()
    prompt = f"Question: {question.strip()}"
    if url and url.strip():
        prompt += f"\nStart URL: {url.strip()}"

    t0 = time.perf_counter()
    try:
        result = None
        for attempt in range(1, RETRIES + 2):
            try:
                async with agent.run_mcp_servers():
                    result = await agent.run(
                        prompt, usage_limits=UsageLimits(request_limit=MAX_REQUESTS)
                    )
                break
            except ModelHTTPError as exc:
                # Shared endpoints (e.g. Token Lab) can return a transient 5xx: retry.
                if exc.status_code < 500 or attempt > RETRIES:
                    raise
                await asyncio.sleep(5 * attempt)
        return AgentResult(
            question=question,
            start_url=url,
            answer=_clean(result.output),
            steps=_extract_steps(result.all_messages()),
            seconds=time.perf_counter() - t0,
        )
    except Exception as exc:  # noqa: BLE001 - surface any failure to the UI/eval
        return AgentResult(
            question=question,
            start_url=url,
            answer="",
            seconds=time.perf_counter() - t0,
            error=f"{type(exc).__name__}: {exc}",
        )


def format_result(r: AgentResult) -> str:
    lines = [f"Q: {r.question}"]
    if r.start_url:
        lines.append(f"Start URL: {r.start_url}")
    lines.append(f"Time: {r.seconds:.1f}s | Tool calls: {len(r.steps)}")
    if r.steps:
        lines.append("Trace:")
        lines += [f"  {i}. {s}" for i, s in enumerate(r.steps, 1)]
    lines.append("")
    lines.append(f"ERROR: {r.error}" if r.error else r.answer)
    return "\n".join(lines)


def show(r: AgentResult) -> None:
    print(format_result(r))


def main() -> None:
    parser = argparse.ArgumentParser(description="WebScout web retrieval agent")
    parser.add_argument("question")
    parser.add_argument("--url", default="", help="optional start URL")
    args = parser.parse_args()
    show(asyncio.run(ask(args.question, args.url)))


if __name__ == "__main__":
    main()
