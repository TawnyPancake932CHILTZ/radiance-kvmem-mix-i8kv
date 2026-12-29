# 后续验证计划 / Follow-up Validation Plan (ROADMAP)

> **这是计划，不是结果。**  
> `45fbb4c`（cleanup candidate）目前仍是候选版本，尚未通过隔离重建后的完整回归，不纳入正式 A/B 证据。  
> 本文件位于 `main` 的后续提交，**不修改已公开的冻结 tag `v0.1.0-mix-exp`** 与其指向的验证记录。

## 0. 当前边界

- **已验证基线**：`v0.1.0-mix-exp` = Radiance `1902525` + KVMem `b589ab1` + results main @ `17c715b3...`。
- **候选版本**：`exp/mix-cleanup-candidate` @ `45fbb4c`。目标是把 decode `step_tokens_/sample_rows_` 的重复准备合并到 `begin()`；**目标是行为等价的重构，是否等价以隔离重建后的完整回归结果为准。**
- **前期线索，不是正式 A/B**：`45fbb4c` 之前是在共用的 `build-radiance-2.9-kvmem` 构建、共用 worker log 的情况下构建的；worker 启动遇到 `no 64.00 MiB pinned staging window`。这些日志只用于定位环境/构建/功能问题，**不能作为 cleanup 正式 A/B 结果**。
- **clean Radiance 2.9 port**：`experiments/radiance-2.9-clean`，`port/radiance-2.9-i8` @ `b71a7dc`，只是第二阶段 seed，没有测试结果；与 cleanup 是两条不同路线。
- **冻结历史不动**：不移动、不重打 `v0.1.0-mix-exp`；不改写已公开 tag 的历史。

## 1. cleanup 验证：隔离优先

### 目录/环境隔离

```text
mix-v010/              # 固定 b589ab1（Radiance 1902525）
mix-cleanup/           # 固定 45fbb4c（Radiance 1902525）
build-v010/
build-cleanup/
results-v010/
results-cleanup/
logs-v010/
logs-cleanup/
ssd-cache-v010/
ssd-cache-cleanup/
```

- 源码隔离：独立分支 + 固定 commit；用独立 worktree / 工作目录，不在已验证目录上直接改。
- 构建隔离：独立 build 目录，不复用旧 EXE、DLL、缓存。
- 运行隔离：日志、状态目录、SSD cache、工作目录分开。
- 结果隔离：cleanup 结果不覆盖 `v0.1.0-mix-exp` 的报告，写入 `results-cleanup/` 或独立分支。
- 模型权重可共享只读使用。
- **除被测 commit 和必要的隔离路径外，模型哈希、配置、启动参数及环境版本应保持一致并逐项记录。**
  - 日志、SSD cache、状态目录等路径本来就必须不同；不字面追求所有参数完全相同。
  - 记录被测 commit、Radiance/KVMem commit、tree、EXE/DLL hash、模型 hash、配置 hash、环境版本、启动参数、路径差异。

### 失败归因规则

若 cleanup 启动/回归失败，**不直接判定 cleanup 代码回归，也不直接丢掉**：

1. 先保留候选分支并隔离；
2. 查看原始日志，区分：
   - 环境失败（如 pinned staging window、GPU 未释放）
   - 构建问题（工具链/缓存/路径）
   - 功能回归（observer/before/after 状态、crash、错误输出）
3. 记录日志原文与复现命令；
4. 确认原因后再决定修复、继续隔离或放弃。

### 验收矩阵（隔离重跑后才算数）

- 同一模型、prompt、上下文、温度、并发；
- 冷缓存 / 热缓存分开；
- 至少多次运行，报告中位数与波动范围；
- 回归项：
  - short request 正确性
  - 15K+1600 / 4500 reasoning
  - 90K early-fact 合成检索
  - prefix continuation（单独列缓存续写结果）
  - streaming abort（`KVMEM_AHEAD_STALE` + 后续请求）
  - boundary/pressure 行为
- 只有隔离重建并完成上述回归后，才能把 cleanup 结论写成“验证通过/未通过”；通过后再决定是否发布新版本/tag，不覆盖 v0.1.0。

## 1.1 cleanup 隔离重跑状态（2026-12-29）

- 已完成独立 worktree（`experiments/mix-cleanup/`）、独立 build（`experiments/build-cleanup/`）、logs/state/results/SSD cache 隔离。
- 结果在 `results-cleanup/`（不覆盖 v0.1.0 报告）；核心回归无 crash/失败：A/B、4500、90K 正确、prefix 命中、abort 恢复、6500 单样本。
- 仍需注意：A/B 是单次运行，cleanup 数值较高（34.9/37.3/42.3/38.7 vs baseline single 31.3/33.2/34.0/33.5），**不能据此宣称提速或统计等价**；需同环境多次运行/冷热缓存分开；cleanup candidate 仍保持候选，不改 v0.1.0 tag。
- 详见 `results-cleanup/README.md` 与 `CLEANUP_VALIDATION.md`。

## 2. 先补跑 6500 复读测试（低成本高优先级）

