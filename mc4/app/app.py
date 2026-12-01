#!/usr/bin/env python3
"""WebScout - Mini-Challenge 4 submission (Intelligent Web Information Retrieval).

The harness runs, once per task:

    python3 /app/app.py --find-id find_03 --description "..." --url http://...

and reads /app/output/find_03_output.json:

    {"answer": "value only", "source_urls": ["http://page-the-answer-came-from"]}

No answer found -> {"answer": "", "source_urls": []}.

Design:
- The model (Qwen3-1.7B, bf16) ships inside the image at /models/qwen3-1.7b and is
  placed on the AMD GPU explicitly. No network access is needed for the model.
- A small navigation loop: fetch the page, turn the HTML into text plus a numbered
  list of links, then ask the model to either ANSWER from the page or FOLLOW one
  link. It repeats until it has an answer, runs out of pages, or runs out of time.
- A valid (empty) output file is written before anything else, so a crash or a
  timeout still leaves a well-formed result.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from pathlib import Path
from urllib.parse import urldefrag, urljoin, urlparse

OUTPUT_DIR = Path(os.environ.get("MC4_OUTPUT_DIR", "/app/output"))
MODEL_DIR = os.environ.get("MC4_MODEL_DIR", "/models/qwen3-1.7b")
MAX_PAGES = int(os.environ.get("MC4_MAX_PAGES", "6"))
TIME_BUDGET = float(os.environ.get("MC4_TIME_BUDGET", "100"))  # seconds, whole task
PAGE_CHARS = int(os.environ.get("MC4_PAGE_CHARS", "7000"))
MAX_LINKS = int(os.environ.get("MC4_MAX_LINKS", "60"))
FETCH_TIMEOUT = float(os.environ.get("MC4_FETCH_TIMEOUT", "10"))

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

T0 = time.monotonic()


def log(*a) -> None:
    print(f"[{time.monotonic() - T0:6.1f}s]", *a, file=sys.stderr, flush=True)


def write_output(find_id: str, answer: str, urls: list[str]) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUTPUT_DIR / f"{find_id}_output.json"
    tmp = out.with_suffix(".tmp")
    # Written whole, then renamed: the harness never sees a half-written file.
    tmp.write_text(
        json.dumps({"answer": answer, "source_urls": urls}, ensure_ascii=False),
        encoding="utf-8",
    )
    os.replace(tmp, out)


# --------------------------------------------------------------------------- web
def fetch(url: str) -> tuple[str, str, list[tuple[str, str]]]:
    """Return (final_url, page_text, links[(text, absolute_url)])."""
    import requests
    from bs4 import BeautifulSoup

    r = requests.get(
        url,
        timeout=FETCH_TIMEOUT,
        headers={"User-Agent": "Mozilla/5.0 (WebScout MC4 agent)"},
    )
    final_url = r.url
    ctype = r.headers.get("content-type", "")
    if "html" not in ctype and not r.text.lstrip().startswith("<"):
        return final_url, r.text[: PAGE_CHARS * 2], []

    soup = BeautifulSoup(r.content, "html.parser")
    for tag in soup(["script", "style", "noscript", "svg", "iframe"]):
        tag.decompose()

    links: list[tuple[str, str]] = []
    seen: set[str] = set()
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if href.startswith(("javascript:", "mailto:", "tel:", "#")):
            continue
        absu = urldefrag(urljoin(final_url, href))[0]
        if not absu.startswith(("http://", "https://")) or absu in seen:
            continue
        seen.add(absu)
        text = " ".join(a.get_text(" ", strip=True).split())[:80] or urlparse(absu).path
        links.append((text, absu))

    # Tables keep their structure better as "cell | cell" rows.
    for tr in soup.find_all("tr"):
        cells = [" ".join(c.get_text(" ", strip=True).split()) for c in tr.find_all(["td", "th"])]
        tr.replace_with(soup.new_string("\n" + " | ".join(cells) + "\n"))

    title = soup.title.get_text(strip=True) if soup.title else ""
    text = soup.get_text("\n", strip=True)
    text = re.sub(r"\n{2,}", "\n", text)
    if title:
        text = f"TITLE: {title}\n{text}"
    return final_url, text, links


def rank_links(links: list[tuple[str, str]], base: str, task: str) -> list[tuple[str, str]]:
    """Same-site links first, then by word overlap with the task."""
    host = urlparse(base).netloc
    words = {w for w in re.findall(r"[a-z0-9]{3,}", task.lower())}

    def score(item):
        text, url = item
        same = urlparse(url).netloc == host
        hay = (text + " " + url).lower()
        overlap = sum(1 for w in words if w in hay)
        return (not same, -overlap)

    return sorted(links, key=score)[:MAX_LINKS]


# ------------------------------------------------------------------------- model
class LLM:
    def __init__(self) -> None:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self.torch = torch
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        dtype = torch.bfloat16 if self.device.type == "cuda" else torch.float32
        log("loading model on", self.device)
        self.tok = AutoTokenizer.from_pretrained(MODEL_DIR, local_files_only=True)
        self.model = AutoModelForCausalLM.from_pretrained(
            MODEL_DIR, dtype=dtype, local_files_only=True
        ).to(self.device)
        self.model.eval()
        log("model ready")

    def chat(self, system: str, user: str, max_new_tokens: int = 160) -> str:
        msgs = [{"role": "system", "content": system}, {"role": "user", "content": user}]
        try:
            prompt = self.tok.apply_chat_template(
                msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False
            )
        except TypeError:
            prompt = self.tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        ids = self.tok(prompt, return_tensors="pt").to(self.device)
        with self.torch.no_grad():
            out = self.model.generate(
                **ids,
                max_new_tokens=max_new_tokens,
                do_sample=False,
                pad_token_id=self.tok.eos_token_id,
            )
        text = self.tok.decode(out[0][ids["input_ids"].shape[1]:], skip_special_tokens=True)
        return re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()


SYSTEM = """You are a precise web information retrieval agent.
You are given a TASK, the text of the CURRENT PAGE and a numbered list of LINKS on it.
Decide ONE action and reply with a single JSON object, nothing else:
- If the current page contains the answer:
  {"action": "answer", "answer": "<the value only, as short as possible>"}
