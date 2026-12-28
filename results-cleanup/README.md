# results-cleanup — isolated cleanup candidate validation (2026-12-29)

This directory is **separate from `v0.1.0-mix-exp`**. It does not overwrite the frozen baseline reports, tag, snapshots, or Release assets.

## What was compared

- **Baseline / tested mix**: Radiance `1902525` + KVMem `b589ab1` (`v0.1.0-mix-exp`)
- **Cleanup candidate**: Radiance `1902525` + KVMem `45fbb4c` (`exp/mix-cleanup-candidate`)

Both used the same model, prompts, temperature, concurrency, cache-sessions=1, KVMem budget=24576, `RAD_KVMEM_PIPE=1`; only the tested commit and necessary isolation paths differed.

## Isolation (not sharing)

| Item | Cleanup candidate path/commit |
|---|---|
| KVMem source worktree | `experiments/mix-cleanup/kvmem` @ `45fbb4c2ab60886cb4d6168547635347897b8d22` (tree `88b8f9ca1a54bbceb9779563e049159a275c43da`) |
| Radiance source worktree | `experiments/mix-cleanup/radiance` @ `1902525aa013bfbdf9c3af95270cad8c5eb0f2c0` (tree `49fd198affb3d86aff6eecaebe3c5e7d10b4e795`) |
| Build dir | `experiments/build-cleanup/` (separate EXE/DLLs; no reuse of baseline build) |
| Logs | `logs-cleanup/` |
| State / SSD cache | `kvmem-ssd-cache-cleanup/` |
| Config | `configs/qwen4-35b-a3b-iq4r-kvmem-cleanup.yaml` (port 18662; isolated radiance-home/disk path) |
| Results | `results-cleanup/` |
| Model | shared read-only; SHA256 `42C97CE4664D49C44579F32807631CF003EE82DC49C9C21DE20C72CED1739F3D` |

Cleanup build hashes (this isolation run):

- `bin/radiance-kvmem-server.exe` — SHA256 `2CC77CBFA68AFEEA8D33DE48FCDC83C52B5C9E834C602DDCABBA537B4B41E71D`
- `kernels/libr3d.dll` — `8ED0718D8BEB2A4639667AE031B1A9F4B92315310527A9929092ECBFCDDA0CE7`
- `kernels/libgeneric.dll` — `915A101FB76C1CC27612C6F39784699D23D05C27985C11B329D7A4FA30C2EABF`
- `kernels/libref.dll` — `42F58669BEF6F0187BA84AB1AA8CAFE73F47410F5455BDF7D0623A729CE0C841`
- `quantizers/libquant.dll` — `4E220B2665EB603A4110D62A12A638D08A54B5852E29A2976DD5BF73E3464D84`
- `architectures/qwen4exp_fp8.dll` — `AE91D5023D40A2FED75A6AD119ABA4AFC8B3B371F358EEBCD09381145A496477`

These hashes are necessarily different from `v0.1.0-mix-exp` (separate build directory / build path timestamps); they are not claimed identical to baseline binaries. Source commit/tree is the controlled variable; compiler toolchain/version and flags should be recorded for a formal benchmark (see ROADMAP).

## Results (single run per test)

| Test | Cleanup candidate | Tested mix (previous single run) | Notes |
|---|---:|---:|---|
| A/B short prose | 34.9 tok/s | 31.3 | `finish=stop`, normal |
| A/B 15K prose | 37.3 | 33.2 | `finish=stop`, normal |
| A/B 15K reasoning 1600 | 42.3 | 34.0 | `finish=length`, `rounds=0` |
| A/B clean CPU | 38.7 | 33.5 | `finish=stop`, normal |
| 15K + 4500 reasoning | 41.0 | 38.3 | `finish=length`, `rounds=0` |
| 90K early synthetic fact | TTFT 173.0 s; decode 38.7 | TTFT 177.1 s; decode 35.8 | correct `COBALT-LANTERN-5827 / 4862 / 林博士`; `rounds=254 spill=597 restore=95` |
| Prefix continuation | TTFT 1.24 s; cached 15040 | TTFT 1.18 s; cached 15040 | candidate output 43 tokens; do not compare decode tok/s across different lengths |
| Streaming abort | `KVMEM_AHEAD_STALE`; next request OK | same | no crash; `finish=abort` |
| 6500 high, prefix hit | 45.9 tok/s; `rounds=4 spill=6` | 39.0; `rounds=4 spill=6` | no “Hector Ruiz” term in either single sample; both tails had factual drift / formulaic list-like repetition; loop guard still open |

**Important:** these are single-sample runs, not a statistical benchmark. The A/B numbers differ across all cases; this could be GPU clocks/thermal state, run order, and build differences. This run **does not establish that cleanup is faster** and does not establish universal behavior equivalence. Functional regression did not find a crash or incorrect result; see limitations.

## Functional verdict (limited)

- Core isolated regression completed: A/B, 4500 reasoning, 90K early-fact, prefix continuation, streaming abort, 6500 pressure run — no worker crash / failed request.
- 90K returned the correct synthetic facts; prefix hit `cached_tokens=15040` with `KVMEM_PREFIX_RESUME exact_prefix=1`; abort produced `KVMEM_AHEAD_STALE` and the next request succeeded.
- Repeated exact-duplicate counts: 0 lines / 0 40-char chunks in the 6500 rerun; semantic drift remains possible; loop guard is still open.
- **Not established:** statistical performance equivalence; cold/warm multi-run medians; other GPUs/configs; absence of all semantic drift. Cleanup candidate remains on `exp/mix-cleanup-candidate`; it is not part of `v0.1.0-mix-exp` and no new version/tag is created by this run.

## Evidence files

See `SHA256SUMS` for hashes of:
- `cleanup-isolated-4500.json`
- `cleanup-isolated-90k.json`
- `cleanup-isolated-abort.json`
- `cleanup-isolated-prefix.json`
- `cleanup-isolated-pressure-high-6500.json`
- `logs/ab-cleanup-isolated.json`
- `logs/worker-cleanup.stderr.log`, `logs/build-cleanup*.log`

Original isolation dirs remain under `H:\RDNA3LAB-KVMEM` (not all are redistributed; sanitized copies are here).

## Next

- Repeat A/B multiple times (cold/warm separated) on baseline and cleanup under the same GPU state; report median/range.
- Re-run the full regression on a freshly built cleanup build (same toolchain) and confirm hashes.
- Decide whether to promote cleanup to a new version/tag only after the above; never rewrite `v0.1.0-mix-exp`.
