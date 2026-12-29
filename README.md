# Radiance 2.2/2.9 + KVMem 0.21.0 / v0.1.0-mix-exp — mixed experimental build (unofficial)

> ## ⚠️ 社区个人实验版本（非官方）— 请勿乱用 / Personal community experiment
>
> **这是一个社区个人实验版本**，由个人发起、AI 辅助实现与测试，**不是 AMD / Radiance / AI_radiance / KVMem / Qwen 的官方版本，也没有经过任何官方审核或官方测试**。代码审计主要由 AI 完成，不能替代独立人工审查。
>
> - **不要用于生产、工作、隐私或重要数据场景**；请假定可能存在崩溃、重复/错误输出、显存或数据风险。
> - 仅在本 README 列明的配置（RX 7800 XT / gfx1101 / Windows 11 / 指定模型）上做过有限实测；其他硬件/环境不保证。
> - 不承诺维护、修复或支持；用者自担风险。
> - 需要可靠版本请使用 Radiance / KVMem 官方发布。
> - 请勿把本 tag、源码或 Release 声称为官方版本，或暗示获得 Radiance / KVMem / AMD / Qwen 背书。
>
> **Personal community experiment — unofficial, not production-ready.** Not reviewed or endorsed by AMD, Radiance, AI_radiance, KVMem or Qwen. AI-performed audit is not a substitute for independent human review. Expect crashes, repetition, wrong output or other defects; use at your own risk; no maintenance or support guaranteed.

> ## ⚠️ Upstream Supersession Notice / 上游替代声明
>
> **本分支仅用于保存 Radiance 2.2／2.9 混合实验及其复现结果，不推荐用于新的部署。**
>
> **一旦 KVMem 官方版本正式支持 Radiance 2.9.0，并覆盖本实验实际使用的功能（包括但不限于 I8KV、observer hooks 和 prefix cache），应停止选用本混合分支进行新部署，并强烈建议迁移至官方新版。**迁移前仍应核对功能等价性、配置变化，并重新进行数值、长上下文和性能回归。
>
> 本分支及其对应 tag 将继续作为历史记录和实验复现依据保留，但不承诺持续维护，也不推荐用于生产环境。
>
> ---
>
> **Upstream Supersession Notice**
>
> **This branch exists solely to preserve the Radiance 2.2/2.9 mixed experiment and its reproducible results. It is not recommended for new deployments.**
>
> **Once an official KVMem release supports Radiance 2.9.0 and provides the features used by this experiment, including but not limited to I8KV, observer hooks, and prefix caching, this mixed branch should no longer be selected for new deployments, and migration to the official release is strongly recommended.** Feature parity, configuration changes, numerical correctness, long-context behavior, and performance should still be validated before migration.
>
> This branch and its tags will remain available for historical reference and experimental reproduction. Continued maintenance is not guaranteed, and production use is not recommended.

