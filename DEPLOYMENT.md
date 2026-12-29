# DEPLOYMENT - manual reproduction tutorial

> **Experimental / mixed.** Read the Upstream Supersession Notice at the top of [README.md](README.md) first. This is not a clean Radiance 2.9 port and not a production installer.  
> This tutorial is written for the exact tested mix: Radiance `1902525` + KVMem `b589ab1` + Qwen4-35B-A3B IQ4R-V4 DF2 + i8 KV + DFlash2-7, Windows + RX 7800 XT (gfx1101), 16 GB VRAM, 32 GB system RAM.


> **Architecture scope:** this guide and the tested binaries target RDNA3/gfx11, with validation only on RX 7800 XT / gfx1101 / Windows. Other RDNA3 models are potentially portable at the architecture level but must be rebuilt from source for their target architecture and independently validated (numerical correctness, long-context recall, KVMem eviction, performance). Do not reuse the gfx1101 binaries directly; identical results are not guaranteed.

> **KVMem compatibility:** the KVMem branch used here is adapted only to the tested mixed Radiance tree — see [COMPATIBILITY.md](COMPATIBILITY.md).

## Honest difficulty assessment

**First-time manual reproduction: not easy.** Expect roughly **1–2 hours** if you already know Windows C++/ROCm builds, and longer if you do not. The hard part is the toolchain, not the URL/API:

- You must install/point to **ROCm/HIP 10.1.0 gfx110x**, **VS 2022 Build Tools**, **CMake 4.5.2**, **Ninja 1.13.2**; paths differ per machine.
- The model is **43.5 GB** and its weights are not in this repo.
- The mix is a **mixed source tree**, not a clean upstream tag; use the pinned commits/tag or snapshots.
- 16 GB VRAM is tight; startup can fail transiently (`pinned staging window`); first launch can take 50–70 s.
- The lab's web console is not included here; the tutorial starts the worker **directly from the command line**.
- Once the build exists, starting the worker and running the smoke tests is straightforward (minutes). Building the same binary from scratch is the hard 80%.

If you only have a few minutes, a **prebuilt binary release** (not included) would be the easy path. This tutorial documents the full source build.

## 1. Prerequisites

Tested environment:

| Item | Tested value |
|---|---|
| GPU | AMD RX 7800 XT 16 GB, gfx1101 |
| OS | Windows 11 build 26200 (x64) |
| CPU/RAM | AMD CPU / 31.9 GB RAM |
| ROCm/HIP | ROCm 10.1.0-gfx110x SDK (lab path `H:/LocalAI/sdk/rocm-10.1.0-gfx110x`); `hipconfig --version` = 7.16.26385-7da43026e4 (HIP 7.16.26385, git 7da43026e4) |
| Compiler | Visual Studio 2022 Build Tools 17.14.47 (installation 17.14.38010.16), MSVC 19.44.35230, Windows SDK 10.0.26100.0; `vcvars64.bat` |
| CMake / Ninja | CMake 4.5.2 / Ninja 1.13.2 |
| Python | Python 3.12.16 virtualenv; psutil 7.2.2 (scripts/console only) |
| Git | 2.55.0.windows.3 |
| Model | Qwen4-35B-A3B IQ4R-V4 DF2 `.rad`, 43,512,446,976 bytes |
| Free disk | model + source/build + SSD cache; reserve ≥120 GB to be safe |

You need a **working ROCm/HIP SDK that supports gfx1101** and a matching VS C++ toolchain. If your ROCm version/paths differ, expect build errors; the tested mix was built against the versions above.

## 2. Directory layout

The lab layout (paths can be adapted, but keep the same relative shape or edit the script):

