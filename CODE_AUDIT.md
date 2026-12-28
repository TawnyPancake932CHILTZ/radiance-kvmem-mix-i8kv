# CODE_AUDIT

Scope: the code changes we made on top of the mixed Radiance/KVMem base, plus a check of where the non-clean files came from. This is a best-effort engineering audit, not a legal certification.

## What was checked

Commit ranges:
- KVMem: `10c1292..b589ab1` (tested mix; 7 commits)
- Radiance: `9671411..1902525` (5 port/observer commits on the local mix branch)

Commands/checks run:
- `git diff --name-status` / `git diff --stat` for both ranges
- `git diff --check` (whitespace)
- added-line scan for `http://`, `https://`, `Copyright`, `SPDX`, `GPL`, `MIT License`, `BSD`, `StackOverflow`, `github.com`, `author`, `Author`
- added-line scan for `PROBE`, `TODO`, `FIXME`, `XXX`, `DEBUG`, `std::cerr`, `std::cout`
- duplicate `#include` scan; build with project toolchain; source-level review of the observer fast path / fallback / abort paths
- `git log --diff-filter=A` for files present in the mix but absent from clean 2.9

## Findings

- **No new files** in either of our commit ranges: all changes are modifications (`M`).
  - KVMem: 11 files modified
  - Radiance: 36 files modified
- **No external code markers** found in added lines (no new license/URL/author/copy-paste markers).
- **Whitespace check** passed for both ranges.
- **No leftover probe/debug statements** were found in our diff. Retained runtime diagnostics are intentional and documented:
  - `KVMEM_AHEAD_STALE` — orphaned ahead step after client abort
  - `KVMEM_PIPE_DEGRADED` — fail-safe when an ahead step unexpectedly needs capture
  - `KVMEM_PREFIX_SKIP` — why a retained prefix was not resumed
- **Files not present in clean 2.9** in the local mix (`core/runtime/step_observer.h`, `core/kvmem/*`, etc.) were added by `af5807b` (“KVMem 0.21 Radiance 2.2 ABI43 integration patches”), not by our later commits. KVMem upstream has `backends/patches/radiance-v2.2-kvmem.patch` and related patches as the corresponding integration source; these are Apache-2.0 KVMem upstream materials. They are the 2.2/KVMem layer of the mix, not anonymous files.
- **Cleanup candidate**: `45fbb4c` removes a duplicate decode token/sample computation and a redundant inactive check. It built cleanly but was not runtime-retested before this freeze, so it is excluded from the tested mix. Do not apply `b589ab1` results to it.
- Build warning observed: one existing sign-compare warning in `statistics_observer.cpp` (`int32_t` vs `uint32_t` at terminal-state check). No new build errors; linker warning about `--build-id=sha1` is from the Windows toolchain.

## What is ours vs upstream

- Upstream: Radiance 2.9.0 / AI_radiance Windows port / KVMem 0.21; the 2.2/KVMem integration files from `af5807b` and KVMem upstream patches.
- Local port commits (`73540b0`, `5a442e6`, `f5e4e90`, `3852952` on Radiance; `cad1992`, `8a9233b` on KVMem) and our later feature/fix commits (`fbf6e20`, `8569bb1`, `ed4da06`, `70d708a`, `b589ab1`, `1902525`) were written in this lab with AI assistance.
- The code is AI-assisted. It was generated/integrated while looking at this repository's context and build/test feedback. It was not copied from a separate unknown source in this session; no external copy markers were found. We cannot prove that generated text is statistically unlike anything in model training data; that is a limitation of LLM-assisted code in general. Human review and `git blame` are encouraged.

## Known limitations of this audit

- Not a full legal review or a formal license scan of every file in the 2.2/2.9/KVMem layers; upstream `NOTICE`/license files should be preserved and reviewed.
- The local Radiance Git history is reconstructed, so commit authorship here is not proof of upstream provenance; use the upstream repos/commits documented in PROVENANCE.md.
- No exhaustive similarity search against public code was performed.
- We did not re-audit unrelated upstream code beyond the changed files and the file-origin map.

## Recommended before public push

- [ ] Human diff review of the 11 KVMem + 36 Radiance changed files, especially the observer fast path and abort/boundary handling.
- [ ] Preserve upstream LICENSE/NOTICE and add AI-assisted disclosure (this file + README).
- [ ] Run a license scanner on the full source snapshot if publishing the whole tree (e.g., ScanCode) and resolve any third-party notices.
- [ ] Keep the tested mix frozen; do not silently mix cleanup/clean-port changes into `v0.1.0-mix-exp`.
