# 发布与审计总报表

日期：2026-12-29　｜　结果仓 main：`4f8cbbe`（本报表提交前的 main）　｜　冻结 tag：`v0.1.0-mix-exp`（指向 `17c715b3…`，未移动）

> ⚠️ **社区个人实验版本（非官方）**：本项目是个人发起的社区实验，不是 AMD / Radiance / AI_radiance / KVMem / Qwen 官方版本，未经官方审核或官方测试。AI 代码审计不能替代独立人工审查。**不要用于生产、隐私或重要数据场景**；不承诺维护。
> 如果 KVMem 官方版本已正式支持 Radiance 2.9.0 并覆盖 I8KV / observer hooks / prefix cache，**建议停用本混合版，迁移官方新版**。

---

## 一、已发布内容

### 1.1 结果仓与 Pre-release

| 项 | 值 |
|---|---|
| 结果仓 | `TawnyPancake932CHILTZ/radiance-kvmem-mix-i8kv`（https://github.com/TawnyPancake932CHILTZ/radiance-kvmem-mix-i8kv） |
| main | `4f8cbbe`（截至本报表；之后只会追加文档/后续实验，不改冻结 tag） |
| Tag | `v0.1.0-mix-exp`：annotated tag 对象 `51bc3622…` → commit `17c715b3555d9071ca656318e5e6ac66da78fbd6`，**未移动** |
| 唯一 Release | https://github.com/TawnyPancake932CHILTZ/radiance-kvmem-mix-i8kv/releases/tag/v0.1.0-mix-exp |
| Release 标题 | `v0.1.0-mix-exp — Experimental Radiance 2.2/2.9 + KVMem/I8KV` |
| 属性 | **Pre-release = true**，不是 Latest；只发在结果仓，两个 fork 均无 Release |
| 附件 | 共 7 个，全部 uploaded，发布后未替换（见下表） |
| 仓库简介 | `⚠️ 社区个人实验版本（非官方，勿用于生产）｜Radiance 2.2/2.9 mixed experimental build with KVMem/I8KV …` |
| Topics | `experimental, gfx1101, kvmem, local-llm, radiance, rdna3` |

**Release 附件（7）**

| 附件 | 大小 | SHA256 / 备注 |
|---|---:|---|
| `radiance-mix-source.tar.gz` | 80,570,918 B | `42f10a90000eddcd74fe17088577628862349c5b9a1bd4bf3675265c7252babb` |
| `kvmem-mix-source.tar.gz` | 15,015,883 B | `84ac83b1cf2689cf68b49126b26dd7c731661da35da36f7df36a079d2b56c24e` |
| `validation-logs.zip` | 76,517 B | `7ec6f83ea14222e28f0102bcdb7a84699c72e4a5ac51908850e2e6473a5bb909`（脱敏 data/logs + JSON） |
| `SHA256SUMS` | 513 B | 上述附件校验 |
| `RESULTS.md` | 12,950 B | 实验报告 |
| `REPRODUCING.md` | 12,559 B | 手动复现教程 |
| `PROVENANCE.md` | 5,388 B | 来源/许可审计 |

Release 文案（多次更新，附件未动）已包含：社区个人实验版本警告、固定组合与结果摘要、范围/限制、上游 Supersession、架构可移植性范围、**兼容性引导**；以及社区个人实验声明。

### 1.2 两个 fork（只放源码分支 + tag，无 Release）

| 仓库 | 分支 | commit | tag |
|---|---|---|---|
| `TawnyPancake932CHILTZ/AI_radiance` | `exp/2.2-2.9-mix-i8kv` | `1902525aa013bfbdf9c3af95270cad8c5eb0f2c0` | `v0.1.0-mix-exp` |
| `TawnyPancake932CHILTZ/kvmem` | `exp/radiance-mix-i8-port` | `b589ab1b93d55033dbcef82a54c2f07901d23abc` | `v0.1.0-mix-exp` |
| `TawnyPancake932CHILTZ/kvmem` | `exp/dflash-block-adaptive`（DFlash 实验，审计后保留） | `775464f9eee9f79ae0c3328139969d04b0a19f66` | 无 |

