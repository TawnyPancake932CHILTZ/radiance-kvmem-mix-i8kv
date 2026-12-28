"""A/B benchmark for the Radiance 2.9 KVMem port.

Usage: python kvmem_ab_bench.py <base_url> <label>

Runs the same four requests against whichever worker is listening at base_url
(KVMem :18652 or the no-KVMem baseline :18650), records the full response and
timings into logs/ab-<label>.json, and prints a compact table.
"""
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(os.environ.get("KVMEM_LAB", r"H:\radiance-kvmem"))
FILLER = "The quick brown fox jumps over the lazy dog. "
CPU_Q = ("请帮我总结一下intel与amd的cpu发展历史，并且根据年划分，具体列出哪年发生了什么事，"
         "并且列出那年的双方的架构发行，还要标注起到什么影响，谢谢")
SKY_Q = ("Write a concise paragraph of about 120 words explaining why the sky is blue. "
         "Do not use markdown.")

CASES = [
    ("short_prose", "none", 220, SKY_Q),
    ("long_prose_15k", "none", 220, FILLER * 1500 + "\n\n" + SKY_Q),
    ("long_reason_cpu_15k", "high", 1600, FILLER * 1500 + "\n\n" + CPU_Q),
    ("clean_cpu_none", "none", 1400,
     "请用简洁的要点，总结 Intel 与 AMD CPU 的发展历史，按年代说明关键产品、架构和影响。控制在 600 字以内。"),
]


def post(base, payload, timeout=600):
    req = urllib.request.Request(
        base.rstrip("/") + "/v1/chat/completions",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as res:
        return json.loads(res.read().decode("utf-8"))


def repetition_score(text):
    """Cheap signal for the failure mode: repeated short comma-separated tokens."""
    tokens = [t.strip() for t in text.replace("\n", " ").split(",") if t.strip()]
    if len(tokens) < 20:
        return 0.0
    counts = {}
    for t in tokens:
        counts[t] = counts.get(t, 0) + 1
    return max(counts.values()) / len(tokens)


def main():
    import sys
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    base, label = sys.argv[1], sys.argv[2]
    out = {"base": base, "label": label, "started": time.strftime("%Y-%m-%d %H:%M:%S"), "cases": []}
    dest = ROOT / "logs" / f"ab-{label}.json"
    for name, effort, max_tokens, content in CASES:
        payload = {
            "model": "qwen4-35b-a3b-iq4r",
            "messages": [{"role": "user", "content": content}],
            "max_tokens": max_tokens,
            "temperature": 0.6,
            "reasoning_effort": effort,
            "stream": False,
        }
        t0 = time.time()
        entry = {"name": name, "effort": effort, "max_tokens": max_tokens}
        try:
            data = post(base, payload)
            dt = time.time() - t0
            choice = (data.get("choices") or [{}])[0]
            msg = choice.get("message") or {}
            content_out = msg.get("content") or ""
            reasoning = msg.get("reasoning_content") or msg.get("reasoning") or ""
            usage = data.get("usage", {})
            timings = data.get("timings", {})
            entry.update({
                "ok": True,
                "wall_s": round(dt, 2),
                "finish_reason": choice.get("finish_reason"),
                "usage": usage,
                "timings": timings,
                "content_len": len(content_out),
                "reasoning_len": len(reasoning),
                "repetition_score": round(repetition_score(content_out), 3),
                "content_head": content_out[:500],
                "content_tail": content_out[-400:],
                "reasoning_head": reasoning[:500],
                "reasoning_tail": reasoning[-400:],
            })
            print(f"[{label}] {name}: wall={dt:.1f}s finish={choice.get('finish_reason')} "
                  f"prompt={usage.get('prompt_tokens')} out={usage.get('completion_tokens')} "
                  f"reason={usage.get('completion_tokens_details', {}).get('reasoning_tokens')} "
                  f"ttft={timings.get('ttft_ms')} prefill={timings.get('prompt_per_second')} "
                  f"decode={timings.get('predicted_per_second')} "
                  f"draft={timings.get('draft_n')}/{timings.get('draft_n_accepted')} "
                  f"rep={entry['repetition_score']}", flush=True)
            print(f"  head: {entry['content_head'][:180]!r}", flush=True)
            print(f"  tail: {entry['content_tail'][-160:]!r}", flush=True)
        except Exception as exc:  # keep the run going and record the failure
            entry.update({"ok": False, "wall_s": round(time.time() - t0, 2), "error": repr(exc)})
            print(f"[{label}] {name}: ERROR {exc!r}", flush=True)
        out["cases"].append(entry)
        dest.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
        time.sleep(1.0)
    print("wrote", dest)


if __name__ == "__main__":
    main()
