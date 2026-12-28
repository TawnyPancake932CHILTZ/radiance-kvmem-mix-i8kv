# EXPERIMENT_REPORT

This is the prose report for the **tested Radiance 2.2/2.9 mixed experiment**. Hashes and per-test commit mapping are in [MIX_FREEZE.md](MIX_FREEZE.md). Raw JSON/logs are under [data/](data/README.md).

## 1. Question and constraints

Can a 16 GB RX 7800 XT on Windows run Qwen4-35B-A3B IQ4R-V4 with useful long context by combining:

1. Radiance 2.9.0 + native Windows port + DFlash2-7 + i8 KV (fast short/medium context baseline);
2. KVMem 0.21 eviction/replay (originally targeting Radiance 2.2.0) to extend logical context beyond the native/ VRAM budget;
3. later: prefix cache + a limited observer issue-ahead fast path.

The experiment is not a claim that KVMem is faster than the baseline. It asks whether the long-context capability can be made real, and what it costs.

Hardware/software of the tested lab:

- RX 7800 XT, 16 GB, gfx1101; Windows 11 build 26200; AMD CPU; **31.9 GB RAM**.
- ROCm/HIP SDK 10.1.0-gfx110x, Visual Studio 2022 Build Tools, CMake 4.5.2, Ninja 1.13.2, Python 3.12 venv.
- Qwen4-35B-A3B IQ4R-V4 DF2 container, **43,512,446,976 bytes**, SHA256 `42C97CE4...`.
- Tested mix: Radiance `1902525`, KVMem `b589ab1`; KVMem budget 24576, block 128, replay 512, query 256, q-replay 512, sink 128, recent 256; host cache 2048 MiB, SSD 8192 MiB; **cache-sessions=1**; **RAD_KVMEM_PIPE=1**; max-model-len 98304; batch 256; host pool 8192, host headroom 4096, GPU headroom 1024.

## 2. Prompts and synthetic data

The four A/B prompts (also in `scripts/kvmem_ab_bench.py`):

- `SKY_Q`: “Write a concise paragraph of about 120 words explaining why the sky is blue. Do not use markdown.”
- `CPU_Q`: “请帮我总结一下intel与amd的cpu发展历史，并且根据年划分，具体列出哪年发生了什么事，并且列出那年的双方的架构发行，还要标注起到什么影响，谢谢”
- `FILLER`: `"The quick brown fox jumps over the lazy dog. "` repeated 1500 times (~15K tokens), 1900 times (~19K), or 8850 times (~90K), followed by the question.
- Clean CPU case: 56-token Chinese prompt asking for a concise timeline of Intel/AMD CPU history within ~600 Chinese characters.

**Synthetic test data:** the facts string

`项目代号：COBALT-LANTERN-5827。预算上限：4862 元。项目负责人：林博士。交付日期：2027-03-19。`

was invented by the test harness only for early-fact retrieval. It is not from any real project or external source. It is marked synthetic in the JSON evidence.

90K early-fact prompt: a ~360-token preface, the synthetic facts at ~token 400 (outside the 128-token sink), then ~8850 `FILLER` repeats, then:

“Question: According to the project handover record at the very beginning of this message, what are the project codename, budget cap, and project lead? Reply exactly in the form CODE|BUDGET|LEAD and nothing else.”

Earlier needle tests used a synthetic 4-digit passcode `8472` embedded in filler; those were run on earlier builds and are reported separately, not as tested-mix results.

Prefix continuation test: the 15,047-token `FILLER` + `SKY_Q` prompt, then a 90-token assistant reply, then a second user message: “Now add one short sentence about why violet is not the color of the sky.”

Long reasoning test: 15,061-token `FILLER` + `CPU_Q`, `reasoning_effort=high`, `temperature=0.6`, `max_tokens=4500` (or 1600 in A/B).

Earlier 6500-token pressure tests (not the tested mix): 19K `FILLER` + `CPU_Q`; turn 1 `max_tokens=256` high; turn 2 appends the assistant reply and asks: “请继续更详细地按年代展开，重点说明各年双方的新架构、关键产品和影响。” One run had both turns high (prefix hit); another had turn 1 none/turn 2 high (prefix miss).

## 3. Baseline and KVMem A/B

| Case | Baseline (no KVMem, 64K) | Earlier KVMem budget24576 | Tested mix (`b589ab1`) |
|---|---:|---:|---:|
| short prose (46 prompt) | 35.0 tok/s | 28.5 | **31.3** |
| 15K prose (15,047 prompt) | 45.4 | 30.9 | **33.2** |
| 15K reasoning (1600, high) | 44.8 | 29.7 | **34.0** |
| clean CPU (56 prompt) | 39.1 | 25.4 | **33.5** |

