# MIX_FREEZE — Radiance 2.2/2.9 + KVMem 0.21.0 / v0.1.0-mix-exp
> **混合成分量化 / Composition:** 文件级 94.8% 与 clean 2.9 逐字节一致；文本行级 99.6% 与 clean 2.9 相同；2.2 独有 0.0%、混合特有 0.4%。详见 [MIX_COMPOSITION.md](MIX_COMPOSITION.md)。


> **版本号说明 / Version naming:** **`Radiance 2.2/2.9 + KVMem 0.21.0 / v0.1.0-mix-exp`** — 原始组件版本在前，混合实验版本号在斜杠后。`v0.1.0-mix-exp` 是本结果仓的实验发布号，不是 KVMem / Radiance 版本号；KVMem 为 **0.21.0**（上游 `kvmem/kvmem` master `10c1292` 的本地适配分支 `b589ab1`；上游最新官方 release 为 `v0.20.poly2`）；Radiance 是 2.2.0 上游树 + 2.9.0 Windows port 的混合。

> **社区个人实验版本（非官方）**：本文件固定的是一个个人社区实验版本的组合与证据，不是 AMD / Radiance / KVMem / Qwen 官方发布，未经官方审核或官方测试；请勿用于生产、隐私或重要数据场景，不承诺维护或支持。
> **Personal community experiment — unofficial; not for production; no maintenance or support guaranteed.**

This file pins the exact state and evidence for the **tested mixed experiment**. It does not describe a clean Radiance 2.9 port.

## Fixed combination

Use commits/tags, not moving branch names.

| Item | URL | Branch | Commit | Tree |
|---|---|---|---|---|
| Radiance mix (fork placeholder) | `https://github.com/TawnyPancake932CHILTZ/AI_radiance` | `exp/2.2-2.9-mix-i8kv` | `1902525aa013bfbdf9c3af95270cad8c5eb0f2c0` | `49fd198affb3d86aff6eecaebe3c5e7d10b4e795` |
| KVMem mix (fork placeholder) | `https://github.com/TawnyPancake932CHILTZ/kvmem` | `exp/radiance-mix-i8-port` | `b589ab1b93d55033dbcef82a54c2f07901d23abc` | `b142a9637744dfba7ef5819c89c885c935854e8c` |
| Results repo | `https://github.com/TawnyPancake932CHILTZ/radiance-kvmem-mix-i8kv` | `main` | see tag `v0.1.0-mix-exp` | git tree of the tag |
| Tag | `v0.1.0-mix-exp` | — | annotated/lightweight tag on the tested mix and results commit | — |

Owner is `TawnyPancake932CHILTZ` (forks are pushed from this account). Upstream bases: see [PROVENANCE.md](PROVENANCE.md).

**Clean 2.9 port (second stage, not tested, not part of this freeze):**
`experiments/radiance-2.9-clean`, branch `port/radiance-2.9-i8` @ `b71a7dc55edd407c7a502b0ddc3d42e7ed3f3778`, tree `161a7969678e416f06f309469969bd078ec420f5`.
It is based on real `AI_radiance windows-port-2.9 @ 258422e` + gfx1101 fixes. **No mix result applies to it.**

**Cleanup candidate, not part of this freeze:**
KVMem `exp/mix-cleanup-candidate` @ `45fbb4c2ab60886cb4d6168547635347897b8d22`, tree `88b8f9ca1a54bbceb9779563e049159a275c43da`.
It deduplicates decode sample preparation, was built, but not revalidated; do not use `b589ab1` results for it.

## Source snapshots

Created with `git archive --format=tar.gz` at the frozen commits.

| File | Bytes | SHA256 |
|---|---:|---|
| `snapshots/radiance-mix-i8kv-1902525.tar.gz` | 80570918 | `42f10a90000eddcd74fe17088577628862349c5b9a1bd4bf3675265c7252babb` |
| `snapshots/kvmem-mix-i8-port-b589ab1.tar.gz` | 15015883 | `84ac83b1cf2689cf68b49126b26dd7c731661da35da36f7df36a079d2b56c24e` |

`snapshots/SHA256SUMS` is included. Tarballs are the first-choice delivery when a Git fork is unavailable; patch series in `patches/` are supplemental and **not** a guaranteed standalone replay of the mixed history.

