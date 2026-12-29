# DFlash 自适应深度实验报告（大白话版）

日期：2026-12-29
实验目录：`H:\RDNA3LAB-DFlash-Adaptive`（H 盘新建的独立目录，旧环境 `H:\RDNA3LAB-KVMEM` 完全没动）
代码分支：`exp/dflash-block-adaptive` @ `775464f`（从 tested mix `b589ab1` 拉出）

---

## 一句话结论

**之前根本开不了的「DFlash 自适应」和「接受率低就暂停投机」，这次改完可以跑了，也不再崩；但速度上没有稳定变快。固定 K=7 仍然是目前最稳、最快的设置。**

---

## 一、这次到底改了什么

就改了一个文件 `backends/radiance/adapter/statistics_observer.cpp`，两处小改动：

1. **允许 block drafter（DFlash2）使用 `--draft-window adaptive`**
   以前 KVMem 代码写死：只有 serial drafter 才能开自适应，DFlash2 一开就拒绝启动。

2. **只要 verify 行数会变（开了 adaptive window 或 draft-min-accept），就先关掉 KVMem 的 ahead 流水线快路径**
   以前行数一变，ahead 计划好的步数和实际 batch 对不上，就会报 `invalid sequence observation batch`，worker 直接停服。关掉快路径后就不会错位了。

> 代价：这两个模式现在是「正常 capturing 路径」跑的，ahead 快路径没开。所以就算参数本身有收益，也会被抵消一部分。

---

## 二、实验怎么做的

同一个 15K 英文填充 + 中文 CPU 历史问题，temperature=0（固定内容，结果可比较），生成 1600 tokens high reasoning，RX 7800 XT 16GB，i8 KV，KVMem budget 24576。

数据目录：`results/*.json`；日志：`logs/`；遥测：`logs/gpu-telemetry.csv`。

---

## 三、结果

| 配置 | 第 1 次 | 第 2 次 | 第 3 次 | 平均 |
|---|---:|---:|---:|---:|
| **固定 K=7**（现行最佳） | 51.2 tok/s | 56.2 tok/s | — | **53.7** |
| **adaptive window**（上限 7） | 55.6 tok/s | 59.8 tok/s | 47.4 tok/s | 54.3 |
| **min-accept 3.0**（自动暂停/恢复投机） | 48.2 tok/s | — | — | 48.2 |

- 全部 `finish=length`，1600 tokens，没有崩溃。
- adaptive 前两次看着快 8~18%，第三次又掉到 47.4 —— **平均下来和 fixed 几乎一样，不能算提速**。
- min-accept 3.0 确实正常触发了「暂停→恢复→暂停」（阈值 3.0 / 恢复 3.4），不再崩；但这次跑得反而更慢。
- adaptive 每次 draft 次数从 fixed 的 3745 降到约 2020，说明它确实在缩短 verify 窗口；接受率变化不大（929/2029≈46%），总吞吐没有稳定上升。
- 补充：fixed K=7 两次输出的 sha256 完全相同（`df4aec94…`），而 adaptive 三次里有两次相同（`bc0383f3…`）、一次不同（`e1957a22…`，那次 draft 数也略少）。因为自适应窗口按“测到的时间”决定每步验几行，**开自适应后即使 temperature=0 也不保证逐字节复现**；这一点在正式采用前要留意。

**为什么没更快（判断）**：现在真正花时间的是 GPU 算 verify 行本身；自适应只是少验几行，但一旦关掉 ahead 快路径，每步多等的 host 调度又补回去了。所以要么保持 fixed K=7，要么以后让「变长 verify 也能 ahead」——那是下一步的活。

### 局限（重要）

- 只测了**一个场景**：15K prompt + 1600 high reasoning，temperature=0，单会话，共 4 次（fixed 2 / adaptive 3 / min-accept 1 见上表）。
- **没测**：90K 长上下文压力、prefix 续写、streaming abort、6500 跨 budget、多轮、冷启动、selection/restore 压力。
- 所以「不再崩」只在上述场景成立，**不是完整回归，不能称为已验证修复**。
- 代码审计见 [CODE_AUDIT.md](CODE_AUDIT.md)。

---

## 四、温度和功率（重点）

