# Data

Selected raw response JSONs and sanitized logs. Paths/usernames were replaced with `<LAB>` / `<USER>`; JSONs are otherwise raw. Per-test commit/config mapping is in [../MIX_FREEZE.md](../MIX_FREEZE.md).

- `ab-mix-tested.json` — tested mix A/B, cache-sessions=1, pipe=1 (short 31.3, 15K prose 33.2, 15K reasoning 34.0, clean 33.5 tok/s)
- `ab-mix-tested-4500.json` — tested mix 15K+4500 high reasoning, 38.3 tok/s, rounds=0
- `test-prefix-continuation-mix-tested.json` — tested mix prefix continuation, cached 15040, TTFT 1.18 s
- `test-early90k-mix-tested.json` — tested mix 90K synthetic early-fact retrieval, correct, TTFT 177.1 s
- `test-mix-tested-pressure-high-6500.json` — tested mix 6500 high reasoning with prefix hit; rounds=4 spill=6; no crash; specific “Hector Ruiz” loop not reproduced in this single sample, but tail still had factual drift/“Also…” list repetition; loop guard open
- `ab-baseline.json` — no-KVMem baseline A/B (35.0/45.4/44.8/39.1)
- `ab-kvmem-budget24576.json`, `ab-kvmem-pipeline-final.json`, `ab-kvmem-pipe-4500.json` — earlier builds; **not tested mix results**
- `test-prefix-pressure-high.json`, `test-prefix-pressure-high-dry.json`, `test-prefix-pressure6500-fixed.json` — earlier builds' pressure/repetition evidence; not tested mix results
- `logs/mix-tested-2026-12-28.stderr.log` — tested mix worker log (A/B, 90K, 4500, prefix, abort)
- `logs/mix-tested-2026-12-28-build.log` — tested mix build log

Synthetic facts (`COBALT-LANTERN-5827` / `4862 元` / `林博士` / `2027-03-19`) are invented for retrieval tests only. The 90K prompt is synthetic filler + those facts; do not treat as real data.