- Otherwise, if one link is likely to lead to the answer:
  {"action": "follow", "link": <link number>}
- If the answer cannot be found:
  {"action": "give_up"}
Rules: answer ONLY from the page text, never from memory. The answer must be the bare
value (a number, name, date, price...), keeping qualifiers that are part of the value
(e.g. "Q3 FY27", "$49/month"), without any explanation.
Give exactly what the task asks for and nothing more: if it asks for a year, reply
with the year only ("1991", not "20 February 1991"); if it asks for a name, only the name."""


def parse_action(text: str) -> dict:
    m = re.search(r"\{.*\}", text, flags=re.S)
    if m:
        try:
            return json.loads(m.group(0))
        except json.JSONDecodeError:
            pass
        # Small models sometimes emit single quotes.
        try:
            return json.loads(m.group(0).replace("'", '"'))
        except json.JSONDecodeError:
            pass
    m = re.search(r'"?answer"?\s*:\s*"([^"]+)"', text)
    if m:
        return {"action": "answer", "answer": m.group(1)}
    m = re.search(r'"?link"?\s*:\s*(\d+)', text)
    if m:
        return {"action": "follow", "link": int(m.group(1))}
    return {"action": "give_up"}


def clean_answer(ans: str) -> str:
    ans = str(ans).strip().strip('"').strip()
    ans = re.sub(r"^(the answer is|answer:)\s*", "", ans, flags=re.I)
    return ans.rstrip(".").strip()


# -------------------------------------------------------------------------- loop
def solve(task: str, start_url: str) -> tuple[str, list[str]]:
    if not start_url:
        m = re.search(r"https?://\S+", task)
        start_url = m.group(0).rstrip(").,") if m else ""
    if not start_url:
        log("no start URL; cannot browse offline")
        return "", []

    llm = None
    queue = [start_url]
    visited: set[str] = set()
    pages = 0

    while queue and pages < MAX_PAGES and time.monotonic() - T0 < TIME_BUDGET:
        url = queue.pop(0)
        if url in visited:
            continue
        visited.add(url)
        try:
            final_url, text, links = fetch(url)
        except Exception as exc:  # noqa: BLE001 - one bad page must not end the task
            log("fetch failed", url, exc)
            continue
        visited.add(final_url)
        pages += 1
        links = [l for l in rank_links(links, final_url, task) if l[1] not in visited]

        # Read long pages chunk by chunk before giving up on them.
        chunks = [text[i : i + PAGE_CHARS] for i in range(0, max(len(text), 1), PAGE_CHARS)][:3]
        follow_choice = None
        for ci, chunk in enumerate(chunks):
            if time.monotonic() - T0 > TIME_BUDGET:
                break
            link_list = "\n".join(f"[{i}] {t} -> {u}" for i, (t, u) in enumerate(links)) or "(none)"
            user = (
                f"TASK: {task}\n\nCURRENT PAGE: {final_url} (part {ci + 1}/{len(chunks)})\n"
                f"---\n{chunk}\n---\n\nLINKS:\n{link_list}"
            )
            if llm is None:
                llm = LLM()  # loaded after the first page is in hand
            act = parse_action(llm.chat(SYSTEM, user))
            log("page", pages, "chunk", ci + 1, "->", act)
            if act.get("action") == "answer" and clean_answer(act.get("answer", "")):
                return clean_answer(act["answer"]), [final_url]
            if act.get("action") == "follow" and follow_choice is None:
                try:
                    follow_choice = int(act.get("link"))
                except (TypeError, ValueError):
                    pass
        if follow_choice is not None and 0 <= follow_choice < len(links):
            queue.insert(0, links[follow_choice][1])
        # Keep a couple of fallbacks so a bad pick does not end the search.
        for _, u in links[:2]:
            if u not in visited and u not in queue:
                queue.append(u)

    return "", []


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--find-id", required=True)
    ap.add_argument("--description", required=True)
    ap.add_argument("--url", default="")
    args = ap.parse_args()

    write_output(args.find_id, "", [])  # always leave a valid file
    try:
        answer, urls = solve(args.description, args.url)
    except Exception as exc:  # noqa: BLE001
        log("error:", type(exc).__name__, exc)
        answer, urls = "", []
    write_output(args.find_id, answer, urls if answer else [])
    log("done:", answer, urls)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
