# 一比一复现步骤（大白话版）

> **先看两条，很重要：**
> 1. 这是**社区个人实验版本（非官方）**，不是 AMD / Radiance / KVMem / Qwen 官方发布，未经官方审核；AI 代码审计不代替人工审查。**不要用于生产、隐私或重要数据。**
> 2. **如果 KVMem 官方版本已经正式支持 Radiance 2.9.0，并覆盖 I8KV、observer hooks、prefix cache 这些功能，就建议不要再选用这套混合版，直接迁移官方新版。** 版本兼容性细节见 [COMPATIBILITY.md](COMPATIBILITY.md)。

本指南只针对 **tested mix 固定组合**（Radiance `1902525` + KVMem `b589ab1`）。别的 Radiance 版本不能照这个 1:1 做。

英文版：[REPRODUCE_STEP_BY_STEP.en.md](REPRODUCE_STEP_BY_STEP.en.md)　·　更细的技术教程：[DEPLOYMENT.md](DEPLOYMENT.md)

---

## 0. 复现条件（尽量一致，差太多就不叫 1:1）

**硬件（我们实测的机器）**

| 部件 | 型号 / 规格 |
|---|---|
| CPU | AMD Ryzen 7 3800X（8 核 16 线程，最高 4.4 GHz） |
| 内存 | 32 GB（4 × 8 GB）DDR4-3200 |
| 主板 | ASUS ROG STRIX B550-A GAMING；BIOS 3621（2025-01-13） |
| 显卡 | AMD Radeon RX 7800 XT 16 GB，RDNA3 / gfx1101；驱动 32.0.32031.5009 |
| 系统盘 C: | HYV1TBX3(Pro) 1 TB NVMe |
| 实验盘 H: | WD_BLACK SN7100 2 TB NVMe（源码、构建、KVMem SSD cache 都在这里） |
| 其他盘 | WDC WD2500BEVT 250 GB HDD、WDC WD5000AAKX 500 GB HDD |
| 系统 | Windows 11 专业版，build 26200，64 位 |

**软件 / 工具链（我们用的版本）**

| 项 | 版本 / 路径（实验室路径） |
|---|---|
| ROCm/HIP SDK | **ROCm 10.1.0-gfx110x**（`H:\LocalAI\sdk\rocm-10.1.0-gfx110x`）；`hipconfig --version` = **7.16.26385-7da43026e4**（HIP 7.16.26385, git `7da43026e4`） |
| C++ 工具链 | **Visual Studio 2022 Build Tools 17.14.47**（installation 17.14.38010.16），**MSVC 19.44.35230**，Windows SDK **10.0.26100.0** |
| CMake / Ninja | **CMake 4.5.2** / **Ninja 1.13.2** |
| Python | **Python 3.12.16** 虚拟环境；`psutil 7.2.2`，pip 26.3.1（只用于脚本/控制台；worker 是 C++） |
| Git | 2.55.0.windows.3（走 fork 方式时用） |
| 模型 | Qwen4-35B-A3B IQ4R-V4 DF2 `.rad`，43,512,446,976 字节 |
| 空闲磁盘 | 至少 ~120 GB（模型 43.5 GB + 源码/构建 + SSD cache） |
| 首次耗时 | 装好工具链后，构建约 8–15 分钟；从零装工具链可能 1–2 小时 |

**固定源码与配置**

- Radiance mix：`1902525aa013bfbdf9c3af95270cad8c5eb0f2c0`
- KVMem mix：`b589ab1b93d55033dbcef82a54c2f07901d23abc`
- 结果/文档 tag：`v0.1.0-mix-exp`
- 模型 SHA256：`42C97CE4664D49C44579F32807631CF003EE82DC49C9C21DE20C72CED1739F3D`
- 关键配置：`max-model-len 98304`、`max-num-seqs 1`、`max-num-batched-tokens 256`、`kv-cache-dtype i8`、`state-cache-dtype f32`、`num-speculative-tokens 7`、`draft-window fixed`、`host-pool-mib 8192`、`host-headroom-mib 4096`、`gpu-headroom-mib 1024`；KVMem：`budget 24576`、`block 128`、`replay 512`、`sink 128`、`recent 256`、`cache-sessions 1`、`host 2048 MiB`、`disk 8192 MiB`；环境变量 `RAD_KVMEM_PIPE=1`。

> 如果你不是 RX 7800 XT / gfx1101 / Windows，这不是本文能 1:1 复现的；先看 [COMPATIBILITY.md](COMPATIBILITY.md)。

## 1. 取源码（两种方式二选一）

本文用 `$LAB = 'H:\radiance-kvmem'` 作示例。**路径不同就统一替换**（并改 build 脚本和 config 里的路径）。

### 方式 A（推荐，和冻结快照一致）：Release 附件