## Tested build artifacts (tested mix build)

| Artifact | Bytes | mtime (UTC) | SHA256 |
|---|---:|---|---|
| `bin/radiance-kvmem-server.exe` | 23153152 | 2026-12-28T15:56:22Z | `73F109E561C19EC16BDBE6AC913D0E8EAE230CB97DBF37C6AC547C53F959D19C` |
| `radiance_home/kernels/libr3d.dll` | 42668544 | 2026-12-28T10:20:15Z | `E936F46F78864DA8A7A863697EB0719BEE2CF3EB44AD3969650704F8570156EB` |
| `radiance_home/kernels/libgeneric.dll` | 12810752 | 2026-12-28T08:42:01Z | `EE05F471189446F289E6AE4E32FC4A95E28EAB7353435DF2D4DA8E91DDECB443` |
| `radiance_home/kernels/libref.dll` | 3034624 | 2026-12-28T08:38:57Z | `5FB2A41AD23B4D0C94A3E470E80DB17C1EC0F960D208C6AC507FF5022D2D11C6` |
| `radiance_home/quantizers/libquant.dll` | 2594304 | 2026-12-28T08:38:58Z | `1A5F7B91DC682C6CA5BBCAEEF295EB125CE0E9B726CE2FF64D6BA29A7289A2DF` |
| `radiance_home/architectures/qwen4exp_fp8.dll` | 21961216 | 2026-12-28T08:42:46Z | `3D760B67C3A0498A3ADE6560A187007FF356079797DD6CCE51C651E746CBE062` |
| `configs/qwen4-35b-a3b-iq4r-kvmem.yaml` (lab copy) | 1167 | 2026-12-28T13:34:54Z | `49E6BDF93F8771ABC49193E18B82069CDFC1459EB1FF30E849FF99CBF0AD0FD0` |
| model `qwen4-35b-a3b-iq4r-v4-df2-1215.rad` | 43512446976 | 2026-12-27T16:45:40Z | `42C97CE4664D49C44579F32807631CF003EE82DC49C9C21DE20C72CED1739F3D` |

The `.exe` hash is from the final tested-mix rebuild (`20:56 +08:00` = `15:56Z`, 2026-12-28). Model weights are not included in this repo.

Logs copied (sanitized) to `data/logs/`:
- `mix-tested-2026-12-28.stderr.log` — SHA256 `cc10f59c58fbbd955e032839ec3963791adf1eb4d784d4875420420397a38d5d`
- `mix-tested-2026-12-28-build.log` — SHA256 `3bc25912c30bab70c51a69cb8f1cd026a9aa019d82ef335930498fc5ea98c8f9`

## Active configuration for tested-mix results

| Setting | Value |
|---|---|
| GPU | RX 7800 XT 16 GB, gfx1101, Windows 11 (22H2-class, build 26200), 31.9 GB RAM |
| Model | Qwen4-35B-A3B IQ4R-V4 DF2, 43,512,446,976 bytes |
| KV cache / state | i8 KV, f32 state |
| max-model-len | 98304 (96K logical) |
| max-num-batched-tokens | 256 |
| host pool / headroom | 8192 MiB / 4096 MiB |
| GPU headroom | 1024 MiB |
| DFlash | DFlash2-7 (`num-speculative-tokens=7`, `draft-window fixed`) |
| KVMem budget / block / replay / query / q-replay | 24576 / 128 / 512 / 256 / 512 |
| KVMem sink / recent | 128 / 256 |
| KVMem cache-sessions | **1** (prefix cache enabled) |
| KVMem host cache / SSD | 2048 MiB / 8192 MiB, SSD enabled |
| Observer pipeline | `RAD_KVMEM_PIPE=1` (set by copied console / manual launch) |

**Do not assume `cache-sessions=0` for this freeze.** The final tested mix runs above used `cache-sessions=1`. Earlier experiments (budget24576 A/B before prefix fix, some 90K/4500 runs) used `cache-sessions=0`; see the per-test mapping below and `data/README.md`. Per-run switches matter.

## Per-test provenance

