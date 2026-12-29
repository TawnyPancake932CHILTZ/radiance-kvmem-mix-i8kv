# DFlash adaptive-window / min-accept experiment (separate from v0.1.0)

> **Personal community experiment record — unofficial.** Not endorsed or reviewed by AMD, Radiance, AI_radiance, KVMem or Qwen; AI-performed audit is not independent human review; no maintenance guaranteed.


Date: 2026-12-29
New lab: `H:\RDNA3LAB-DFlash-Adaptive` (top-level directory on drive H; the old `H:\RDNA3LAB-KVMEM` was not touched)
Branch: KVMem `exp/dflash-block-adaptive` @ `775464f` (parent: tested mix `b589ab1`); Radiance still `1902525`
Full report: [results-dflash-block-adaptive/README.md](results-dflash-block-adaptive/README.md) · [English](results-dflash-block-adaptive/README.en.md)
Code audit: [results-dflash-block-adaptive/CODE_AUDIT.md](results-dflash-block-adaptive/CODE_AUDIT.md)
Test platform: Ryzen 7 3800X (8C/16T) / 32 GB DDR4-3200 (4×8 GB) / ASUS ROG STRIX B550-A GAMING (BIOS 3621) / RX 7800 XT 16 GB (gfx1101, driver 32.0.32031.5009) / C: HYV1TBX3(Pro) 1 TB NVMe, H: WD_BLACK SN7100 2 TB NVMe; Windows 11 Pro build 26200. See [full report](results-dflash-block-adaptive/README.en.md#test-platform).
中文: [DFLASH_ADAPTIVE_VALIDATION.md](DFLASH_ADAPTIVE_VALIDATION.md)

## Compatibility

This experiment sits on the KVMem mix adapter branch and likewise applies only to the mixed Radiance tree; see [COMPATIBILITY.md](COMPATIBILITY.md).

## One line

DFlash2 could not use `--draft-window adaptive` (KVMem allowed only a serial drafter) and `--draft-min-accept` crashed when it triggered. This patch makes both run without crashing — **but speed did not improve reliably; fixed K=7 is still the most stable.**

## What changed

One KVMem file: `backends/radiance/adapter/statistics_observer.cpp` (+9 / −3 lines); no Radiance change, no new files:

1. Allow a `RAD_DRAFT_BLOCK` drafter (DFlash2) to use `--draft-window adaptive`.
2. When `draft_window == Adaptive` or `draft_min_accept > 0` (verify row count can vary), disable the KVMem ahead fast path.

## Results (15K prompt + 1600 high reasoning, temperature=0, single session)

| Config | Speed | Note |
|---|---|---|
| fixed K=7 | 51.2 / 56.2 tok/s | identical output hash both runs |
| adaptive window (ceiling 7) | 55.6 / 59.8 / 47.4 tok/s | 1 of 3 runs had a different hash (window is chosen from measured time) |
| min-accept 3.0 | 48.2 tok/s | gating off→on→off worked; no crash |

**Conclusion: the mean difference is within noise; not a speedup.** With adaptive/min-accept the ahead path is disabled, so host waits eat the gain.

## Telemetry (ADL read-only; every 2 s; see `results-dflash-block-adaptive/logs/gpu-telemetry.csv`)

- Idle: Edge 26°C / Mem 30°C / Hotspot 36°C / 73 W
- Peak during inference: Edge 35°C / Mem 40°C / Hotspot 46°C / 188 W / fan 43% / core 2727 MHz
- **Not overheating.**

## Limitations (important)

- Only **one scenario** tested (15K + 1600, temp 0, single session, 4 runs).
- **Not tested**: 90K pressure, prefix, streaming abort, 6500, multi-turn, cold start, selection/restore.
- So "no longer crashes" holds only for this scenario — **not a full regression, not a validated fix**.
- `--draft-depth adaptive` is still unavailable (missing `dflash_couple_propose` kernel).
- **Follow-up attempt (failed)**: disable ahead only for min-accept, keep it for adaptive window → still crashed at step 69 (diagnostic `count=6 batch_n_tok=4`), so adaptive is also incompatible with ahead; uncommitted and reverted.

## Data and scripts

- `results-dflash-block-adaptive/results/*.json` — timings/usage/hash of each run
- `results-dflash-block-adaptive/logs/` — telemetry CSV, min-accept log, build log, adaptive worker log
- `results-dflash-block-adaptive/scripts/gpu_telemetry.py` — ADL read-only telemetry (with AMD ADL SDK MIT attribution)
- `results-dflash-block-adaptive/SHA256SUMS`

## License

- KVMem / Radiance are Apache-2.0; original LICENSE retained (Radiance also has NOTICE).
- The KVMem branch is a modified fork of `kvmem/kvmem`, not an official release and not endorsed; change notice: commit message + audit.
- New reports/data/scripts here are provided under Apache-2.0; the ADL SDK part of `gpu_telemetry.py` is AMD MIT — full text in `LICENSES/AMD-ADL-MIT.txt`.
