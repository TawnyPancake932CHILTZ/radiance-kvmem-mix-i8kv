# 1:1 reproduction, step by step (plain-language version)

> **Read these two first:**
> 1. This is a **personal community experiment (unofficial)** — not an AMD / Radiance / KVMem / Qwen official release and not reviewed by them. AI-performed code audit is not a substitute for independent human review. **Do not use it in production, with private data, or for anything important.**
> 2. **Once an official KVMem release supports Radiance 2.9.0 and covers I8KV, observer hooks and prefix caching, do NOT keep using this mixed build — migrate to the official release.** For version compatibility see [COMPATIBILITY.md](COMPATIBILITY.md).

This guide covers only the **tested mix** combination (Radiance `1902525` + KVMem `b589ab1`). Other Radiance versions cannot follow this 1:1.

中文版：[REPRODUCE_STEP_BY_STEP.md](REPRODUCE_STEP_BY_STEP.md) · more detailed technical tutorial: [DEPLOYMENT.md](DEPLOYMENT.md)

---

## 0. Reproduction conditions (keep them close; otherwise it is not 1:1)

**Hardware (the machine we measured)**

| Component | Model / spec |
|---|---|
| CPU | AMD Ryzen 7 3800X (8C/16T, up to 4.4 GHz) |
| Memory | 32 GB (4 × 8 GB) DDR4-3200 |
| Motherboard | ASUS ROG STRIX B550-A GAMING; BIOS 3621 (2025-01-13) |
| GPU | AMD Radeon RX 7800 XT 16 GB, RDNA3 / gfx1101; driver 32.0.32031.5009 |
| System drive C: | HYV1TBX3(Pro) 1 TB NVMe |
| Lab drive H: | WD_BLACK SN7100 2 TB NVMe (sources, build, KVMem SSD cache) |
| Other disks | WDC WD2500BEVT 250 GB HDD; WDC WD5000AAKX 500 GB HDD |
| OS | Windows 11 Pro, build 26200, 64-bit |

**Software / toolchain (the versions we used)**

| Item | Version |
|---|---|
| ROCm/HIP SDK | **ROCm 10.1.0-gfx110x**; `hipconfig --version` = **7.16.26385-7da43026e4** (HIP 7.16.26385, git `7da43026e4`) |
| C++ toolchain | **Visual Studio 2022 Build Tools 17.14.47** (installation 17.14.38010.16), **MSVC 19.44.35230**, Windows SDK **10.0.26100.0** |
| CMake | **4.5.2** |
| Ninja | **1.13.2** |
| Python | **3.12.16** venv; `psutil 7.2.2`; pip 26.3.1 (Python only for scripts/console) |
| Git | 2.55.0.windows.3 (for the fork option) |
| Model | Qwen4-35B-A3B IQ4R-V4 DF2 `.rad`, 43,512,446,976 bytes |
| Free disk | ≥ ~120 GB (model 43.5 GB + sources/build + SSD cache) |
| First-time time | build ~8–15 min once toolchain exists; 1–2 h from a bare machine |

**Fixed sources and config**

- Radiance mix: `1902525aa013bfbdf9c3af95270cad8c5eb0f2c0`
- KVMem mix: `b589ab1b93d55033dbcef82a54c2f07901d23abc`
- Results/docs tag: `v0.1.0-mix-exp`
- Model SHA256: `42C97CE4664D49C44579F32807631CF003EE82DC49C9C21DE20C72CED1739F3D`
- Key config: `max-model-len 98304`, `max-num-seqs 1`, `max-num-batched-tokens 256`, `kv-cache-dtype i8`, `state-cache-dtype f32`, `num-speculative-tokens 7`, `draft-window fixed`, `host-pool-mib 8192`, `host-headroom-mib 4096`, `gpu-headroom-mib 1024`; KVMem: `budget 24576`, `block 128`, `replay 512`, `sink 128`, `recent 256`, `cache-sessions 1`, `host 2048 MiB`, `disk 8192 MiB`; env `RAD_KVMEM_PIPE=1`.

> If you do not have RX 7800 XT / gfx1101 / Windows, this is not a 1:1 reproduction; read [COMPATIBILITY.md](COMPATIBILITY.md) first.

## 1. Get the source (choose A or B)

Examples use `$LAB = 'H:\radiance-kvmem'`. **Replace it if yours differs** (and update the build script and config).

### Option A (recommended; matches the frozen snapshots): Release assets

