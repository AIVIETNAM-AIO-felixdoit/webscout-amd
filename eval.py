"""Small benchmark: runs every question in eval_questions.json and writes results.md.

A question passes when every expected keyword appears in the answer (case-insensitive).
Run:  python eval.py
"""

from __future__ import annotations

import asyncio
import json
from pathlib import Path

from web_agent import MODEL_NAME, ask, build_agent, format_result

HERE = Path(__file__).parent


async def main() -> None:
    cases = json.loads((HERE / "eval_questions.json").read_text(encoding="utf-8"))
    agent = build_agent()
    rows, details, passed = [], [], 0

    for i, c in enumerate(cases, 1):
        r = await ask(c["question"], c.get("url", ""), agent)
        ok = not r.error and all(k.lower() in r.answer.lower() for k in c["expect"])
        passed += ok
        print(f"[{i}/{len(cases)}] {'PASS' if ok else 'FAIL'} ({r.seconds:.1f}s) {c['question']}")
        rows.append(
            f"| {i} | {c['question']} | {'yes' if c.get('url') else 'no (search)'} "
            f"| {len(r.steps)} | {r.seconds:.1f}s | {'PASS' if ok else 'FAIL'} |"
        )
        details.append(f"### {i}. {'PASS' if ok else 'FAIL'}\n```\n{format_result(r)}\n```")

    summary = f"**{passed}/{len(cases)} passed** - model `{MODEL_NAME}` served by vLLM on AMD Instinct MI300X"
    md = "\n".join(
        [
            "# WebScout evaluation results",
            "",
            summary,
            "",
            "| # | Question | Start URL | Tool calls | Time | Result |",
            "|---|---|---|---|---|---|",
            *rows,
            "",
            "## Details",
            "",
            *details,
        ]
    )
    (HERE / "results.md").write_text(md, encoding="utf-8")
    print("\n" + summary + "\nSaved results.md")


if __name__ == "__main__":
    asyncio.run(main())
