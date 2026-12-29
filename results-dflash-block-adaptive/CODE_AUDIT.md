# CODE AUDIT — `exp/dflash-block-adaptive` (KVMem adapter change)

Date: 2026-12-29. Auditor: AI assistant (not an independent human reviewer).
This audit was written **after** the branch was pushed to the KVMem fork; the commit was not
changed after audit. Scope is the one KVMem commit below plus the experiment report/data.

## Scope and commits

| Item | Value |
|---|---|
| KVMem base | `exp/radiance-mix-i8-port` @ `b589ab1b93d55033dbcef82a54c2f07901d23abc` (tested mix) |
| KVMem branch | `exp/dflash-block-adaptive` @ `775464f9eee9f79ae0c3328139969d04b0a19f66` (1 commit) |
| Radiance | unchanged: `1902525aa013bfbdf9c3af95270cad8c5eb0f2c0` |
| Diff | **1 file modified**: `backends/radiance/adapter/statistics_observer.cpp`, +9 / −3 |
| New files in the code diff | none |
| Build | isolated `H:/RDNA3LAB-DFlash-Adaptive/build`; 499 steps, exit 0 |
| EXE SHA256 | `6EE520C675E3223B588D5BB4B96B8B5010C0453422D2C5EFF868ED270CA15A0B` |

## What the change does

1. `configure()`: allow `--draft-window adaptive` for a `RAD_DRAFT_BLOCK` drafter (DFlash2), not
   only for a serial drafter.
2. `configure()`: when `draft_window == Adaptive` **or** `draft_min_accept > 0` (verify row count can
   vary), force `pipeline_enabled_ = false`. This disables the KVMem ahead/observer fast path;
   the observer uses the normal capture path. Adds log line `KVMEM_PIPE_DISABLED ...`.

## Checks run

- `git diff --name-status` / `--stat` against base: only the one file, no additions.
- `git diff --check`: clean.
- Added-line scan for `http://`, `https://`, `Copyright`, `SPDX`, `GPL`, `MIT License`,
  `StackOverflow`, `github.com`, `TODO`, `FIXME`, `XXX`, `std::cout`, `std::cerr`, `printf`,
  user paths (`dunai`, `C:\Users`): **no hits**.
- Reviewed all `pipeline_enabled_` / `observer_pipeline()` / `can_issue_ahead()` uses:
  with `pipeline_enabled_ == false`, the fast-path block in `begin()` cannot set
  `pipeline_step_`, and `can_issue_ahead()` returns false first. No path leaves ahead issued.
- Build succeeded from the isolated tree; no new build errors. (Existing warnings only.)
- Runtime evidence (15K prompt + 1600 high reasoning, temperature 0, single session, same
  config except the flags):
  - fixed K=7: 51.17, 56.17 tok/s
  - adaptive window (ceiling 7): 55.63, 59.76, 47.36 tok/s
  - `--draft-min-accept 3.0`: 48.24 tok/s; log shows off→on→off transitions; **no crash**
  - before this patch the same min-accept path died with `invalid sequence observation batch`;
    that error did not recur in these runs.

## Findings / residual risks

- **It is a mitigation, not a root fix.** It avoids the variable-row/ahead conflict by turning off
  ahead whenever rows may vary. No speed gain was shown (fixed K=7 remains the recommendation).
- **Only one scenario was tested** (15K + 1600 high reasoning, temp 0, one session, 4 runs).
  **Not tested on this branch**: 90K/long-context pressure, prefix continuation, streaming abort,
  6500 crossing-budget reasoning, multi-turn, cold start, repeated selection/restore. This is **not**
  a full regression and must not be presented as a validated fix.
- **Behaviour change**: with adaptive/min-accept, `RAD_KVMEM_PIPE=1` no longer means ahead is on.
  `KVMEM_PIPE_DISABLED` is an intentional new diagnostic line. If `--draft-min-accept > 0` is set
  with a non-block drafter, pipeline is also disabled (conservative only; `min_accept` is otherwise
  ignored by the scheduler).
- **Determinism**: with adaptive window, temperature=0 output hash was `bc0383…` in two runs and
  `e1957a…` in one (draft 2029 vs 2013). The adaptive window decides depth from measured step
  timing, so runs can take different verify shapes. Fixed K=7 had identical hashes (`df4aec…`).
- No Radiance source change, no new kernel, no numeric path change. No code copied from other
  projects; no third-party markers in the diff.
- **AI-generated code; this audit is AI-performed and is not a substitute for independent human
  review.**

## License / attribution

- KVMem is Apache-2.0 (upstream `kvmem/kvmem`; `LICENSE` retained in the fork). The fork keeps the
  upstream license; no upstream NOTICE file exists for KVMem. This file and the commit message are
  the change notice for the modified file (`backends/radiance/adapter/statistics_observer.cpp`).
  The fork is an independent modification, not an upstream release and not endorsed by KVMem.
- Radiance (`AI_radiance`): Apache-2.0, unchanged in this branch; its `LICENSE` and `NOTICE` are
  retained in the Radiance tree/results repo.
- New experiment report/data (`results-dflash-block-adaptive/`) and the telemetry script are
  provided under Apache-2.0 consistent with the results repo `LICENSE`.
- `scripts/gpu_telemetry.py` uses ADL struct layouts and sensor IDs from AMD's **ADL SDK** headers
  (`adl_sdk.h` etc.), Copyright (c) 2016–2022 Advanced Micro Devices, Inc., **MIT License**. The
  MIT permission text is included in the script header and in
  `LICENSES/AMD-ADL-MIT.txt`; this is a best-effort attribution, not a legal review.
- No AMD/Radiance/KVMem/Qwen endorsement is implied.

## Verdict

No blocking audit finding for keeping this **experimental** branch/report public **with the caveats
above** (no full regression, no speedup claim, fixed K=7 recommended). Not recommended for
production or upstream merge until long-context/prefix/abort/6500 regressions are run and a human
reviews the diff.

## To do before calling it a "validated fix" (human review checklist)

- [ ] Human review of the 9-line diff + surrounding `begin()/collect()/can_issue_ahead()` flow
- [ ] Run 90K early-fact, prefix continuation, streaming abort, 6500 high reasoning on this branch
- [ ] Run min-accept and adaptive with cold/warm repeated trials; report median/range
- [ ] Confirm `RAD_KVMEM_PIPE=1` disabling is acceptable for the intended use
- [ ] Decide whether to attempt variable-row ahead (removing the mitigation) instead of shipping this