```text
<LAB_ROOT>/
  experiments/
    radiance-2.2-base/
      radiance-689f554596d668c24efcf60f0ea74e47c7b01338/   # Radiance mix tree (or any path)
    build-radiance-2.9-kvmem/                              # build output + radiance_home
    tmp-kvmem/
  src/
    kvmem/                                                 # KVMem mix tree
  models/
    qwen4-35b-a3b/
      qwen4-35b-a3b-iq4r-v4-df2-1215.rad
  configs/
    qwen4-35b-a3b-iq4r-kvmem.yaml
  scripts/
    build-kvmem-2.9.cmd
  kvmem-ssd-cache/                                         # SSD cache directory
  venv/Scripts/python.exe
```

For this repo, replace `<LAB_ROOT>` with e.g. `H:/radiance-kvmem`. The lab used `H:/radiance-kvmem`; paths in docs/configs are placeholders.

## 3. Get the exact source

### Option A - source snapshots (preferred for exactness)

Extract and verify:

```powershell
# verify hashes first
Get-FileHash -Algorithm SHA256 .\snapshots\*.tar.gz
# expected: see snapshots/SHA256SUMS
tar -xzf .\snapshots\radiance-mix-i8kv-1902525.tar.gz -C <LAB_ROOT>\experiments\radiance-2.2-base\
# archive prefix: radiance-mix-i8kv/
tar -xzf .\snapshots\kvmem-mix-i8-port-b589ab1.tar.gz -C <LAB_ROOT>\src\
# archive prefix: kvmem-mix-i8-port/ (rename to kvmem if your script expects src/kvmem)
```

Tarballs contain the exact trees; they do not contain Git history. Use the fixed commits/tag in [MIX_FREEZE.md](MIX_FREEZE.md) to verify.

### Option B - Git forks (owner `TawnyPancake932CHILTZ`)

```powershell
git clone -b exp/2.2-2.9-mix-i8kv https://github.com/TawnyPancake932CHILTZ/AI_radiance.git radiance-win
git -C radiance-win checkout 1902525aa013bfbdf9c3af95270cad8c5eb0f2c0

git clone -b exp/radiance-mix-i8-port https://github.com/TawnyPancake932CHILTZ/kvmem.git kvmem
git -C kvmem checkout b589ab1b93d55033dbcef82a54c2f07901d23abc
```

> Do not clone upstream AI_radiance and expect the patches to reproduce the mix. The mix contains 2.2/2.9/KVMem layers; use the frozen branch/tag or snapshots. `patches/` are supplemental, not a standalone replay.

## 4. Toolchain setup

1. Install **Visual Studio 2022 Build Tools** with “Desktop development with C++”; verify:
   ```powershell
   & 'C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat'
   ```
2. Install **ROCm/HIP 10.1.0** for Windows/gfx110x to e.g. `H:\LocalAI\sdk\rocm-10.1.0-gfx110x`. Set `RAD_ROCM_ROOT` in the build script.
3. Install **CMake 4.5.2** and **Ninja 1.13.2**; add their bin dirs to `PATH` (the build script does this explicitly).
4. Create a Python 3.12 venv (`python -m venv <LAB_ROOT>\venv`); install `psutil` if you use a console/monitor. The worker itself is C++.

## 5. Model

Copy the Qwen4 IQ4R-V4 DF2 container to:

`<LAB_ROOT>/models/qwen4-35b-a3b/qwen4-35b-a3b-iq4r-v4-df2-1215.rad`

Verify:

```powershell
(Get-Item .\models\qwen4-35b-a3b\qwen4-35b-a3b-iq4r-v4-df2-1215.rad).Length   # 43512446976
(Get-FileHash -Algorithm SHA256 .\models\qwen4-35b-a3b\qwen4-35b-a3b-iq4r-v4-df2-1215.rad).Hash
# 42C97CE4664D49C44579F32807631CF003EE82DC49C9C21DE20C72CED1739F3D
```

Weights are not redistributed here; use the model's own license/download. If its name/path differs, edit the `--model` path and config.

## 6. Build the KVMem worker

Use the tested mix source (not the clean port, not the cleanup candidate).