- Baseline `ab-baseline.json`; earlier KVMem `ab-kvmem-budget24576.json`; tested mix `ab-mix-tested.json`.
- 15K prefill was not a regression: KVMem ~686–710 tok/s vs baseline 538–542 tok/s. The cost is decode / observer synchronization.
- The baseline is still faster for prompts that fit within its 64K context. For practical use, prefer baseline ≤64K.
- Tested-mix A/B ran with `cache-sessions=1`, budget 24576, `RAD_KVMEM_PIPE=1`. Earlier KVMem numbers were from a different build and `cache-sessions=0`; do not treat them as one controlled dataset.

## 4. Long context and retrieval

Earlier 90K needle results (synthetic passcode `8472`, earlier builds):

| Test | TTFT | prefill | decode | selection |
|---|---:|---:|---:|---|
| 4,557 needle no DFlash | 9.83 s | 463.7 | 9.74 | rounds 6 spill 14 restore 8 |
| 4,557 needle DFlash2-7 | 8.41 s | 542.0 | 18.2 | rounds 6 spill 10 restore 6 |
| 9,057 needle DFlash2-7 | 15.38 s | 589.0 | 15.3 | rounds 23 spill 48 restore 8 |
| 90,057 needle, budget 3584 | 126.72 s | 710.7 | 19.9 | rounds 340 spill 681 restore 9 |
| 90,057 needle, budget 24576 | 176.83 s | 509.3 | 17.7 | rounds 258 spill 618 restore 110 |

Tested mix 90K early-fact (`data/test-early90k-mix-tested.json`):

- prompt 89,161; max_tokens 64; temp 0; reasoning none; cache-sessions=1.
- Answer correctly listed `COBALT-LANTERN-5827`, `4862 元`, `林博士`.
- TTFT **177.1 s**, decode **35.8 tok/s** (64 tokens), `finish=length`.
- `KVMEM_SELECTION_SUMMARY rounds=254 spill=597 restore=95`.

The 90K result is a single-sample retrieval test; it proves the long-context path can work at 96K logical capacity, not that every long-context task is correct.

## 5. 4500-token CPU reasoning

- Budget 3584 (earlier): the 4500-token tail showed numeric degeneration (`0.0000000000? Hmm`); baseline tail was coherent.
- Budget 24576 (earlier): tail coherent; decode 31.8 tok/s. A baseline 4500 run measured 52.8 tok/s (different prefix-cache state; reference only).
- Tested mix (`data/ab-mix-tested-4500.json`): `finish=length`, 4500 reasoning tokens, decode **38.3 tok/s**, `rounds=0`, tail coherent in the sampled output.
- A separate actual DSH run (prompt 15,378, gen 714) got **20.9 tok/s** with `rounds=0` and cache 0; a 19K-prompt DSH tool call/answer got 33.9–56.7 tok/s with prefix hit. Decode speed varies heavily with content and DFlash acceptance.

## 6. Prefix cache

Root problems/fixes:

1. `snapshot omitted native pages` / `snapshot does not cover the native execution view`: Qwen4's auxiliary `kv_qsa_bkey` native group was in lease tables but not in `NativeMemory`'s managed page snapshot. `PrefixLease::bind_capture` now synthesizes capture blocks for leftover native pages from its own tables.
2. Prefix restore page-allocation failure: restore recalls expert-slab loans before per-page reservations.
3. Strict continuation: `PrefixLease::matches` requires the new prompt to be a strictly longer continuation; identical prompts do not hit.

Tested mix continuation (`data/test-prefix-continuation-mix-tested.json`):

- prompt 15,047 → continuation prompt 15,165; `cached_tokens=15040`.
- TTFT **21.6 s → 1.18 s**; decode **99.3 tok/s** over 80 tokens (short continuation).
- `KVMEM_PREFIX_RESUME exact_prefix=1`; `KVMEM_PREFIX_RESTORE bytes=164838400`.

An earlier 19K continuation at 19,094 did not hit because turn 1/turn 2 `reasoning_effort` differed (none vs high), changing the template prefix; that was a prefix miss, not a crash.

## 7. Observer pipeline (limited fast path)

Phase timing on a 15K reasoning decode (earlier build, `-vv`):

```
step decode: 81.4 ms = plan 0.04 begin 0.01 build 0.00 pre 0.01 ranks 8.29
save 0.00 collect 71.19 commit 1.84 draft 0.04 (mean/128)
```

- Host-side observer commit/statistics was ~1.85 ms; the dominant cost was GPU wait (`collect` 71 ms) and the observer disabling issue-ahead.
- KVMem `StatisticsObserver` has a **captureless decode fast path** when `RAD_KVMEM_PIPE=1` and the next verify step stays below the pressure threshold: skip all K/attention capture, skip the `drain_ranks` full-stream sync for that step, and allow the engine's `issue_ahead` before `collect()`.
- Ahead plans carry `e.dev=true` and upper-bound `ctx_len`; `begin` accepts that geometry, prepares step tokens without capture, and `collect` accepts the append with empty observations.
- At pressure/budget it falls back to normal capture. Full pressure-step pipelining is not implemented.
- Attention-capture gating alone (before pipeline) measured 30.7 vs 29.7–33.0 tok/s — noise; reverted. DRY 0.8 also did not solve repetition and was reverted.