**仅本地、未推送**：`exp/mix-cleanup-candidate` @ `45fbb4c`；`exp/selection-interval-ahead`（worktree 未提交）；`exp/dflash-adaptive-pipe`（worktree 含临时诊断，未提交）；`radiance-2.9-clean` 的 `kvmem-radiance-2.9-port` / `port/radiance-2.9-i8` @ `b71a7dc`（clean 2.9 seed，未推、未测）。

### 1.3 结果仓 main 的文档与数据

| 内容 | 位置 |
|---|---|
| 顶部警示 + 固定组合 + 范围 + 测试 + 限制 + AI 分工 | `README.md` |
| **兼容性引导（KVMem↔Radiance 版本）** | `COMPATIBILITY.md` |
| **一比一复现步骤（大白话，中英）** | `REPRODUCE_STEP_BY_STEP.md` / `.en.md` |
| 详细手动教程 / 难度评估 | `DEPLOYMENT.md` |
| 精确组合/哈希（tag 冻结依据） | `MIX_FREEZE.md` |
| 测试结果报告 | `EXPERIMENT_REPORT.md` |
| 6500 复跑、cleanup 隔离验证 | `data/`、`CLEANUP_VALIDATION.md`、`results-cleanup/` |
| **DFlash 自适应实验（独立于 v0.1.0）** | `DFLASH_ADAPTIVE_VALIDATION.md` / `.en.md`、`results-dflash-block-adaptive/`（README 中英、CODE_AUDIT、results JSON、logs、遥测脚本、SHA256SUMS） |
| 社区文章 | `HEYBOX_REPORT.md` |
| 来源/许可/审计 | `PROVENANCE.md`、`CODE_AUDIT.md`、`THIRD_PARTY_NOTICES.md`、`LICENSES/AMD-ADL-MIT.txt`、`LICENSE`、`NOTICE`、`AUTHORS.md`、`ORIGIN.md` / `.en.md`、`UPSTREAM_SUPERSESSION.md` |
| 后续计划 | `ROADMAP.md` |
| 快照 / 补丁 / 配置 / 脚本 / 数据 | `snapshots/`、`patches/`、`configs/`、`scripts/`、`data/` |

### 1.4 已发布的核心结果（摘要）

**tested mix（Radiance `1902525` + KVMem `b589ab1`；RX 7800 XT 16GB / gfx1101 / Windows）**

| 项目 | 结果 |
|---|---|
| A/B short / 15K prose / 15K reasoning / clean | 31.3 / 33.2 / 34.0 / 33.5 tok/s（无 KVMem 基线 35.0 / 45.4 / 44.8 / 39.1） |
| 90K early synthetic fact | **正确**（`COBALT-LANTERN-5827 / 4862 / 林博士`）；TTFT 177.1 s；decode 35.8 tok/s；`rounds=254 spill=597 restore=95` |
| 15K + 4500 reasoning | 38.3 tok/s，`rounds=0` |
| Prefix continuation | cached 15040；TTFT 21.6 s → **1.18 s**；99.3 tok/s（仅续写，单列） |
| Streaming abort | `KVMEM_AHEAD_STALE`；worker 存活，下一请求正常 |
| 6500 high | 单次复跑：未复现 “Hector Ruiz” 词循环；尾部仍有事实漂移/“Also…”式列表；**loop guard 仍 open** |

**cleanup candidate `45fbb4c`（独立环境验证，仍是候选，不进 tag）**：A/B 34.9 / 37.3 / 42.3 / 38.7；4500 41.0；90K 正确，TTFT 173.0 s，decode 38.7；prefix 1.24 s；6500 45.9；无 crash。单次样本，不能宣称提速/统计等价。