**Author / 发起、实机验证、整理并发布：** AAA电子藏品赤鱼茶煎饼 ([@TawnyPancake932CHILTZ](https://github.com/TawnyPancake932CHILTZ), repository owner) — **AI-assisted experimental project**.

**Status: `EXPERIMENTAL` / `MIXED` / `NOT FOR UPSTREAM MERGE` / Windows + RDNA3 lab build**

This is an independent, personal experiment: a **Radiance 2.2/2.9 mixed source tree** with **KVMem 0.21** adapted to run Qwen4-35B-A3B IQ4R-V4 with **i8 KV**, **DFlash2-7**, **96K logical context**, prefix-cache continuation, and a limited observer issue-ahead fast path on an RX 7800 XT (16 GB, gfx1101, Windows 11).

It is **not** an official Radiance or KVMem release. It is **not** a clean Radiance 2.9 port. It is a cross-version hybrid that was actually built and tested in this lab. A clean port is planned separately and must not inherit these results.

The story behind it is in [ORIGIN.md](ORIGIN.md) / [ORIGIN.en.md](ORIGIN.en.md).

## Version naming / 版本号说明

**命名规则：原始组件版本在前，混合实验版本号在斜杠后 —— `Radiance 2.2/2.9 + KVMem 0.21.0 / v0.1.0-mix-exp`。**

- **`v0.1.0-mix-exp` 是本结果仓的实验发布版本号**（第一个 mix 实验版），**不是 KVMem 或 Radiance 的版本号**。
- 组件版本：
  - **Radiance**：2.2.0 上游树 + 2.9.0 Windows port 的混合（"2.2/2.9 mix"），commit `1902525`
  - **KVMem**：**0.21.0**（仓库 `VERSION` 文件；基于上游 `kvmem/kvmem` master `10c1292` 的本地适配分支 `b589ab1`；上游最新官方 release 是 `v0.20.poly2`）
  - **模型**：Qwen4-35B-A3B IQ4R-V4 DF2（IQ4R-V4，i8 KV）
  - 结果 tag：`v0.1.0-mix-exp`

## Fixed tested combination

| Component | Location / branch | Commit | Tree SHA256-like git tree |
|---|---|---|---|
| Radiance mix | `exp/2.2-2.9-mix-i8kv` | `1902525aa013bfbdf9c3af95270cad8c5eb0f2c0` | `49fd198affb3d86aff6eecaebe3c5e7d10b4e795` |
| KVMem mix | `exp/radiance-mix-i8-port` | `b589ab1b93d55033dbcef82a54c2f07901d23abc` | `b142a9637744dfba7ef5819c89c885c935854e8c` |
| This result repo | `main` | see tag `v0.1.0-mix-exp` | git tree of the tagged commit |
| Tag | `v0.1.0-mix-exp` | tag object on the above states | — |

**Use the commit hashes/tag, not a moving branch name.** Fork URLs point to `TawnyPancake932CHILTZ`; use the commit/tag hashes, not moving branches. Upstream bases are listed in [PROVENANCE.md](PROVENANCE.md).

Source snapshots (git archive tarballs) and SHA256 are in [snapshots/](snapshots/README.md) and [MIX_FREEZE.md](MIX_FREEZE.md); the exact combination and hashes are in [MIX_FREEZE.md](MIX_FREEZE.md).

## Architecture scope / portability

本实验针对 **RDNA3／gfx11 路径**，其他 RDNA3 型号在架构上具有潜在可移植性。**当前仅在 RX 7800 XT／gfx1101／Windows 上完成实测。** 其他型号需要从源码针对对应架构重新构建，并独立验证数值正确性、长上下文召回、KVMem 回收和性能。**不能直接复用 gfx1101 二进制，也不能保证获得相同结果。**

This experiment targets the **RDNA3 / gfx11 path**; other RDNA3 models are potentially portable at the architecture level. **It has only been tested on RX 7800 XT / gfx1101 / Windows.** Other models require rebuilding from source for the target architecture and independently validating numerical correctness, long-context recall, KVMem eviction/replay, and performance. **Do not reuse the gfx1101 binaries directly; identical results are not guaranteed.**

## Compatibility & usage guidance / 兼容性引导

**本仓库的 KVMem fork（`exp/radiance-mix-i8-port` @ `b589ab1`，以及之后的实验分支）只为 tested mix 的混合 Radiance 树（`1902525`）做了适配和验证，不能直接套到别的 Radiance 版本。** 换版本不是「不能用」，而是需要先移植 observer hooks / adapter 并重新回归（就是还没做的 clean 2.9 port）。

- ✅ 这套 tested mix：固定 tag `v0.1.0-mix-exp` + 按 `DEPLOYMENT.md` / `MIX_FREEZE.md` 的配置
- ⚠️ 官方 Radiance 2.2：用上游 KVMem 自己的 2.2 适配补丁
- ❌ 官方 / Windows-port Radiance 2.9：clean port 尚未完成
- ❌ 其他模型 / GPU：需适配、重建、独立验证

详见 **[COMPATIBILITY.md](COMPATIBILITY.md)**（选择路线、绑定原因、失败信号、英文摘要）。

## What was tested (tested mix `b589ab1` + `1902525`)

| Test | Prompt / setup | Result |
|---|---|---|
| A/B short prose | 46-token prompt | 31.3 tok/s |
| A/B 15K prose | 15,047-token prompt | 33.2 tok/s |
| A/B 15K reasoning | 1600 tokens, high effort | 34.0 tok/s, `rounds=0` |
| A/B clean CPU | 56-token prompt, 787 tokens | 33.5 tok/s |
| Baseline reference (no KVMem, 64K) | same four cases | 35.0 / 45.4 / 44.8 / 39.1 tok/s |
| 90K early-fact retrieval | prompt 89,161, synthetic facts at ~token 400 | **correct**, TTFT 177.1 s, decode 35.8 tok/s (64 tokens), `rounds=254 spill=597 restore=95` |
| 15K + 4500 reasoning | high effort | 38.3 tok/s, `finish=length`, `rounds=0`, tail coherent |
| Prefix continuation | 15,047 + 90 → 15,165 prompt | `cached_tokens=15040`, TTFT 21.6 s → **1.18 s**, decode 99.3 tok/s (80 tokens) |
| Streaming abort | disconnect after ~36 tokens | `KVMEM_AHEAD_STALE`, worker stayed ready; following request OK |

**Baseline is still faster for ≤64K prompts.** KVMem trades decode speed for 96K logical context. The final tested mix uses `cache-sessions=1` and `RAD_KVMEM_PIPE=1`; earlier history includes `cache-sessions=0` runs. Do not mix per-run results. Full report: [EXPERIMENT_REPORT.md](EXPERIMENT_REPORT.md).

## Known limits / open issues

- **Long-reasoning semantic repetition**: a 6500-token high-reasoning run crossing the budget on an earlier build (`70d708a`) ended with “Hector Ruiz / no / Hector Ruiz” rumination; DRY 0.8 did not fix it and was reverted. A single tested-mix `b589ab1` rerun did not reproduce that specific term (0 occurrences) and had 0 duplicate lines/40-char chunks, but still showed factual drift and formulaic “Also…” list repetition. Repetition is **not proven fixed**; a semantic loop guard is still open.
- **Full pressure-step pipeline is not implemented**: the captureless ahead fast path only covers decode steps with enough headroom; selection/pressure steps still synchronize capture/collect.
- **Clean Radiance 2.9 port is not done**: the parked seed at `port/radiance-2.9-i8 @ b71a7dc` is not the tested mix and has no mix results.
- **DFlash acceptance** is content-dependent; adaptive depth was not tested.
- Single GPU (RX 7800 XT 16 GB), single model, mostly single-sample runs. 90K TTFT is ~3 minutes; SSD-only behavior was not benchmarked.
- Prefix reuse matches **strict continuations** only; identical prompts do not hit.
- Cleanup candidate `45fbb4c` (deduplicated decode sampling) is **not** part of the tested mix; it is kept on `exp/mix-cleanup-candidate`. An isolated rerun (`results-cleanup/`, 2026-12-29) completed A/B, 4500, 90K, prefix, abort and 6500 without crashes/failed requests; it is single-sample, performance is not statistically comparable, and the candidate remains a candidate (see CLEANUP_VALIDATION.md).
- No long-term maintenance is promised; not production-ready.

## Repository layout

| Path | Contents |
|---|---|
| [AUTHORS.md](AUTHORS.md) | Author attribution, AI-assisted disclosure, upstream credits |
| [HEYBOX_REPORT.md](HEYBOX_REPORT.md) | Community write-up (小黑盒 style, Chinese) |
| [ORIGIN.md](ORIGIN.md), [ORIGIN.en.md](ORIGIN.en.md) | Why this experiment exists; video/32K → KVMem → 2.2/2.9 port story; AI pitfalls |
| [EXPERIMENT_REPORT.md](EXPERIMENT_REPORT.md) | Questions, prompts, configs, results, failures, fixes, per-test provenance |
| [CLEANUP_VALIDATION.md](CLEANUP_VALIDATION.md) | Isolated cleanup-candidate regression results and limits (separate from v0.1.0) |
| [PUBLICATION_AND_AUDIT_REPORT.md](PUBLICATION_AND_AUDIT_REPORT.md) | Consolidated publication inventory + audit record (2026-12-29) |
| [REPRODUCE_STEP_BY_STEP.md](REPRODUCE_STEP_BY_STEP.md), [EN](REPRODUCE_STEP_BY_STEP.en.md) | Plain-language 1:1 reproduction guide (conditions, steps, expected results) |
| [COMPATIBILITY.md](COMPATIBILITY.md) | KVMem↔Radiance version compatibility and usage guidance (zh+en) |
| [DFLASH_ADAPTIVE_VALIDATION.md](DFLASH_ADAPTIVE_VALIDATION.md), [EN](DFLASH_ADAPTIVE_VALIDATION.en.md) | DFlash adaptive-window / min-accept adapter experiment (separate from v0.1.0) |
| [ROADMAP.md](ROADMAP.md) | 后续验证计划 / Follow-up Validation Plan; cleanup-candidate isolation, 6500 rerun, clean port, upstream RFC/PR, SSR/DFlash/performance rules |
| [DEPLOYMENT.md](DEPLOYMENT.md) | Detailed **manual deployment tutorial** and honest difficulty assessment |
| [MIX_FREEZE.md](MIX_FREEZE.md) | Frozen commit/tree/binary/model/config/snapshot hashes and per-test commit mapping |
| [MIX_COMPOSITION.md](MIX_COMPOSITION.md) | How much of the mix is 2.2 vs 2.9 — file/line-level measurement (2026-12-29) |
| [examples/](examples/README.md) | Example model output (pelican-bicycle.html; not a KVMem validation result) |
| [PROVENANCE.md](PROVENANCE.md) | Upstream URLs, commits, layers, file-origin map, licenses |
| [CODE_AUDIT.md](CODE_AUDIT.md) | What we audited, what we found, what AI-assisted code can/cannot prove |
| [patches/](patches/README.md) | Supplemental patch series; **not** a standalone replay of the mix |
| [snapshots/](snapshots/README.md) | `git archive` source tarballs + SHA256SUMS |
| [configs/](configs/) | Sanitized example configs (replace paths) |
| [data/](data/README.md) | Selected response-data JSONs and sanitized tested-mix logs |
| [scripts/](scripts/README.md) | A/B script, build example, launcher/reference scripts |
| [LICENSE](LICENSE), [NOTICE](NOTICE) | Apache-2.0 and upstream attribution |

## Quick start

1. Read the supersession notice at the top.
2. Read [REPRODUCE_STEP_BY_STEP.md](REPRODUCE_STEP_BY_STEP.md) (plain-language 1:1, [EN](REPRODUCE_STEP_BY_STEP.en.md)) or [DEPLOYMENT.md](DEPLOYMENT.md) for a manual walkthrough (high toolchain effort; 43.5 GB model; Windows + ROCm/HIP + VS Build Tools).
3. Pin the exact tested mix via [MIX_FREEZE.md](MIX_FREEZE.md); verify tarball/binary/model hashes.
4. For ≤64K normal use, prefer the no-KVMem baseline (Radiance 2.9 + DFlash2-7). It was faster in every A/B case.
5. For 90K-class context or prefix continuation, this mix is the experiment — with the limits above.

## License, attribution, AI disclosure

- Upstream Radiance, the Windows port (`RobertBeckebans/AI_radiance`), KVMem, and this experiment are **Apache-2.0**; see [LICENSE](LICENSE), [NOTICE](NOTICE), [PROVENANCE.md](PROVENANCE.md).
- Model weights (Qwen4-35B-A3B IQ4R-V4 DF2) are **not** included and are governed by their own license.
All implementation code in this project was generated by AI. My role was to initiate the experiments, provide the hardware and environment, execute tests, observe and report behavior, perform acceptance testing, and request AI-assisted code review and documentation.

I do not claim original authorship of the implementation or the ability to independently maintain all of its low-level components. AI-performed code review is not a substitute for independent human review. All claims are limited to the published configurations, tests, and supporting evidence.

本项目的代码实现完全由 AI 生成。本人负责提出实验目标、提供测试硬件与环境、执行实机测试、观察并反馈结果、进行验收，以及要求 AI 检查代码和整理实验材料。本人不声称拥有代码原创作者身份，也不具备独立维护全部底层实现的能力。代码审计主要由 AI 执行，不能替代独立人工审查。项目结论仅限于已公开的配置、测试和原始证据。

See [AUTHORS.md](AUTHORS.md), [CODE_AUDIT.md](CODE_AUDIT.md), and [ORIGIN.md](ORIGIN.md).
- Do not use project names to imply endorsement by Radiance, KVMem, AMD, or Qwen.
