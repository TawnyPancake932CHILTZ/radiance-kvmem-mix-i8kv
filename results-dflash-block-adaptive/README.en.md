# DFlash adaptive-depth experiment report (plain-language version)

Date: 2026-12-29
Lab directory: `H:\RDNA3LAB-DFlash-Adaptive` (new top-level directory on drive H; the old `H:\RDNA3LAB-KVMEM` environment was not touched)
Code branch: `exp/dflash-block-adaptive` @ `775464f` (from tested mix `b589ab1`)
Chinese version: [README.md](README.md)

---

## One-line conclusion

**The previously unavailable "DFlash adaptive" and "pause speculation when acceptance is low" now run without crashing — but speed did not improve reliably. Fixed K=7 remains the fastest and most stable setting.**

---

## 1. What changed

One file only: `backends/radiance/adapter/statistics_observer.cpp`, two small changes:

1. **Allow a block drafter (DFlash2) to use `--draft-window adaptive`**
   Previously the KVMem code required a serial drafter for adaptive mode and refused DFlash2 at startup.

2. **Disable the KVMem ahead fast path whenever verify row count can vary (`adaptive window` or `--draft-min-accept`)**
   Previously, when the row count changed, the number of rows planned ahead no longer matched the actual batch, producing `invalid sequence observation batch` and stopping the worker. Disabling the fast path avoids the mismatch.

> Cost: both modes now run on the normal (capturing) path, without the ahead fast path. Any gain from the policy itself is partly offset by host-side waits.

---

## Test platform

| Component | Model / spec |
|---|---|
| CPU | AMD Ryzen 7 3800X (8 cores / 16 threads, up to 4.4 GHz) |
| Memory | 32 GB (4 × 8 GB) DDR4-3200 |
| Motherboard | ASUS ROG STRIX B550-A GAMING; BIOS 3621 (2025-01-13) |
| GPU | AMD Radeon RX 7800 XT 16 GB, RDNA3 / gfx1101; driver 32.0.32031.5009 |
| System drive / C: | HYV1TBX3(Pro) 1 TB NVMe |
| Experiment drive / H: | WD_BLACK SN7100 2 TB NVMe (lab and KVMem SSD cache) |
| Other storage | WDC WD2500BEVT 250 GB HDD; WDC WD5000AAKX 500 GB HDD |
| OS | Windows 11 Pro, 10.0.26200 (build 26200), 64-bit |
| Toolchain | ROCm 10.1.0-gfx110x (HIP 7.16.26385-7da43026e4) / VS Build Tools 2022 17.14.47 (MSVC 19.44.35230, Windows SDK 10.0.26100.0) / CMake 4.5.2 / Ninja 1.13.2 / Python 3.12.16 (psutil 7.2.2, scripts only) / Git 2.55.0.windows.3 |

---

## 2. How the experiment was run

Same setup for every run: a 15K-token English filler + a Chinese question about CPU history, `temperature=0` (fixed output), 1600 tokens of high reasoning, RX 7800 XT 16 GB, i8 KV, KVMem budget 24576.

Data: `results/*.json`; logs: `logs/`; telemetry: `logs/gpu-telemetry.csv`.

---

## 3. Results

| Config | Run 1 | Run 2 | Run 3 | Mean |
|---|---:|---:|---:|---:|
| **Fixed K=7** (current best) | 51.2 tok/s | 56.2 tok/s | — | **53.7** |
| **adaptive window** (ceiling 7) | 55.6 tok/s | 59.8 tok/s | 47.4 tok/s | 54.3 |
| **min-accept 3.0** (auto pause/resume) | 48.2 tok/s | — | — | 48.2 |

- All runs: `finish=length`, 1600 tokens, no crash.
- adaptive looked 8–18% faster in the first two runs, then dropped to 47.4 in the third — **the mean is essentially the same as fixed; not a speedup**.
- min-accept 3.0 did trigger "pause → resume → pause" (threshold 3.0 / resume 3.4) and no longer crashes; this run was slower.
- adaptive cut draft tokens per run from 3745 (fixed) to about 2020 — it really is shortening the verify window; acceptance is similar (929/2029 ≈ 46%) and total throughput did not rise reliably.
- Note: the two fixed K=7 runs produced identical sha256 (`df4aec94…`); of the three adaptive runs, two were identical (`bc0383f3…`) and one differed (`e1957a22…`, also slightly fewer drafts). Since the adaptive window chooses the number of rows from *measured* step time, **outputs are not guaranteed bit-identical at temperature=0**; keep this in mind before adopting it.