我写了个只读脚本 `scripts/gpu_telemetry.py`，通过 AMD 官方 ADL 接口直接读显卡传感器（不需要管理员，不依赖 HWiNFO 窗口），每 2 秒写一行 CSV。

| 状态 | Edge | Mem | Hotspot | 功率 | 风扇 | 核心频率 |
|---|---:|---:|---:|---:|---:|---:|
| 待机 | 26°C | 30°C | 36°C | 66–73 W | 37% / 1365 RPM | 1435 MHz |
| 跑 1600 推理时峰值 | **35°C** | **40°C** | **46°C** | **188 W** | 43% / 1534 RPM | 2727 MHz |

**结论：完全没过热，离节流线很远。** 推理时显存占用 ~16GB、GPU 利用率 100%。

---

## 五、关于那几次无感重启

- 发生时间：**13:19:57、13:57:33、16:18:17** 三次；系统日志只有 **Kernel-Power 41 / EventLog 6008**（非正常关机），**没有 WHEA、没有 minidump、没有显示驱动重置 4101**。
- 16:18 那次日志显示：worker 正在**加载模型**（load 到 8.02 / 20.53 GiB），**还没开始推理**。所以不是「推理把显卡跑炸」。
- Adrenalin 弹出的「已恢复默认性能调校」是异常关机后的通用提示，**不能证明驱动崩溃**。
- 温度也不高（见上表），**不是热节流**。
- 原因目前仍不明，建议查 **电源/供电线/PSU/驱动**；我这边继续实验时会一直开着遥测日志。

---

## 六、HWiNFO

你装的 HWiNFO 8.70 正在运行（管理员权限）。但它的 **Shared Memory Support 默认是关的**，而且窗口是管理员进程，CUA 点不了。

所以我改用了 AMD 自己的 **ADL 接口**，直接读到了 GPU 传感器（上面那张表就是它读的）：
- 脚本：`scripts/gpu_telemetry.py`
- 日志：`logs/gpu-telemetry.csv`

如果还想看 **CPU / 主板 / 风扇** 等传感器，需要你在 HWiNFO 设置里勾上 **Shared Memory Support**（免费版有 12 小时限制），或者点 Sensors 窗口的 **Log to File** 出 CSV，然后告诉我，我就能接着读。

---

## 七、现在各文件在哪

| 项 | 位置 |
|---|---|
| 独立实验环境 | `H:\RDNA3LAB-DFlash-Adaptive\` |
| 代码分支 | `exp/dflash-block-adaptive` @ `775464f`（已推 KVMem fork：`TawnyPancake932CHILTZ/kvmem`） |
| 结果 | `results/*.json` |
| 遥测 CSV | `logs/gpu-telemetry.csv` |
| 补丁 | `src/kvmem/backends/radiance/adapter/statistics_observer.cpp` |
| 构建 | `H:\RDNA3LAB-DFlash-Adaptive\build` |
| 控制台 | `18693 → 18692`（copied console，HTML 与原版 SHA256 一致） |

当前 worker 已停，控制台 18693 和遥测进程还在跑（只读）。

---

## 八、下一步建议

1. 固定 K=7 仍是推荐配置，先不要换 adaptive。
2. 若还想继续优化：让「变长 verify 也能 ahead」——否则 adaptive/min-accept 永远被 host 等待吃掉收益。
3. 其余（clean 2.9 port、loop guard、上游 PR）等这次实验收尾再说。

---

## 九、许可证 / 归属

- KVMem 与 Radiance 均为 **Apache-2.0**；分支保留原 `LICENSE`（Radiance 另有 `NOTICE`）。
- 本实验的改动（1 个文件、+9/−3 行）属于对 KVMem 的修改；**不是 KVMem 官方发布，也不代表 KvMem/Radiance/AMD 背书**。
- 本报告/数据/脚本按结果仓 `LICENSE`（Apache-2.0）提供。
- `scripts/gpu_telemetry.py` 的 ADL 结构定义与传感器编号来自 AMD **ADL SDK** 头文件（Copyright (c) 2016–2022 AMD, **MIT License**）；MIT 许可文本已放在脚本头部及结果仓 `LICENSES/AMD-ADL-MIT.txt`。