1. Copy `scripts/build-kvmem-2.9.example.cmd` to `<LAB_ROOT>/scripts/build-kvmem-2.9.cmd` and edit the variables at the top: `LAB`, `SRC`, `RAD_ROCM_ROOT`, `RAD_VCVARS`, `RAD_BUILD`, `RAD_TMP`, `PATH`, and the `-DRAD_KVMEM_SOURCE_DIR=` argument.
2. From a normal `cmd.exe`:
   ```bat
   set RAD_TARGETS=radiance-kvmem-server
   call H:\radiance-kvmem\scripts\build-kvmem-2.9.cmd > build.log 2>&1
   ```
   The lab invocation was:
   ```powershell
   $env:RAD_TARGETS='radiance-kvmem-server'
   cmd.exe /d /c "call H:\radiance-kvmem\scripts\build-kvmem-2.9.cmd > build.log 2>&1"
   ```
3. Expected outputs under `<LAB_ROOT>/experiments/build-radiance-2.9-kvmem/`:
   - `bin/radiance-kvmem-server.exe`
   - `radiance_home/kernels/libr3d.dll`, `libgeneric.dll`, `libref.dll`
   - `radiance_home/quantizers/libquant.dll`
   - `radiance_home/architectures/qwen4exp_fp8.dll`
4. Check the log; a clean build should end at linking `radiance-kvmem-server.exe`. Compare exe hash with `MIX_FREEZE.md` only if you use the identical toolchain/source; the lab exe was `73F109E5...`.
5. Common build failures: wrong `vcvars64`, missing ROCm include/lib path, missing CMake/Ninja in `PATH`, stale build directory, wrong `RAD_KVMEM_SOURCE_DIR`. Start with a clean `build-radiance-2.9-kvmem` if configuration is stale.

## 7. Config and environment

Copy `configs/qwen4-35b-a3b-iq4r-kvmem.example.yaml` to `<LAB_ROOT>/configs/qwen4-35b-a3b-iq4r-kvmem.yaml` and replace `H:/radiance-kvmem` with your `LAB_ROOT`. Key settings that produced the frozen results:

- `max-model-len: 98304`, `max-num-batched-tokens: 256`, `max-num-seqs: 1`
- `kv-cache-dtype: i8`, `state-cache-dtype: f32`
- `num-speculative-tokens: 7`, `draft-window: fixed`, `--kvmem-drafter dflash2`
- `host-pool-mib: 8192`, `host-headroom-mib: 4096`, `gpu-headroom-mib: 1024`
- KVMem `budget-tokens: 24576`, `block-tokens: 128`, `replay-tokens: 512`, `sink-tokens: 128`, `recent-tokens: 256`
- `cache-sessions: 1`, host cache 2048 MiB, SSD 8192 MiB, disk path exists/writable
- **`RAD_KVMEM_PIPE=1`** for the observer issue-ahead fast path

## 8. Start the worker manually

```powershell
$env:RAD_KVMEM_PIPE = '1'
$exe = '<LAB_ROOT>\experiments\build-radiance-2.9-kvmem\bin\radiance-kvmem-server.exe'
$args = @(
  '--model','<LAB_ROOT>\models\qwen4-35b-a3b\qwen4-35b-a3b-iq4r-v4-df2-1215.rad',
  '--radiance-home','<LAB_ROOT>\experiments\build-radiance-2.9-kvmem\radiance_home',
  '--host','127.0.0.1','--port','18652','--served-model-name','qwen4-35b-a3b-iq4r',
  '--kernels','libr3d,libgeneric,libref','--tp','1',
  '--max-num-seqs','1','--max-model-len','98304','--max-num-batched-tokens','256',
  '--gpu-headroom-mib','1024','--host-pool-mib','8192','--host-headroom-mib','4096',
  '--kv-cache-dtype','i8','--state-cache-dtype','f32',
  '--placement','expert_tiered','--ngram-placement','disk','--embedding-placement','vram',
  '--reasoning-effort','none','--num-speculative-tokens','7','--draft-window','fixed',
  '--mm-max-patches','0','--no-prefix-cache','--prefix-cache-mib','0',
  '--kvmem-budget','24576','--kvmem-block-tokens','128','--kvmem-replay-tokens','512',
  '--kvmem-query-tokens','256','--kvmem-query-replay-tokens','512','--kvmem-host-mib','2048',
  '--kvmem-sink-tokens','128','--kvmem-recent-tokens','256','--kvmem-cache-sessions','1',
  '--kvmem-rolling-generation','--kvmem-drafter','dflash2',
  '--kvmem-disk-mib','8192','--kvmem-disk-path','<LAB_ROOT>\kvmem-ssd-cache'
)
& $exe @args *> '<LAB_ROOT>\logs\worker.stderr.log'
```

