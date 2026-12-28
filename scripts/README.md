# scripts

Reference scripts from the lab; adapt paths before use. Nothing here is a one-click installer.

- `kvmem_ab_bench.py` — the four-case A/B benchmark. Set `KVMEM_LAB` to your lab root (default `H:/radiance-kvmem`); it writes `logs/ab-<label>.json`. Usage: `python kvmem_ab_bench.py http://127.0.0.1:18652 mix-check`.
- `build-kvmem-2.9.example.cmd` — build wrapper for the mixed Radiance/KVMem source. Edit `LAB`, `SRC`, `RAD_ROCM_ROOT`, `RAD_VCVARS`, `RAD_BUILD`, `RAD_TMP`, `PATH` and `-DRAD_KVMEM_SOURCE_DIR=`.
- `start-kvmem-console.example.ps1` — optional 18653 console launcher pattern (the copied web console itself is not included). It sets `RAD_KVMEM_PIPE=1`; the worker is started from the page or manually per DEPLOYMENT.md.

The tested mix's lab paths were under `H:/radiance-kvmem`; these examples use `H:/radiance-kvmem`. Replace as needed.