**DFlash 自适应（独立实验，`exp/dflash-block-adaptive` @ `775464f`）**：改 1 文件 +9/−3；让 `--draft-window adaptive`（block drafter）和 `--draft-min-accept` 可运行、不再崩；但速度无稳定提升（fixed K=7 51.2/56.2；adaptive 55.6/59.8/47.4；min-accept 48.2 tok/s），**仍推荐 fixed K=7**；只测 15K+1600 单场景，不是完整回归。

**总体边界**：≤64K 无 KVMem 基线更快；仅 RX 7800 XT / gfx1101 / Windows 11 / 指定模型配置实测；结果不适用于 clean 2.9 port 或其它 Radiance 版本。

---

## 二、审计记录

### 2.1 初始 tested mix 审计（`CODE_AUDIT.md`，发布前）

- 范围：KVMem `10c1292..b589ab1`、Radiance `9671411..1902525`（本地 port/observer 提交）。
- 检查：`git diff --name-status/--stat`、`git diff --check`、新增行扫描外部 URL/Copyright/SPDX/GPL/MIT/StackOverflow/github/author、PROBE/TODO/FIXME/DEBUG/cerr/cout、重复 include；项目工具链构建；observer fast path / fallback / abort 走读；用 `git log --diff-filter=A` 核对非 clean 文件来源。
- 结果：**无新增文件**（KVMem 11 个、Radiance 36 个文件均为修改）；新增行**无外部代码/许可标记**；空白检查通过；无遗留 probe（保留的 `KVMEM_AHEAD_STALE` / `KVMEM_PIPE_DEGRADED` / `KVMEM_PREFIX_SKIP` 是刻意保留的诊断）；`af5807b` 等上游来源文件已说明；cleanup candidate 未进 freeze；1 个已有 sign-compare 警告；toolchain 的 `--build-id=sha1` 链接警告。
- 局限：非法律审查；本地 Radiance 历史为重建、不能当上游 provenance 证明；未做相似度搜索；未重新审计无关上游代码。
- **仍待人工**：KVMem 11 + Radiance 36 文件的人工 diff 复核；全量许可证扫描；独立人工审查。这些在 `CODE_AUDIT.md` 的「Recommended before public push」中仍是未勾选的建议项。

### 2.2 DFlash adapter 审计（`results-dflash-block-adaptive/CODE_AUDIT.md`）

- 范围：`exp/dflash-block-adaptive` @ `775464f` 相对 `b589ab1`（1 个 commit，1 个文件 `backends/radiance/adapter/statistics_observer.cpp`，+9/−3）；Radiance 仍 `1902525`。
- 检查：无新文件；`git diff --check` 通过；新增行无外部 URL/许可/TODO/调试/私密路径；`pipeline_enabled_` 相关 guard 全部一致；隔离构建 499 步 exit 0（exe `6EE520C6…`）；运行证据（15K+1600，4 次）。
- 发现/风险：是缓解而非根因修复（关闭 ahead）；只测 1 个场景，**未测** 90K / prefix / abort / 6500 / 多轮 / cold start；adaptive 下 temp=0 输出 hash 不完全一致（窗口按实测时间选）；`RAD_KVMEM_PIPE=1` 在 adaptive/min-accept 时会不生效（新日志 `KVMEM_PIPE_DISABLED`）；min_accept 非 block 时也会保守关 pipeline。
- 结论：可作为**实验性分支/报告**公开（带完整 caveats），**不能称已验证修复 / 不宜合入上游**；人工复核 + 全回归待做。
- 流程说明：该分支**先推 fork、后补审计**（审计中已如实写明）；审计后未改该 commit。

### 2.3 发布后纠正的问题