Download from the [Pre-release page](https://github.com/TawnyPancake932CHILTZ/radiance-kvmem-mix-i8kv/releases/tag/v0.1.0-mix-exp):

- `radiance-mix-source.tar.gz`
- `kvmem-mix-source.tar.gz`

Verify and extract (PowerShell):

```powershell
$LAB = 'H:\radiance-kvmem'
New-Item -ItemType Directory -Force $LAB | Out-Null
Set-Location $LAB

Get-FileHash .\radiance-mix-source.tar.gz -Algorithm SHA256
#  expected 42F10A90000EDDCD74FE17088577628862349C5B9A1BD4BF3675265C7252BABB
Get-FileHash .\kvmem-mix-source.tar.gz -Algorithm SHA256
#  expected 84AC83B1CF2689CF68B49126B26DD7C731661DA35DA36F7DF36A079D2B56C24E

New-Item -ItemType Directory -Force experiments\radiance-2.2-base | Out-Null
tar -xzf .\radiance-mix-source.tar.gz -C experiments\radiance-2.2-base
# extracts experiments\radiance-2.2-base\radiance-mix-i8kv → rename to the long name the script expects
Rename-Item experiments\radiance-2.2-base\radiance-mix-i8kv radiance-689f554596d668c24efcf60f0ea74e47c7b01338

New-Item -ItemType Directory -Force src | Out-Null
tar -xzf .\kvmem-mix-source.tar.gz -C src
Rename-Item src\kvmem-mix-i8-port src\kvmem
```

### Option B: Git forks

```powershell
git clone -b exp/2.2-2.9-mix-i8kv https://github.com/TawnyPancake932CHILTZ/AI_radiance.git $LAB\experiments\radiance-2.2-base\radiance-689f554596d668c24efcf60f0ea74e47c7b01338
git -C $LAB\experiments\radiance-2.2-base\radiance-689f554596d668c24efcf60f0ea74e47c7b01338 checkout 1902525aa013bfbdf9c3af95270cad8c5eb0f2c0

git clone -b exp/radiance-mix-i8-port https://github.com/TawnyPancake932CHILTZ/kvmem.git $LAB\src\kvmem
git -C $LAB\src\kvmem checkout b589ab1b93d55033dbcef82a54c2f07901d23abc
```

> Do not just take current upstream AI_radiance / KVMem branches — that is not this mixed tree.

## 2. Put the model in place and verify

```text
<LAB>\models\qwen4-35b-a3b\qwen4-35b-a3b-iq4r-v4-df2-1215.rad
```

```powershell
(Get-Item "$LAB\models\qwen4-35b-a3b\qwen4-35b-a3b-iq4r-v4-df2-1215.rad").Length  # 43512446976
Get-FileHash "$LAB\models\qwen4-35b-a3b\qwen4-35b-a3b-iq4r-v4-df2-1215.rad" -Algorithm SHA256
# 42C97CE4664D49C44579F32807631CF003EE82DC49C9C21DE20C72CED1739F3D
```

The weights are not in this repo; obtain them under the model's own license.

## 3. Get the config and scripts from the results repo

```powershell
git clone https://github.com/TawnyPancake932CHILTZ/radiance-kvmem-mix-i8kv.git $LAB\results
# or download the zip and extract to $LAB\results
Copy-Item $LAB\results\configs\qwen4-35b-a3b-iq4r-kvmem.example.yaml $LAB\configs\qwen4-35b-a3b-iq4r-kvmem.yaml
Copy-Item $LAB\results\scripts\build-kvmem-2.9.example.cmd $LAB\scripts\build-kvmem-2.9.cmd
```

In `$LAB\configs\qwen4-35b-a3b-iq4r-kvmem.yaml`, replace every `H:/radiance-kvmem` with your `$LAB` (no edit needed if you use `H:\radiance-kvmem`).

## 4. Install the toolchain (once)

1. **Visual Studio 2022 Build Tools** with "Desktop development with C++"; confirm `vcvars64.bat` exists.
2. **ROCm/HIP 10.1.0-gfx110x** to e.g. `H:\LocalAI\sdk\rocm-10.1.0-gfx110x`.
3. **CMake 4.5.2** and **Ninja 1.13.2**, with their bin dirs in PATH (the build script sets them explicitly).
4. A **Python 3.12** venv (`python -m venv $LAB\venv`), install `psutil` (for scripts/monitoring). The worker itself is C++.

> Different toolchain versions/paths may fail to build — that would no longer be 1:1.

## 5. Edit the build script and build

Open `$LAB\scripts\build-kvmem-2.9.cmd` and set these at the top to your paths:

- `LAB` → your LAB
- `SRC` → `%LAB%\experiments\radiance-2.2-base\radiance-689f554596d668c24efcf60f0ea74e47c7b01338`
- `RAD_ROCM_ROOT` → your ROCm dir
- `RAD_VCVARS` → your `vcvars64.bat`
- `RAD_BUILD` → `%LAB%\experiments\build-radiance-2.9-kvmem`
- `RAD_TMP` → `%LAB%\experiments\tmp-kvmem`
- `PATH` → your CMake / Ninja bins
- the last line `-DRAD_KVMEM_SOURCE_DIR=` → `H:/your/LAB/src/kvmem` (forward slashes)

Then build (normal cmd; ~8–15 min; 499 steps):

```powershell
Set-Location $LAB
$env:RAD_TARGETS = 'radiance-kvmem-server'
cmd.exe /d /c "call scripts\build-kvmem-2.9.cmd > build.log 2>&1"
# exit code should be 0; check the tail of build.log
```

Expected outputs in `$LAB\experiments\build-radiance-2.9-kvmem\`:

- `bin\radiance-kvmem-server.exe`
- `radiance_home\kernels\libr3d.dll`, `libgeneric.dll`, `libref.dll`
- `radiance_home\quantizers\libquant.dll`
- `radiance_home\architectures\qwen4exp_fp8.dll`

(If the first build fails, the most likely cause is a wrong ROCm/VS/CMake/Ninja path — read the first error in `build.log`.)

## 6. Start the worker

```powershell
$env:RAD_KVMEM_PIPE = '1'
$LAB = 'H:\radiance-kvmem'
$exe = "$LAB\experiments\build-radiance-2.9-kvmem\bin\radiance-kvmem-server.exe"
$args = @(
  '--model', "$LAB\models\qwen4-35b-a3b\qwen4-35b-a3b-iq4r-v4-df2-1215.rad",
  '--radiance-home', "$LAB\experiments\build-radiance-2.9-kvmem\radiance_home",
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
  '--kvmem-disk-mib','8192','--kvmem-disk-path',"$LAB\kvmem-ssd-cache"
)
New-Item -ItemType Directory -Force "$LAB\logs" | Out-Null
& $exe @args *> "$LAB\logs\worker.stderr.log"
```

- First load takes ~**50–70 s**; wait until it listens on `http://127.0.0.1:18652`.
- Check readiness: `Invoke-RestMethod http://127.0.0.1:18652/v1/models`
- **Do not run two workers at once**; stop the old process and wait **60–120 s** before restarting (if you see `pinned staging window`, wait more — not a code bug).
- Note: `--no-prefix-cache` disables the engine's own prefix cache; **KVMem prefix caching is enabled by `--kvmem-cache-sessions 1`** — don't confuse them.
- The web console is optional; use the pattern in `scripts/start-kvmem-console.example.ps1` if you have one.

## 7. Run the tests and compare

```powershell
$env:KVMEM_LAB = $LAB
python scripts\kvmem_ab_bench.py http://127.0.0.1:18652 my-check
```

**Expected (frozen single runs, for reference only — not hard thresholds)**

| Test | Expected |
|---|---|
| A/B short / 15K prose / 15K reasoning / clean | ~31.3 / 33.2 / 34.0 / 33.5 tok/s (no-KVMem baseline 35.0 / 45.4 / 44.8 / 39.1) |
| 90K early-fact | correct answer: `COBALT-LANTERN-5827`, `4862 元`, `林博士`; TTFT ~177 s; `rounds=254 spill=597 restore=95` |
| Prefix continuation | `cached_tokens=15040`; TTFT ~21.6 s → ~1.2 s; log `KVMEM_PREFIX_RESUME exact_prefix=1` |
| 4500 reasoning | ~38.3 tok/s, `finish=length`, `rounds=0` |

- **Focus on correctness and KVMem counters** (facts right, cached_tokens / rounds / spill / restore / prefix resume); tok/s varies with GPU state — do not treat single-run numbers as hard thresholds.
- Full prompts and steps for 90K/4500/prefix are in [EXPERIMENT_REPORT.md](EXPERIMENT_REPORT.md) and [DEPLOYMENT.md](DEPLOYMENT.md) §9.
- If results differ obviously (90K wrong, `rounds` always 0, no prefix hit), look at `KVMEM_*` lines in `worker.stderr.log` first.

## 8. If you are not on this hardware / OS

- Other RDNA3 models: rebuild for the target architecture and validate independently; do not reuse gfx1101 binaries.
- Other OS / other Radiance versions: see [COMPATIBILITY.md](COMPATIBILITY.md).
- Once official KVMem supports Radiance 2.9.0 + the features used here → **prefer migrating to official; stop using this mixed branch**.

## 9. Known limits / what not to expect

- ≤64K normal use: the no-KVMem baseline is faster.
- 6500 high long reasoning: the tested-mix single rerun did not reproduce the earlier "Hector Ruiz" word loop, but the tail still showed factual drift / list-like repetition; no loop guard.
- Full pressure pipeline, DFlash adaptive depth, SSD-only and the clean 2.9 port are not done.
- Validated only on RX 7800 XT / gfx1101 / Windows 11 / the specified model with i8 KV / single GPU; not a production release; no maintenance promise.

---

License: see [LICENSE](LICENSE), [NOTICE](NOTICE), [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md); KVMem/Radiance are Apache-2.0. This guide and the repo's new docs are Apache-2.0 too. No official endorsement.