- 文档当前已说明：6500-token 跨 budget 的 “Hector Ruiz” 语义复读是**早期 build 曾观察到**，**尚未在 tested mix `b589ab1` 重跑**；不能直接写成 frozen mix 的确定缺陷。
- 先在 tested mix（隔离的 `mix-v010` 环境）重跑 6500 high reasoning，保留完整输出和 `KVMEM_SELECTION_SUMMARY`。
- 确认之前，loop guard 任务只写成“待验证风险”。
- 如果确认存在：loop guard 应**默认可选**，保留原始输出，避免误删正常代码块或文学性重复；触发阈值、关闭开关、日志字段要可审计。
- 如果 frozen mix 不再复现：在报告中更新为“早期 build 观察到，tested mix 未复现（单样本）”，不夸大修复效果。

## 2.1 已做的 tested mix 补跑（2026-12-29）

- 在 `b589ab1` + `1902525` 上重跑 joint high/high 19K → 6500：prefix hit `19008`、TTFT 1.0 s、decode 39.0 tok/s、`finish=length`、`rounds=4 spill=6`。
- 特定 “Hector Ruiz” 词未出现（0 次），duplicate lines/40-char chunks=0；但尾部仍有事实漂移与 “Also...” 列表式重复。
- 结论：单样本下未复现之前那种具体循环，**不能写成已修复**；loop guard 仍待做，6500 作为单次复跑报告。

## 3. clean Radiance 2.9 port（第二阶段）

- 目标：回答混合版本里哪些改动真正必要、能否摆脱 2.2 历史依赖、速度/正确性是否保持、哪些部分适合上游。
- 从 `port/radiance-2.9-i8 @ b71a7dc` 出发，分层移植 KVMem 相关改动；独立构建、独立测试、独立结果。
- **mix 的 31–38 tok/s、90K、prefix 99.3 tok/s 等结果不得算作 clean port 的验证结果。**
- 若失败，记录失败点和需要从 2.2 迁移的具体依赖，不强行包装。

## 4. 上游 PR / RFC

- **RFC** 可以直接引用原始 mix commit `1902525` 作为设计与实验依据。
- **PR 不应直接拿混合树里的原始提交**；应以 `1902525` 为参考，把最小 observer hooks 提取到目标上游的干净 base：
  - `StepObserver::observer_pipeline()`
  - `can_issue_ahead()`
  - `mark_ahead()`
  - engine opt-in `pipelining_` 逻辑
- PR 只包含可独立构建和测试的 opt-in 改动；验证**不启用 KVMem 时默认路径行为不变**。
- KVMem prefix cache 部分（native passthrough 捕获、loan recall）可从 KVMem 侧拆成独立 PR/issue；不要与 Radiance 改动混成一个巨 patch。

## 5. DFlash adaptive depth：限定与回归

- 本实验原则上不修改 KVMem 源码，但 adaptive depth 会改变 acceptance length、调度和状态提交节奏，可能影响 KVMem capture/restore。
- **必须回归 accepted-state、KV capture/restore 和 abort 状态一致性，不能只做速度与接受率测试。**
- 除了 `draft_n_accepted / draft_n`，还应保留：
  - 短文本正确性
  - 至少一组长上下文测试
  - 冷/热缓存区分
- 若采用，需记录配置、重复次数、中位数/范围，并核对与 tested mix 的差异。

## 6. 性能比较：冻结实测 vs 统计基准

- 当前单次数据是 **冻结实测**，不是统计基准；继续保持原样记录。
- 后续比较 cleanup / clean port / adaptive depth 时统一：
  - 相同模型、prompt、上下文、温度、并发；
  - 冷缓存/热缓存分开；
  - 多次运行，报告中位数与波动范围；
  - 尽量固定 GPU 温度/时钟状态并记录环境。
- prefix continuation 的 99.3 tok/s 是缓存续写结果，**单列，不与冷请求速度合并**。

## 7. 快照归档与冻结历史

- 当前 `v0.1.0-mix-exp` tag 指向的 commit 保留原始 `snapshots/*.tar.gz`；**不改写/不移动公开 tag 或历史**。
- 如果想消除 GitHub 50MB 推荐值 warning，只在后续 `main` 上移除大文件，并把快照放到 GitHub Release assets：
  - Release asset 的 SHA256 必须与仓库 `snapshots/SHA256SUMS` 原值一致；
  - 下载链接指向**固定 Release tag/URL**，不要指向会变化的 `latest`；
  - `v0.1.0-mix-exp` tag 仍能取得原快照（tag 历史保留）。
- 该迁移尚未执行；执行前先验证 tag 可取回原快照。

## 8. SSD-only：两档配置 + 实际 I/O 证据

- 拆成两档：
  1. **减少 host cache**（例如从 2048 MiB 降低到更小）
  2. **host=0 的真正 SSD-only**
- 用实际 spill/restore、SSD/IO 日志或计数证据确认 SSD 参与，不能只看环境变量或开关。
- 记录配置、KVMem 统计、TTFT、正确性和失败模式；与 RAM-backed 配置对照。
- 在没有证据前，不宣称 SSD-only 已验证。

