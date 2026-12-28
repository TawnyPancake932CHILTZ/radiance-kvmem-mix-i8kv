# PROVENANCE

This experiment is a **cross-version mixed build**. Its local Git history is reconstructed; it is not a clean clone of any upstream repository. This file separates verified upstream origins from the local mix layers.

## Verified upstream repositories (checked 2026-12-28/29 via GitHub API)

| Repository | URL | License | Verified item |
|---|---|---|---|
| AI_radiance (Windows port) | https://github.com/RobertBeckebans/AI_radiance | Apache-2.0 | branch `windows-port-2.9` @ `258422ed053c5d2616161917571b4aa9e064ca43` (2026-12-12, Robert Beckebans; “Merge radiance 2.9.0 from origin/main into the Windows port”) |
| Radiance upstream / mirror | https://github.com/asf0/radiance | Apache-2.0 | “Mirror of codeberg.org/StillDeadcode/radiance”; commit `689f554596d668c24efcf60f0ea74e47c7b01338` exists |
| KVMem | https://github.com/kvmem/kvmem | Apache-2.0 | `master` @ `10c1292` (base of the KVMem mix branch, `origin/master` in the lab clone) |

The original lab (`H:/RDNA3-Labs/radiance-2.9.0-qwen4-gfx1101`) also contains real git clones at `src/radiance` and `src/radiance-win`; `src/radiance-win` has remote `https://github.com/RobertBeckebans/AI_radiance.git` and HEAD `258422e`, confirming the upstream lineage.

## The local mix layer

The tested Radiance mix is a **local reconstruction** with synthetic local commit identities (`RDNA3LAB-KVMEM <local@rdna3lab.invalid>`, `RDNA3LAB KVMem Port <kvmem-port@local>`). It must not be represented as upstream Git history.

| Local object | URL/fork | Branch | Commit | Meaning |
|---|---|---|---|---|
| Radiance mix | `https://github.com/TawnyPancake932CHILTZ/AI_radiance` (placeholder) | `exp/2.2-2.9-mix-i8kv` | `1902525aa013bfbdf9c3af95270cad8c5eb0f2c0` | tested mixed Radiance source |
| KVMem mix | `https://github.com/TawnyPancake932CHILTZ/kvmem` (placeholder) | `exp/radiance-mix-i8-port` | `b589ab1b93d55033dbcef82a54c2f07901d23abc` | tested KVMem changes |
| Results repo | `https://github.com/TawnyPancake932CHILTZ/radiance-kvmem-mix-i8kv` | `main` | tag `v0.1.0-mix-exp` | reports, snapshots, data, audit |
| Clean 2.9 seed (not tested) | local only | `port/radiance-2.9-i8` @ `b71a7dc` | — | second-stage clean port seed; no mix results |
| Cleanup candidate (not revalidated) | local only | `exp/mix-cleanup-candidate` @ `45fbb4c` | — | dedup candidate; not in tested mix |

The local Radiance branch contains layers from multiple sources, not a single upstream lineage:

- `master` = local snapshot commit `da7e2c7`, message “Radiance 2.2.0 upstream 689f…” (a reconstructed snapshot, not upstream commit `689f...`)
- `kvmem-0.21-patched` @ `af5807b` = KVMem 0.21 Radiance 2.2 ABI43 integration patches; introduced files such as `core/runtime/step_observer.h` and `core/kvmem/*`
- `port-2.9-windows` / `exp/2.2-2.9-mix-i8kv` = 2.9 port + gfx1101/DFlash2/i8 fixes + KVMem port + observer fast path; tested at `1902525`
- `af5807b` is the source of the 2.2/KVMem-only files in the mix. KVMem upstream contains the corresponding `backends/patches/radiance-v2.2-kvmem.patch` (and related Radiance patches), which is the provenance trail for those layers.

The tested KVMem branch is based on upstream `kvmem/kvmem` `master` `10c1292` and contains 7 local commits:
`cad1992`, `8a9233b`, `fbf6e20`, `8569bb1`, `ed4da06`, `70d708a`, `b589ab1`.

## What our commits change

- **KVMem** `10c1292..b589ab1`: 11 files, all modified (`M`), no new files:
  `backends/radiance/CMakeLists.txt`, adapter `attention_capture.cpp`, `attention_kernel.hip`, `batched_observer.hpp`, `native_memory.cpp`, `native_pages.cpp`, `prefix_lease.hpp`, `request_monitor.hpp`, `statistics_capture.cpp`, `statistics_observer.cpp`, `statistics_observer.hpp`.
- **Radiance** `9671411..1902525`: 36 files, all modified (`M`), no new files. Includes the port/lifecycle/bounded-residency changes and the observer issue-ahead hooks (`core/engine.cpp`, `core/runtime/step_observer.h`).
- Patch series in `patches/` are **supplemental**:
  - `patches/radiance/0001..0005`: commits `9671411..1902525` (incremental; requires a base containing the 2.2/2.9/KVMem-0.21 layers)
  - `patches/kvmem/0001..0007`: commits `10c1292..b589ab1`
  They do **not** reconstruct the full mixed Radiance base from an upstream tag. Use the fixed branches/tag or the source snapshots.

## What is not included

- Qwen4-35B-A3B IQ4R-V4 DF2 model weights (43,512,446,976 bytes; separate license; SHA256 in MIX_FREEZE.md)
- ROCm/HIP SDK, Visual Studio Build Tools, CMake/Ninja, Python venv, build outputs
- User home paths, API keys, local desktop scripts, private files
- The clean 2.9 port as a tested artifact (it is only a parked seed)

## License / attribution

- Radiance: Apache-2.0, Copyright 2026 Deadcode and the radiance contributors; see `NOTICE` (from upstream) and https://github.com/asf0/radiance / https://codeberg.org/StillDeadcode/radiance.
- AI_radiance Windows port: Apache-2.0; Robert Beckebans and contributors; https://github.com/RobertBeckebans/AI_radiance.
- KVMem: Apache-2.0; https://github.com/kvmem/kvmem.
- Our patches/docs are provided under Apache-2.0 with upstream notices preserved. No endorsement by any upstream project is implied.

If you find a provenance error, please open an issue and cite the file/commit; we would rather correct it than overclaim.