- First launch in the lab took **~50–70 s** to load; wait for the OpenAI endpoint.
- Check: `curl http://127.0.0.1:18652/v1/models` or `Invoke-RestMethod`.
- `--no-prefix-cache` disables the **engine's** built-in prefix cache; **KVMem prefix cache is enabled by `--kvmem-cache-sessions 1`**. Do not confuse them.
- `--kvmem-drafter dflash2` and `RAD_KVMEM_PIPE=1` are both required for the tested pipeline behavior.
- The lab's 18653 web console is optional and not in this repo; a directly launched worker is sufficient. If you have a `console-kvmem` copy, `scripts/start-kvmem-console.example.ps1` shows the launcher pattern (not required).

## 9. Smoke tests

1. **Short request** (≈31 tok/s in the tested mix):
   ```powershell
   python scripts/kvmem_ab_bench.py http://127.0.0.1:18652 smoke-copy
   ```
   Or use any `/v1/chat/completions` client with model `qwen4-35b-a3b-iq4r`.
2. **A/B**: `kvmem_ab_bench.py` takes about 2–3 minutes for four cases; expected tested-mix numbers are in [EXPERIMENT_REPORT.md](EXPERIMENT_REPORT.md). Baseline is faster for ≤64K.
3. **90K early-fact**: use the exact synthetic prompt in EXPERIMENT_REPORT; expected answer `COBALT-LANTERN-5827`, `4862 元`, `林博士`; TTFT ~177 s in this lab.
4. **Prefix continuation**: two-turn 15K prompt; check response `usage.prompt_tokens_details.cached_tokens=15040` and log `KVMEM_PREFIX_RESUME exact_prefix=1`; TTFT should drop to ~1–2 s.
5. **Abort**: optional; disconnect a streaming request early; log should show `finish=abort` then `KVMEM_AHEAD_STALE`; next request should still work.

## 10. Stop / restart notes

- Stop the worker process; wait **60–120 seconds** before restarting.
- Rapid restarts can fail with `load: no 64.00 MiB pinned staging window (the load needs 8); free host memory`. This happened repeatedly in the lab even with ~18 GB RAM available and was **not** a code bug. Wait longer and retry; do not loop restarts rapidly.
- If startup fails, read the last lines of `worker.stderr.log`; the real reason is usually in the startup report above the final OOM line.
- Keep `kvmem-ssd-cache` on a local, writable SSD; do not point it at a network drive.

## 11. What is not included / what would make reproduction easier

Not included: model weights, ROCm/HIP SDK, Visual Studio, CMake/Ninja, Python venv, build outputs, lab web console, local desktop launchers.

A human reproducing this from scratch should expect to debug the C++/HIP/Windows toolchain. What would make it easier:

- a prebuilt binary + runtime DLL bundle for the exact tested commit;
- a Docker image (not tested here; ROCm/Windows makes this nontrivial);
- a pinned toolchain bundle or explicit install links for ROCm/VS/CMake;
- a one-command `run` script that waits for pinned staging and retries startup;
- a downloadable model snapshot (license permitting).

**Bottom line:** the experiment is reproducible with the frozen commits/snapshots and this guide, but it is a **high-effort lab reproduction**, not a one-click install. The core runtime/startup/test steps are straightforward once the exact toolchain and model are in place.