**Why no speedup (assessment):** the real cost is GPU time to compute verify rows. Adaptive verifies fewer rows, but with the ahead fast path disabled, the per-step host wait eats that gain. Either keep fixed K=7, or later make "variable-row verify work with ahead" — the next job.

### Limitations (important)

- Only **one scenario** was tested: 15K prompt + 1600 high reasoning, temperature 0, single session, 4 runs (fixed 2 / adaptive 3 / min-accept 1, see table).
- **Not tested**: 90K long-context pressure, prefix continuation, streaming abort, 6500 crossing-budget, multi-turn, cold start, selection/restore pressure.
- So "no longer crashes" holds only for the above scenario; **this is not a full regression and must not be called a validated fix**.
- Code audit: [CODE_AUDIT.md](CODE_AUDIT.md).
- **Follow-up attempt (failed, not in the table above)**: tried disabling ahead only for `--draft-min-accept` while keeping it for adaptive window. It still crashed at step 69 with `invalid sequence observation batch`; a temporary diagnostic showed `KVMEM_OBS_SHAPE count=6 batch_n_tok=4 n_spec=5 frame_plan_n_tok=6` (ahead plan 6 rows, actual batch 4 rows). So **adaptive window and ahead are also incompatible under the KVMem observer**; this attempt was uncommitted and reverted. The `775464f` behaviour (disable ahead for both) is the only working mitigation so far; "variable-row verify with ahead" needs deeper scheduler/plan changes.

---

## 4. GPU telemetry (during the test)

Read with the read-only script `scripts/gpu_telemetry.py` through the AMD ADL interface (one CSV row every 2 s: `logs/gpu-telemetry.csv`).

| State | Edge | Mem | Hotspot | Power | Fan | Core clock |
|---|---:|---:|---:|---:|---:|---:|
| Idle | 26°C | 30°C | 36°C | 66–73 W | 37% / 1365 RPM | 1435 MHz |
| Peak during the 1600-token inference | **35°C** | **40°C** | **46°C** | **188 W** | 43% / 1534 RPM | 2727 MHz |

There was no overheating during the test; during inference VRAM was about 16 GB and GPU utilization 100%.

---

## 5. Where the files are

| Item | Location |
|---|---|
| Isolated lab | `H:\RDNA3LAB-DFlash-Adaptive\` |
| Code branch | `exp/dflash-block-adaptive` @ `775464f` (pushed to KVMem fork: `TawnyPancake932CHILTZ/kvmem`) |
| Results | `results/*.json` |
| Telemetry CSV | `logs/gpu-telemetry.csv` |
| Patch | `src/kvmem/backends/radiance/adapter/statistics_observer.cpp` |
| Build | `H:\RDNA3LAB-DFlash-Adaptive\build` |
| Console | `18693 → 18692` (copied console; HTML SHA256 identical to original) |

All of the above are inside the separate lab; the old `H:\RDNA3LAB-KVMEM` environment was not modified.

---

## 6. Suggested next steps

1. Fixed K=7 stays the recommendation; do not switch to adaptive yet.
2. For further optimization: make "variable-row verify work with ahead" — otherwise adaptive/min-accept always lose their gain to host waits.
3. Everything else (clean 2.9 port, loop guard, upstream PR) waits until this experiment is wrapped up.

---

## 7. License / attribution

- KVMem and Radiance are both **Apache-2.0**; the branch keeps the original `LICENSE` (Radiance also has a `NOTICE`).
- The change in this experiment (1 file, +9/−3 lines) is a modification of KVMem; it is **not an official KVMem release and does not imply endorsement by KVMem/Radiance/AMD**.
- This report/data/script are provided under the results repo `LICENSE` (Apache-2.0).
- The ADL struct definitions and sensor ids in `scripts/gpu_telemetry.py` come from AMD's **ADL SDK** headers (Copyright (c) 2016–2022 AMD, **MIT License**); the MIT text is in the script header and in the repo's `LICENSES/AMD-ADL-MIT.txt`.
