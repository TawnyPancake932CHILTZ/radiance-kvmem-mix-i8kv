# patched series (supplemental)

These are `git format-patch` exports from the frozen mix commits:

- `kvmem/` — `10c1292..b589ab1` (7 commits, 11 modified files)
- `radiance/` — `9671411..1902525` (5 incremental commits, 36 modified files)

**They are NOT a standalone replay of the mixed Radiance tree.** The mixed Radiance branch contains 2.2/2.9/KVMem layers and a reconstructed base; `9671411` and earlier layers are required for the Radiance patches. Use the fixed branches/tag or the source snapshots in `snapshots/` for exact reproduction.

`kvmem` patches apply cleanly on top of upstream `kvmem/kvmem` base `10c1292` (tested branch `exp/radiance-mix-i8-port`). The Radiance patches are for code review/upstream discussion, not for building from a clean AI_radiance 2.9 checkout.