| 问题 | 处理 | 提交 |
|---|---|---|
| `results-cleanup/SHA256SUMS` 9/10 不符、`results-dflash-block-adaptive/SHA256SUMS` 12/13 不符（git 换行规范化后哈希变了） | 按仓库 LF 字节统一重算；复核两个目录 **0 mismatch**（cleanup 11 项、dflash 14 项） | `9b71db3` |
| DFlash 公开报告里混入 HWiNFO / 无感重启 / 电源建议等个人环境内容 | 删除那些段；改为中性的「GPU 遥测（测试时）」；同时清理根汇总 | `fb6710e` |
| 缺英文版 | 加 `README.en.md`、`DFLASH_ADAPTIVE_VALIDATION.en.md`、`REPRODUCE_STEP_BY_STEP.en.md` 及互链 | `115a3fb`、`4f8cbbe` |
| 缺测试平台 | 补 CPU/内存/主板/GPU/硬盘/OS 到中英报告；补精确工具链版本（ROCm 10.1.0-gfx110x / HIP 7.16.26385、VS 2022 Build Tools 17.14.47 / MSVC 19.44.35230 / Win SDK 10.0.26100.0、CMake 4.5.2、Ninja 1.13.2、Python 3.12.16 / psutil 7.2.2、Git 2.55.0） | `6f24c65`、`4f8cbbe` |
| 可能被误当官方版 | README 顶部 / MIX_FREEZE / DFlash 报告加「社区个人实验版本（非官方）」横幅；Release 文案、仓库简介、topics 同步；Upstream Supersession 保留 | `46a45fd`（+ 后来文案修订） |
| KVMem 只能配混合 Radiance，换版本会被误用 | 新增 `COMPATIBILITY.md` 并链到 README/DEPLOYMENT/MIX_FREEZE/DFlash/Release | `7475e66` |
| 复现条件/步骤不够易懂 | 新增中英 `REPRODUCE_STEP_BY_STEP`，含硬件/工具链精确版本、命令、预期结果 | `4f8cbbe` |

### 2.4 许可证合规

- KVMem / Radiance 均为 **Apache-2.0**；fork / 结果仓均保留 `LICENSE`；Radiance `NOTICE` 保留。
- KVMem 无上游 NOTICE；修改文件（`statistics_observer.cpp`）无原始版权头——以 commit message + `results-dflash-block-adaptive/CODE_AUDIT.md` + `THIRD_PARTY_NOTICES.md` 作为改动告知。
- `THIRD_PARTY_NOTICES.md` 增补了 KVMem fork 分支说明与 **AMD ADL SDK（MIT）** 署名；`LICENSES/AMD-ADL-MIT.txt` + 脚本头部含 AMD 版权与 MIT 全文。
- 模型权重**不发布**；未发布 key / 私有 prompt / 未脱敏崩溃转储；日志路径已脱敏（`<LAB>` / `<MATURE_ENV>` / `<USER>`）。
- 无任何 AMD / Radiance / AI_radiance / KVMem / Qwen 背书。

### 2.5 未完成 / 进行中（未发布）

- **`exp/dflash-adaptive-pipe`**（本地、含临时诊断）：验证「只对 min-accept 关 ahead、adaptive 保留 ahead」——**仍崩**，诊断显示 ahead plan `count=6` 但实际 `batch_n_tok=4`（`KVMEM_OBS_SHAPE`）；说明 adaptive window 与 ahead 在 KVMem 下也不兼容。该结果尚未写入仓库。
- `exp/selection-interval-ahead`：阴性结果，本地未推。
- clean Radiance 2.9 port：仅 seed（`b71a7dc`），无测试。
- loop guard、完整 pressure pipeline、DFlash adaptive depth（`--draft-depth adaptive` 缺 `dflash_couple_propose` kernel）、SSD-only、统计基准、正式统计 A/B 等：均未做。
- 监控端口 / 原版网页端 1:1 复制：之前提过但未做（另话）。

---

## 三、一句话状态

**可复现的 tested mix 与唯一 Pre-release 已冻结（tag 未动）；cleanup 隔离验证与 DFlash 自适应实验已公开并各自附审计/限制；许可证、社区个人实验声明、兼容性引导、一比一复现指南已补齐；仍缺独立人工审查、全回归与 clean 2.9 port。**