Bug timeline:

- **Headroom off-by-one (`ed4da06`)**: `can_issue_ahead` reserved one `max_rows_`, but next `begin` checks verify rows + one more `max_rows_`; at the 24.5K boundary the worker exited with `observer capture required for an already issued ahead step`. Fixed with `current_n_tokens_ + 2*max_rows_`.
- **Ahead fallback (`70d708a`)**: if an ahead step still needs capture, log `KVMEM_PIPE_DEGRADED` and continue captureless for that step instead of aborting; add `KVMEM_PREFIX_SKIP` diagnostics.
- **Streaming abort (`b589ab1`)**: after `finish=abort`, the already-issued ahead verify step was promoted once more; `begin` saw `frontier_ - prompt.size() == output.size()` and failed with `target has not consumed the emitted tail`, killing the worker. Now logs `KVMEM_AHEAD_STALE`, skips capture, and `collect` returns without advancing state. Tested on tested mix: abort at 36 tokens, subsequent request returned `AFTER_ABORT_OK`, worker stayed ready.

## 8. Repetition finding

A 6500-token high-reasoning run that crossed budget with a prefix hit (`data/test-prefix-pressure-high.json`, earlier build) completed with `rounds=4 spill=6`, no crash, but the tail showed semantic repetition:

> “Hector Ruiz / no / Hector Ruiz …” rumination, then continued.

- Duplicate-line and 40-character chunk counts were 0 (it spans lines and paraphrases), so exact-match counters missed it.
- DRY 0.8 (`--dry-multiplier 0.8 --dry-base 1.75 --dry-allowed-length 2 --dry-penalty-last-n -1`) did not remove it; the tail moved to a “Phenom announced / Phenom launched” loop. DRY was reverted.
- This is model-level long-reasoning degeneration, not a crash; a real semantic loop guard/abort or reasoning-budget cap is an open patch.

**Tested-mix follow-up (`data/test-mix-tested-pressure-high-6500.json`, 2026-12-29):** repeated the joint high/high 19K → 6500 run on `b589ab1` + `1902525`. Prefix hit `19008`, TTFT 1.0 s, decode 39.0 tok/s, `finish=length`, `rounds=4 spill=6`. The specific “Hector Ruiz” term did not appear (0 occurrences) and duplicate lines/40-char chunks were 0; however the tail still showed factual drift and formulaic “Also…” list repetition. This is one sample: the earlier loop was not reproduced in this form, but repetition is **not** proven fixed; loop guard remains open and the 6500 result should be reported as a single rerun.

## 9. What failed / what was learned

- The “just bump the version” assumption was wrong: 2.9 vs 2.2 differ in observer lifecycle, KV layout, Qwen4 aux QSA, DFlash accepted state, scheduler holds. The working mix is a hybrid, not a clean 2.9 port.
- KVMem helps context length but costs decode speed; baseline remains faster ≤64K.
- 32K context was too short; 90K/96K works but TTFT is ~3 min.
- AI assistance was essential for cross-repo porting, but long debugging produced repeated hypotheses, false “fixed” claims, version confusion, and fix loops. Logs, minimal repros, and rollbackable commits are the guardrails.
- A clean Radiance 2.9 port is a separate second-stage project. It must be built/tested separately; mix results do not transfer.

## 10. Evidence map

- Tested mix A/B: `data/ab-mix-tested.json`
- 90K early fact: `data/test-early90k-mix-tested.json`
- 4500 reasoning: `data/ab-mix-tested-4500.json`
- Prefix continuation: `data/test-prefix-continuation-mix-tested.json`
- Tested-mix log: `data/logs/mix-tested-2026-12-28.stderr.log`
- Earlier baseline: `data/ab-baseline.json`
- Earlier KVMem/pipeline/pressure/DRY: `data/ab-kvmem-*.json`, `data/test-prefix-pressure*.json`
- Exact hashes/config/commits: `MIX_FREEZE.md`

## 11. Open work

- semantic repetition loop guard / reasoning-budget cap;
- captureless ahead between selection rounds / full pressure pipeline;
- DFlash adaptive depth (`--draft-depth adaptive`, `--draft-depth-stop`, `--draft-min-accept`) and acceptance profiling;
- SSD-only benchmark; multi-run statistical benchmarking; other GPUs/platforms;
- clean Radiance 2.9 port and upstream PR/RFC split;
- revalidate cleanup candidate `45fbb4c` or drop it.