## 8.1 DFlash adaptive 实验状态（2026-12-29，独立环境）

- 新环境 `H:\RDNA3LAB-DFlash-Adaptive`；KVMem `exp/dflash-block-adaptive` @ `775464f`（父 tested mix `b589ab1`），Radiance `1902525` 未变。
- 补丁：1 个文件 +9/-3：允许 block drafter 用 `--draft-window adaptive`；adaptive/min-accept 时关闭 ahead 快路径。
- 结果（15K+1600，temp 0）：fixed K=7 51.2 / 56.2；adaptive 55.6 / 59.8 / 47.4；min-accept 3.0 48.2 tok/s。**无稳定提速；fixed K=7 仍是推荐。**
- 仅一个场景，不是完整回归（90K/prefix/abort/6500 未在该分支测试）；`--draft-depth adaptive` 仍缺 kernel。详见 `DFLASH_ADAPTIVE_VALIDATION.md`。
- 审计：`results-dflash-block-adaptive/CODE_AUDIT.md`；许可证：KVMem/Radiance Apache-2.0，ADL SDK MIT（`LICENSES/AMD-ADL-MIT.txt`）。

## 9. 建议执行顺序

1. 隔离重跑 cleanup candidate（独立 worktree/build/log/state/results）
2. 在 tested mix 补跑 6500 high reasoning（确认复读是否仍在）
3. clean Radiance 2.9 port（独立 build/test/results）
4. 上游 RFC/PR 拆分（前缀缓存、observer hooks）
5. loop guard（先确认、默认可选）
6. 完整 pressure pipeline / adaptive depth / SSD-only benchmark
7. 统计数据与发布更新（只更新 main/新 tag，不改 v0.1.0）

> 本计划可以继续更新；任何新结果必须标注对应隔离环境、commit、配置和构建哈希。`v0.1.0-mix-exp` 的冻结验证记录保持不变。

## 10. 2026-12-29 状态更新（clean port / 上游节奏 / 决策）

### 10.1 混合版成分（已量化，见 MIX_COMPOSITION.md）

- 文件级：94.8%（2242/2365）与 clean 2.9 逐字节一致；2.2.0 上游独有 = 0 文件。
- 文本行级：99.6% 与 clean 2.9 相同；2.2 独有 0.0%（8 行）；混合特有 0.4%（4,280 行）。
- 相对 clean 2.9 的文本差异：+4,904 / −218 行（约 5,122 行、113 个文本文件）。
- 结论：混合版主体就是 2.9；“2.2 成分”主要是 KVMem 0.21 的 Radiance 2.2 ABI43 整合层（`af5807b`）并入 2.9 后的净差异。

### 10.2 clean Radiance 2.9 port 摸底（未完成，WIP 本地）

- 新分支/worktree：`port/radiance-2.9-kvmem` @ `79db6aa`（`H:/RDNA3LAB-KVMEM/experiments/clean-port-attempt`），**未推送**。
- 已 cherry-pick 5 个 KVMem port 提交（`a2fda2f`、`85e8d1c`、`690d460`、`a403d2e`、`98631b6`），并同步 CMake / `core/kvmem` / `core/platform` / 多个 observer 接口头文件。
- 构建进展：能编到 KVMem adapter；当前卡在链接层缺 `KVManager` 的 2.2 方法（`mirror_adapter_metadata`、`FullTable`、`window_epoch/window_floor` 等）和 `Ctx::kv_observe_live` 等——这些钩子来自 `af5807b`（218 文件 / +8,402 行），不在那 5 个 port 提交里。
- 判断：**从 clean seed 重做 clean port 成本高、收益有限**（混合版已 99.6% 是 2.9）；暂停，不再硬啃。WIP 保留作探索记录。

### 10.3 上游节奏与决策（2026-12-29）

- Radiance 上游很快：v2.2.0 2026-11-19 → v2.9.0 2026-12-10（21 天）→ v2.13.0 2026-12-23（再 13 天）。
- KVMem：2.2.0 ABI43 支持 2026-11-23 加入（2.2.0 发布 4 天后）；**尚无 2.9 支持**；最新 release 是 v0.20.poly2（2026-12-13，PolyStrata）。
- KVMem 整体非常活跃（12-29 仍大量合并 PR；12-29 还改过 radiance-v2 补丁），但 Radiance 后端跟进明显慢于 Radiance 发布节奏；最新 Radiance 专属 release 是 v0.19.rad1（2026-11-13，1.17 时代）。
- 决策：**不向 upstream 提 issue / RFC / PR（用户决定）**；**不做 clean port**；等待官方适配 KVMem 的新版本（2.9+）。期间只做维护/可选小项。
- 参考：`COMPATIBILITY.md`（兼容性引导）、`REPRODUCE_STEP_BY_STEP.md`（1:1 复现）。

### 10.4 待办（可选）

- loop guard（可选、默认关）——未做。
- DFlash adaptive / variable-row ahead —— 已记限制（`DFLASH_ADAPTIVE_VALIDATION.md`），暂停。
- 完整 pressure pipeline、SSD-only、统计基准 —— 未做。
- 官方支持 2.9+ 后再评估迁移。
