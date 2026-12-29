# Compatibility & usage guidance / 兼容性与使用引导

> **社区个人实验版本（非官方）**：本文件是个人社区实验记录的使用引导，不是 AMD / Radiance / AI_radiance / KVMem / Qwen 官方发布，未经官方审核；AI 代码审计不替代独立人工审查；不承诺维护。**不要用于生产、隐私或重要数据场景。**
> **Personal community experiment — unofficial; not for production; no endorsement implied.**

## 一句话

**本仓库的 KVMem fork 分支（`exp/radiance-mix-i8-port` @ `b589ab1`，以及它上面衍生的实验分支）只为「tested mix」那棵混合 Radiance 树（`1902525`）做了适配和验证；它不是能随便搭配任意 Radiance 版本的通用 KVMem。**

"不能用" 不是指 KVMem 本身不行，而是**这版适配没做**——换 Radiance 版本需要重新移植 + 重新回归。下面给你选择路线。

## 哪些情况可以直接用

| 你的情况 | 应该用什么 |
|---|---|
| 想复现 / 使用这套 tested mix（96K 逻辑上下文、prefix 续写等） | **固定组合**：Radiance mix `1902525` + KVMem mix `b589ab1` + Qwen4-35B-A3B IQ4R-V4 DF2 + i8 KV + DFlash2-7；照 `DEPLOYMENT.md` 和仓库示例配置；tag `v0.1.0-mix-exp` 固定了结果与快照 |
| 想试我们后续的 KVMem 实验分支（cleanup / selection-ahead / dflash-block-adaptive） | 它们都是 **同一棵混合 Radiance 树** 上的 KVMem 分支；按各自文档，且都只做过很有限的测试（见 CLEANUP_VALIDATION.md / DFLASH_ADAPTIVE_VALIDATION.md） |
| 只想要 KVMem 本身（别的后端 / 不用 Radiance） | 用上游 KVMem 的官方仓库及文档，不是这个 fork |

## 哪些情况不能直接套用

| 你的情况 | 现状 |
|---|---|
| 官方 Radiance **2.2** + 这版 KVMem | ❌ 不搭。KVMem 上游自己有针对 Radiance 2.2 的适配补丁（如 `backends/patches/radiance-v2.2-kvmem.patch`），请走上游那条线 |
| 官方 Radiance **2.9** / AI_radiance Windows port 2.9 + 这版 KVMem | ❌ 还没做。**clean Radiance 2.9 port 尚未完成**（只有 seed `port/radiance-2.9-i8 @ b71a7dc`，无测试） |
| 其他模型（非 Qwen4-35B-A3B） | ❌ 没验证；KV 布局不同，需要适配 |
| 其他 GPU / 非 Windows / 非 gfx1101 | ❌ 需按目标架构重新构建并独立验证；不能复用 gfx1101 二进制（见 README 可移植性范围） |
| 换 KVMem 版本（非 `b589ab1` 或其后代分支）配这棵混合树 | ❌ 不确保兼容；我们验证的是固定组合 |

## 为什么绑定在这棵混合树上

1. **Radiance observer hooks / capture API**：`step_observer.h`、`core/kvmem/*` 等 hook 只在混合树 `1902525` 里（由 mix 分支提供），别的 Radiance 树没有。
2. **Qwen4 专用 KV 布局**：QSA 辅助 KV 组（`kv_qsa_bkey` 等）、i8 KV、DFlash2 草稿窗口（2048）等处理只在这套组合上适配过。
3. **硬性参数限制**：适配层要求 `max-num-seqs=1`、引擎 prefix cache 关闭（`--no-prefix-cache`）、`tp=1` 或 `2` 等。
4. **只做了有限实测**：RX 7800 XT 16 GB / gfx1101 / Windows 11 / Qwen4-35B-A3B IQ4R-V4 DF2 / i8 KV；结果不能外推到别的版本。

## 如果想让这版 KVMem 配别的 Radiance（"不是不能用，是要引导"）

按这条路走，不要直接拼：

1. **选好目标 Radiance 版本**：例如官方 2.2（用上游 KVMem 的 2.2 patch 更省事）或 clean 2.9 seed `b71a7dc`（要自己把 KVMem adapter 移过去）。
2. **补齐 hooks**：目标树里没有的 observer hooks / `step_observer.h` / `core/kvmem/*` 要移植过去。
3. **适配 KV 布局 / 模型**：Qwen4 QSA、i8 KV、DFlash2 窗口等；换模型时重新核对。
4. **隔离构建**：新分支、新 build 目录、独立日志/结果。
5. **完整回归**：short / 15K / 90K / prefix / abort / 6500 / 数值正确性都要做；**不能引用 tested mix 的成绩**。
6. **写清限制**；只写实测过的结论。

（这个流程就是 ROADMAP 里的 **clean Radiance 2.9 port**，目前尚未做完。）

## 常见失败信号

- 构建/启动时找不到 `step_observer.h`、observer hook 或配置 require 失败（如 `use max-num-seqs 1 and no-prefix-cache`）；
- 启动正常但 `KVMEM_*` 日志行为不对 / capture 失败 / `invalid sequence observation batch`；
- 这些通常说明 **KVMem 适配与当前 Radiance 树不匹配**，不是"调个参数"能解决的。

## 参考

- [README.md](README.md) — 固定组合、范围、限制
- [MIX_FREEZE.md](MIX_FREEZE.md) — 固定 commit / tree / binary / config hash
- [DEPLOYMENT.md](DEPLOYMENT.md) — 手动复现教程（只针对 tested mix）
- [PROVENANCE.md](PROVENANCE.md) — 上游来源
- [DFLASH_ADAPTIVE_VALIDATION.md](DFLASH_ADAPTIVE_VALIDATION.md) — DFlash 实验（同样只配混合树）
- [ROADMAP.md](ROADMAP.md) — clean 2.9 port 等后续计划

---

## English summary

**Our KVMem fork branch (`exp/radiance-mix-i8-port` @ `b589ab1` and its experiment descendants) was adapted and validated only against the tested mixed Radiance tree (`1902525`).** It is not a general-purpose KVMem that can be paired with any Radiance version.

- ✅ **Tested mix**: pin Radiance `1902525` + KVMem `b589ab1`, follow `DEPLOYMENT.md` and the fixed config/tag. Results are limited to RX 7800 XT / gfx1101 / Windows / Qwen4-35B-A3B IQ4R-V4 DF2 / i8 KV.
- ❌ **Official Radiance 2.2**: use upstream KVMem's own Radiance 2.2 patch instead of this fork.
- ❌ **Official Radiance 2.9 / AI_radiance Windows-port 2.9**: not supported yet — the clean Radiance 2.9 port is not done (seed only).
- ❌ **Other models / GPUs**: require adaptation, rebuild and independent validation.

The binding is caused by (1) Radiance observer hooks / `step_observer.h` / `core/kvmem/*` present only in the mixed tree, (2) Qwen4-specific KV layout handling, (3) hard configuration limits (`max-num-seqs=1`, engine prefix cache off, TP1/2), and (4) very limited hardware/model validation.

If you want to use this KVMem with another Radiance version: port the hooks + adapter to that tree, isolate the build, run the full regression (short/15K/90K/prefix/abort/6500), and do not reuse tested-mix numbers. That is exactly the planned clean Radiance 2.9 port.

"It's not unusable" — it is usable for the documented combination; for any other Radiance version it needs porting and re-validation first.