| Evidence | Build / commit | Config notes |
|---|---|---|
| `data/ab-mix-tested.json` | **tested mix** Radiance 1902525 + KVMem b589ab1 | cache-sessions=1, pipe=1, budget24576 |
| `data/test-early90k-mix-tested.json` | **tested mix** | cache-sessions=1, pipe=1, 89,161 prompt, 64 max tokens |
| `data/ab-mix-tested-4500.json` | **tested mix** | high effort, 15,061 + 4500, rounds=0 |
| `data/test-prefix-continuation-mix-tested.json` | **tested mix** | cached 15040, TTFT 1.18 s |
| abort regression (log only, tested mix) | **tested mix** | `KVMEM_AHEAD_STALE`, subsequent request OK |
| `data/test-mix-tested-pressure-high-6500.json` | **tested mix** | 6500 high, prefix hit 19008, rounds=4 spill=6; no crash; specific Hector loop not reproduced (single sample); tail still drifted/list-like |
| `data/ab-baseline.json` | baseline worker (no KVMem) 64K | baseline 35.0 / 45.4 / 44.8 / 39.1 tok/s |
| `data/ab-kvmem-budget24576.json` | earlier KVMem commit (before pipeline fixes) | cache-sessions=0; earlier speed table |
| `data/ab-kvmem-pipeline-final.json` | earlier pipeline build (not b589ab1) | earlier A/B; do not mix with tested mix results |
| `data/ab-kvmem-pipe-4500.json` | earlier pipeline build (not b589ab1) | earlier 4500 reasoning |
| `data/test-prefix-pressure-high.json` | earlier build (`70d708a` era, not b589ab1) | prefix hit 19008, rounds=4, tail semantic repetition |
| `data/test-prefix-pressure-high-dry.json` | earlier build, DRY 0.8 experiment | repetition persisted differently; DRY reverted |
| `data/test-prefix-pressure6500-fixed.json` | earlier boundary-fix build (`ed4da06` era) | 6500 tokens, rounds=4; cache 0 |

## What was actually validated on the tested mix

1. `kvmem_ab_bench.py` 4 cases: short 31.3, 15K prose 33.2, 15K reasoning 34.0, clean CPU 33.5 tok/s; all `finish` normal, `rep=0.0`.
2. 90K early synthetic fact: correct `COBALT-LANTERN-5827 / 4862 / 林博士`; TTFT 177.1 s; decode 35.8 tok/s (64 tokens); rounds=254 spill=597 restore=95.
3. 15K + 4500 high reasoning: `finish=length`, decode 38.3 tok/s, rounds=0; tail coherent (no numeric loop in sampled tail).
4. Prefix continuation: cached_tokens=15040; TTFT 21.6 s → 1.18 s; decode 99.3 tok/s over 80 tokens.
5. Streaming abort: `finish=abort`; `KVMEM_AHEAD_STALE`; following request OK; worker stayed ready.

**Tested-mix 6500 follow-up:** a single high-reasoning 6500 run crossing budget with prefix hit completed (`rounds=4 spill=6`); exact duplicate lines/chunks=0 and the specific earlier “Hector Ruiz” term did not appear, but the tail still showed factual drift and formulaic “Also…” list repetition. Repetition is not proven fixed; loop guard remains open. **Not validated on the tested mix:** full-pressure pipeline, adaptive DFlash depth, SSD-only, other GPUs/models/platforms.

## Reproduction checklist

- [ ] Check out Radiance `1902525...` and KVMem `b589ab1...` (or extract snapshots and verify SHA256).
- [ ] Verify model SHA256 `42C97CE...` and exact size.
- [ ] Rebuild the exe/runtime with the same toolchain (see DEPLOYMENT.md); binary hashes above are for the lab build.
- [ ] Start worker with `RAD_KVMEM_PIPE=1`, cache-sessions=1, budget=24576; wait for ready.
- [ ] Run short request, A/B, 90K early-fact, prefix continuation; compare with tables above.
- [ ] Do not attribute mix results to `port/radiance-2.9-i8` or to `exp/mix-cleanup-candidate`.

**KVMem compatibility:** this KVMem branch (`exp/radiance-mix-i8-port` @ `b589ab1`) is adapted only to this mixed Radiance tree; see [COMPATIBILITY.md](COMPATIBILITY.md).
