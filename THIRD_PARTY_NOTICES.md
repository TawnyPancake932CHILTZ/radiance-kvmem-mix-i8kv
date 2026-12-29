# Third-party notices

This repository redistributes **patches, scripts, documentation and source snapshots** derived from the following Apache-2.0 projects. Upstream `LICENSE` and `NOTICE` are preserved.

- **Radiance** — Apache-2.0; Copyright 2026 Deadcode and the radiance contributors; see `NOTICE` and https://github.com/asf0/radiance (mirror of https://codeberg.org/StillDeadcode/radiance). Upstream snapshot commit referenced by the local mix: `689f554596d668c24efcf60f0ea74e47c7b01338`.
- **AI_radiance** (Windows port fork of StillDeadcode/Radiance) — Apache-2.0; Robert Beckebans and contributors; https://github.com/RobertBeckebans/AI_radiance, branch `windows-port-2.9` at `258422ed053c5d2616161917571b4aa9e064ca43`.
- **KVMem** — Apache-2.0; https://github.com/kvmem/kvmem, base `master` `10c1292`. The local mix branch contains 7 local commits (see `patches/kvmem/`).
- **Mixed local tree** — an independent, reconstructed Radiance 2.2/2.9 hybrid; not an official upstream release. See `PROVENANCE.md`.

Model weights (Qwen4-35B-A3B IQ4R-V4 DF2) are **not** included and are governed by their own license.

The documentation and our patches are provided under Apache-2.0 with upstream notices preserved. No endorsement by Radiance, AI_radiance, KVMem, AMD or Qwen is implied.

## Additional notices: DFlash adaptive experiment (`results-dflash-block-adaptive/`, 2026-12-29)

- **KVMem fork branch** `TawnyPancake932CHILTZ/kvmem` — `exp/dflash-block-adaptive` @ `775464f9eee9f79ae0c3328139969d04b0a19f66` (parent `b589ab1b...`; upstream `kvmem/kvmem` master `10c1292`), **Apache-2.0**. This branch modifies `backends/radiance/adapter/statistics_observer.cpp` (+9/-3): allow block-drafter adaptive window; disable ahead when verify rows vary. It is an independent fork modification, not a KVMem release, not endorsed by KVMem. Upstream `LICENSE` retained; KVMem has no upstream `NOTICE`. Change notice: commit message + `results-dflash-block-adaptive/CODE_AUDIT.md`.
- **AMD ADL SDK (MIT)** — `results-dflash-block-adaptive/scripts/gpu_telemetry.py` follows the ADL adapter-info / PMLog struct layouts and sensor ids from AMD's public ADL headers (`adl_sdk.h`, `adl_structures.h`, `adl_defines.h`), Copyright (c) 2016 - 2022 Advanced Micro Devices, Inc., MIT License. The MIT permission text is included in the script header and in `LICENSES/AMD-ADL-MIT.txt`. No AMD endorsement implied.
- New report, audit, JSON results, CSV/logs and script in `results-dflash-block-adaptive/` are provided under Apache-2.0 with the repository `LICENSE` (except the AMD ADL SDK portions noted above).