去 [Pre-release 页面](https://github.com/TawnyPancake932CHILTZ/radiance-kvmem-mix-i8kv/releases/tag/v0.1.0-mix-exp) 下载：

- `radiance-mix-source.tar.gz`
- `kvmem-mix-source.tar.gz`

校验并解压（PowerShell）：

```powershell
$LAB = 'H:\radiance-kvmem'
New-Item -ItemType Directory -Force $LAB | Out-Null
Set-Location $LAB

Get-FileHash .\radiance-mix-source.tar.gz -Algorithm SHA256
#  期望 42F10A90000EDDCD74FE17088577628862349C5B9A1BD4BF3675265C7252BABB
Get-FileHash .\kvmem-mix-source.tar.gz -Algorithm SHA256
#  期望 84AC83B1CF2689CF68B49126B26DD7C731661DA35DA36F7DF36A079D2B56C24E

New-Item -ItemType Directory -Force experiments\radiance-2.2-base | Out-Null
tar -xzf .\radiance-mix-source.tar.gz -C experiments\radiance-2.2-base
# 解压出 experiments\radiance-2.2-base\radiance-mix-i8kv → 改名为脚本里的长名字
Rename-Item experiments\radiance-2.2-base\radiance-mix-i8kv radiance-689f554596d668c24efcf60f0ea74e47c7b01338

New-Item -ItemType Directory -Force src | Out-Null
tar -xzf .\kvmem-mix-source.tar.gz -C src
Rename-Item src\kvmem-mix-i8-port src\kvmem
```

### 方式 B：Git fork

```powershell
git clone -b exp/2.2-2.9-mix-i8kv https://github.com/TawnyPancake932CHILTZ/AI_radiance.git $LAB\experiments\radiance-2.2-base\radiance-689f554596d668c24efcf60f0ea74e47c7b01338
git -C $LAB\experiments\radiance-2.2-base\radiance-689f554596d668c24efcf60f0ea74e47c7b01338 checkout 1902525aa013bfbdf9c3af95270cad8c5eb0f2c0

git clone -b exp/radiance-mix-i8-port https://github.com/TawnyPancake932CHILTZ/kvmem.git $LAB\src\kvmem
git -C $LAB\src\kvmem checkout b589ab1b93d55033dbcef82a54c2f07901d23abc
```

> 不要拿上游 AI_radiance / KVMem 的当前分支硬拼——那不等于这棵混合树。

## 2. 放模型并核对

把模型放到：

```text
<LAB>\models\qwen4-35b-a3b\qwen4-35b-a3b-iq4r-v4-df2-1215.rad
```

核对大小和 SHA256：

```powershell
(Get-Item "$LAB\models\qwen4-35b-a3b\qwen4-35b-a3b-iq4r-v4-df2-1215.rad").Length  # 43512446976
Get-FileHash "$LAB\models\qwen4-35b-a3b\qwen4-35b-a3b-iq4r-v4-df2-1215.rad" -Algorithm SHA256
# 42C97CE4664D49C44579F32807631CF003EE82DC49C9C21DE20C72CED1739F3D
```

模型权重不在本仓库，请按模型自己的许可获取。

## 3. 取结果仓里的配置和脚本

```powershell
git clone https://github.com/TawnyPancake932CHILTZ/radiance-kvmem-mix-i8kv.git $LAB\results
# 或下载 zip 解压到 $LAB\results
Copy-Item $LAB\results\configs\qwen4-35b-a3b-iq4r-kvmem.example.yaml $LAB\configs\qwen4-35b-a3b-iq4r-kvmem.yaml
Copy-Item $LAB\results\scripts\build-kvmem-2.9.example.cmd $LAB\scripts\build-kvmem-2.9.cmd
```

把 `$LAB\configs\qwen4-35b-a3b-iq4r-kvmem.yaml` 里的 `H:/radiance-kvmem` 全部换成你的 `$LAB` 路径（若你用的就是 `H:\radiance-kvmem` 则不用改）。

## 4. 装工具链（一次）

1. **Visual Studio 2022 Build Tools** 勾选「使用 C++ 的桌面开发」：确认 `vcvars64.bat` 存在。
2. **ROCm/HIP 10.1.0-gfx110x** 解压/安装到例如 `H:\LocalAI\sdk\rocm-10.1.0-gfx110x`。
3. **CMake 4.5.2**、**Ninja 1.13.2** 放好，并把 bin 加进 PATH（构建脚本里会显式设置）。
4. **Python 3.12** 建一个 venv（`python -m venv $LAB\venv`），装 `psutil`（跑 A/B 脚本/监控用）。worker 本身是 C++，不依赖 Python 运行时。

> 工具链版本/路径不同可能会构建失败——那就不算 1:1。

## 5. 改 build 脚本并构建

打开 `$LAB\scripts\build-kvmem-2.9.cmd`，把开头这些改成你的实际路径：

- `LAB` → 你的 `LAB`
- `SRC` → `%LAB%\experiments\radiance-2.2-base\radiance-689f554596d668c24efcf60f0ea74e47c7b01338`
- `RAD_ROCM_ROOT` → 你的 ROCm 目录
- `RAD_VCVARS` → 你的 `vcvars64.bat`
- `RAD_BUILD` → `%LAB%\experiments\build-radiance-2.9-kvmem`
- `RAD_TMP` → `%LAB%\experiments\tmp-kvmem`
- `PATH` → 你的 CMake / Ninja bin
- 最后一行 `-DRAD_KVMEM_SOURCE_DIR=` → `H:/你的LAB/src/kvmem`（注意是正斜杠）

然后构建（普通 cmd，约 8–15 分钟，需要 499 步）：

```powershell
Set-Location $LAB
$env:RAD_TARGETS = 'radiance-kvmem-server'
cmd.exe /d /c "call scripts\build-kvmem-2.9.cmd > build.log 2>&1"
# 返回码应为 0；看 build.log 尾部
```

构建产物应在 `$LAB\experiments\build-radiance-2.9-kvmem\`：

- `bin\radiance-kvmem-server.exe`
- `radiance_home\kernels\libr3d.dll`、`libgeneric.dll`、`libref.dll`
- `radiance_home\quantizers\libquant.dll`
- `radiance_home\architectures\qwen4exp_fp8.dll`

（第一次构建失败，多半是 ROCm/VS/CMake/Ninja 路径不对；看 `build.log` 里的第一个 error。）

## 6. 启动 worker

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

- 首次加载约 **50–70 秒**；等它监听 `http://127.0.0.1:18652`。
- 确认 ready：`Invoke-RestMethod http://127.0.0.1:18652/v1/models`
- **不要同时开两个 worker**；重启前停掉旧进程并等 **60–120 秒**（如果报 `pinned staging window`，再等久一点，不是代码 bug）。
- 注意：`--no-prefix-cache` 关的是引擎自带的 prefix cache；**KVMem prefix 缓存由 `--kvmem-cache-sessions 1` 开**，两者别搞混。
- 控制台不是必需的；有控制台就用 `scripts/start-kvmem-console.example.ps1` 的模式。

## 7. 跑测试，对照结果

```powershell
$env:KVMEM_LAB = $LAB
python scripts\kvmem_ab_bench.py http://127.0.0.1:18652 my-check
```

**预期（冻结实测单次，仅供对照，不是硬性阈值）**

| 项目 | 预期 |
|---|---|
| A/B short / 15K prose / 15K reasoning / clean | ~31.3 / 33.2 / 34.0 / 33.5 tok/s（无 KVMem 基线 35.0 / 45.4 / 44.8 / 39.1） |
| 90K early-fact | 回答正确：`COBALT-LANTERN-5827`、`4862 元`、`林博士`；TTFT ~177 s；`rounds=254 spill=597 restore=95` |
| Prefix continuation | `cached_tokens=15040`；TTFT 从 ~21.6 s 降到 ~1.2 s；日志 `KVMEM_PREFIX_RESUME exact_prefix=1` |
| 4500 reasoning | ~38.3 tok/s，`finish=length`，`rounds=0` |

- **主要看正确性和 KVMem 计数**（facts 是否答对、cached_tokens / rounds / spill / restore / prefix resume）；tok/s 会随 GPU 状态浮动，不要拿单次数值当严格门槛。
- 90K/4500/prefix 的完整 prompt 和步骤见 [EXPERIMENT_REPORT.md](EXPERIMENT_REPORT.md) 与 [DEPLOYMENT.md](DEPLOYMENT.md) §9。
- 复现出来若有明显不同（例如 90K 答错、`rounds` 一直是 0、prefix 命中不了），先看 `worker.stderr.log` 里的 `KVMEM_*` 日志。

## 8. 如果你不是这套硬件 / 系统

- 别的 RDNA3 型号：需要针对目标架构重新构建并独立验证；不能复用 gfx1101 二进制。
- 别的系统/别的 Radiance 版本：见 [COMPATIBILITY.md](COMPATIBILITY.md) 的路线选择。
- 官方 KVMem 一旦支持 Radiance 2.9.0 + 本实验功能 → **优先迁移官方版本，不建议继续用这个混合分支**。

## 9. 已知限制 / 别期待什么

- ≤64K 普通场景：无 KVMem 基线更快。
- 6500 high 长推理：tested mix 单次复跑没复现早先的 "Hector Ruiz" 具体词循环，但尾部仍有事实漂移/列表式重复；loop guard 未做。
- 完整 pressure pipeline、DFlash adaptive depth、SSD-only、clean 2.9 port 都还没做完。
- 仅 RX 7800 XT / gfx1101 / Windows 11 / 指定模型 i8 KV / 单 GPU 验证过；不是生产版本、没有维护承诺。

---

许可证：见 [LICENSE](LICENSE)、[NOTICE](NOTICE)、[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)；KVMem/Radiance 为 Apache-2.0。本指南和本仓库新文档同为 Apache-2.0。无任何官方背书。
