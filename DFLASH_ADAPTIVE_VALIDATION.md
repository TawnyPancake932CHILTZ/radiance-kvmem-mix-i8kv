# DFlash 自适应窗口 / min-accept 实验（独立实验，不属于 v0.1.0）

> **社区个人实验记录（非官方）**：不是 AMD / Radiance / KVMem / Qwen 官方发布，未经官方审核；AI 代码审计不能替代独立人工审查；不承诺维护。


日期：2026-12-29
新环境：`H:\RDNA3LAB-DFlash-Adaptive`（H 盘顶层独立目录；旧 `H:\RDNA3LAB-KVMEM` 未动）
分支：KVMem `exp/dflash-block-adaptive` @ `775464f`（父：tested mix `b589ab1`）；Radiance 仍 `1902525`
详细报告：[results-dflash-block-adaptive/README.md](results-dflash-block-adaptive/README.md)
代码审计：[results-dflash-block-adaptive/CODE_AUDIT.md](results-dflash-block-adaptive/CODE_AUDIT.md)
测试平台：Ryzen 7 3800X（8C/16T）/ 32 GB DDR4-3200（4×8 GB）/ ASUS ROG STRIX B550-A GAMING（BIOS 3621）/ RX 7800 XT 16 GB（gfx1101，驱动 32.0.32031.5009）/ C: HYV1TBX3(Pro) 1 TB NVMe、H: WD_BLACK SN7100 2 TB NVMe；Windows 11 Pro build 26200。详见[详细报告](results-dflash-block-adaptive/README.md#测试平台)。

English: [DFLASH_ADAPTIVE_VALIDATION.en.md](DFLASH_ADAPTIVE_VALIDATION.en.md)

## 兼容性

此实验分支建立在 KVMem mix 适配分支之上，同样只适用于混合 Radiance 树；详见 [COMPATIBILITY.md](COMPATIBILITY.md)。

## 一句话

之前的 DFlash2 开不了 `--draft-window adaptive`（KVMem 只允许 serial drafter），`--draft-min-accept` 一触发就崩；这次补丁让两者可以跑、不再崩。**但速度没有稳定提升，fixed K=7 仍然最稳。**

## 改了什么

只改 KVMem 一个文件 `backends/radiance/adapter/statistics_observer.cpp`（+9 / -3 行），无 Radiance 改动、无新文件：

1. 允许 `RAD_DRAFT_BLOCK`（DFlash2）使用 `--draft-window adaptive`
2. 当 adaptive window 或 `draft_min_accept > 0`（verify 行数会变）时，关闭 KVMem 的 ahead 流水线快路径

## 结果（15K prompt + 1600 high reasoning，temperature=0，单会话）

| 配置 | 速度 | 备注 |
|---|---|---|
| 固定 K=7 | 51.2 / 56.2 tok/s | 两次输出 hash 相同 |
| adaptive window（上限 7） | 55.6 / 59.8 / 47.4 tok/s | 3 次里 1 次 hash 不同（自适应按实测时间选窗口） |
| min-accept 3.0 | 48.2 tok/s | gating 正常 off→on→off；不再崩 |

**结论：平均差异在噪声内，不能当作提速。** 因为 adaptive/min-accept 下 ahead 被关闭，host 同步吃掉了收益。

## 遥测（ADL 只读；每 2 秒，见 `results-dflash-block-adaptive/logs/gpu-telemetry.csv`）

- 待机：Edge 26°C / Mem 30°C / Hotspot 36°C / 73W
- 推理峰值：Edge 35°C / Mem 40°C / Hotspot 46°C / 188W / 风扇 43% / 核心 2727MHz
- **不是过热**。

## 限制（重要）

- 只测了 **一个场景**（15K + 1600，temp 0，单会话，4 次）。
- **没测**：90K 压力、prefix、streaming abort、6500、多轮、冷启动、selection/restore。
- 所以「不再崩」只在此场景成立，**不是完整回归，不能称为已验证修复**。
- `--draft-depth adaptive` 仍不可用（缺 `dflash_couple_propose` kernel）。
- **后续尝试（失败）**：只对 min-accept 关 ahead、adaptive 保留 ahead → 仍在 step 69 崩（诊断 `count=6 batch_n_tok=4`），说明 adaptive 与 ahead 也不兼容；该尝试未提交已回退。

## 数据与脚本

- `results-dflash-block-adaptive/results/*.json` — 每次运行的 timings/usage/hash
- `results-dflash-block-adaptive/logs/` — 遥测 CSV、min-accept 日志、构建日志、adaptive worker 日志
- `results-dflash-block-adaptive/scripts/gpu_telemetry.py` — ADL 只读遥测（含 AMD ADL SDK MIT 署名）
- `results-dflash-block-adaptive/SHA256SUMS`

## 许可证

- KVMem / Radiance 均为 Apache-2.0；保留原 LICENSE（Radiance 另有 NOTICE）。
- KVMem 分支是对 `kvmem/kvmem` 的修改分叉，非官方发布、无背书；改动说明见 commit message 与审计。
- 本目录新增报告/数据/脚本按 Apache-2.0 提供；`gpu_telemetry.py` 的 ADL SDK 部分为 AMD MIT，全文见 `LICENSES/AMD-ADL-MIT.txt`。
