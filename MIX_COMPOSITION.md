# 混合版成分量化 / MIX_COMPOSITION

日期：2026-12-29
对象：tested mix 的 Radiance 混合树 **`1902525`**（tree `49fd198a…`；文件数 2365）

> 说明：这是对源码树的内容统计，不是法律意义上的来源鉴定（provenance determination）。行级统计用的是文本行的精确匹配（去首尾空白），适合看量级，不适合当逐行归属。

## 对比对象

| 对象 | commit / 说明 | 文件数 |
|---|---|---:|
| **混合树（tested mix）** | `1902525`（2.2 → KVMem 2.2 整合 → 2.9 Windows port → port 提交） | 2365 |
| **2.2.0 上游** | `da7e2c7` — “Radiance 2.2.0 upstream `689f5545…`” | 1879 |
| **clean 2.9 seed** | `b71a7dc` — `258422e`（"Merge radiance 2.9.0 from origin/main into the Windows port"）+ gfx1101 修复 | 2331 |

## 文件级（SHA-256 逐字节比较）

| 结果 | 文件数 | 占混合树 |
|---|---:|---:|
| 与 clean 2.9 **逐字节一致** | **2242** | **94.8%** |
| 与 clean 2.9 不同 | 123 | **5.2%** |
| ├ 其中仅在混合树（clean 2.9 没有） | 34 | 1.4% |
| └ 文本不同 | 113 个文本文件 + 10 个 data fixture 二进制 | — |
| 与 2.2.0 上游**完全一致** | 591 | 25.0% |
| ├ 同时也是 clean 2.9 的同一文件（两版共享、没改） | 591 | 25.0% |
| └ 与 2.2 一致但 2.9 不同（2.2 独有） | **0** | 0% |
| 与 clean 2.9 一致、与 2.2 不同（2.9 独有） | 1651 | 69.8% |
| 与两者都不同（混合特有） | 123 | 5.2% |

> 读法：2.9 本身继承了大量 2.2 的上游文件（其中 591 个文件在 2.2 和 clean 2.9 里完全相同），所以“与 2.9 一致”并不等于“2.9 新写的”。

## 文本行级（1,211,334 行非空文本）

把混合树每一行分别拿去 clean 2.9 / 2.2.0 上游里找：

| 来源 | 行数 | 占比 |
|---|---:|---:|
| 同时在 clean 2.9 和 2.2.0 中（**共享继承**） | 726,012 | 64.1% |
| **只在 clean 2.9 中**（2.9 的新增/改写） | 402,211 | 35.5% |
| **只在 2.2.0 中**（2.2 独有） | 8 | 0.0% |
| **两边都没有**（混合/KVMem 特有） | 4,280 | 0.4% |

相对 clean 2.9 的文本 diff：

- **新增 4,904 行 / 删除 218 行**（合计 5,122 行）
- 占混合树文本行：**0.42%**
- **99.6% 的文本行与 clean 2.9 完全相同**

## 差异集中在哪（文本，按变化行数前 15）

| 文件 | 相对 clean 2.9 |
|---|---:|
| `core/device/hip_runtime.cpp` | 仅混合树（718 行） |
| `core/kvmem/generated_history.hpp` | 仅混合树（348 行） |
| `core/server/oai.cpp` | +276 / −2 |
| `core/mem/kv.cpp` | +235 / −7 |
| `libr4d/generate_profile.py` | 仅混合树（232 行） |
| `core/sched/scheduler.cpp` | +200 / −18 |
| `core/platform/file.cpp` | 仅混合树（173 行） |
| `tests/sched_test.cpp` | +148 / −0 |
| `core/engine.cpp` | +138 / −9 |
| `core/runtime/issue.cpp` | +144 / −0 |
| `tests/cpu_domain_coverage_test.cpp` | 仅混合树（103 行） |
| `core/runtime/step_observer.h` | 仅混合树（97 行） |
| `core/runtime/ctx.cpp` | +85 / −6 |
| `core/server/query_span.h` | 仅混合树（78 行） |
| `libr4d/CMakeLists.txt` | +75 / −0 |

（共 113 个文本文件有差异，合计 5,122 行变化。）

## 怎么理解

**不是“五五开/七三开”的混合；主体就是 2.9。**

- **文件级**：94.8% 的文件与 clean 2.9 逐字节一致；只有 5.2%（123 个文件）不同。
- **文本行级**：99.6% 的行与 clean 2.9 相同；97.0% 的“差异行”属于 KVMem 2.2 整合层/2.9 port 相关（observer 接口、KVManager 表、history boundary 等）。
- 真正的 **2.2 独有** 内容几乎为零（8 行、0.0%）。
- 所谓“混合成分”主要是 **KVMem 0.21 的 Radiance 2.2 ABI43 整合层**（历史提交 `af5807b`：218 文件、+8,402/−3,016 行）并入 2.9 后留下的净差异——约 **5 千行、113 个文本文件**；加上少量 2.2 遗留文件（`hip_runtime.cpp`、`core/platform/*` 等）与数据 fixture。

**为什么 clean port 难**：改动比例只有 0.4%，但全是“活”的接口（observer 生命周期、KVManager、scheduler、ctx、server 等）——散在 113 个文件里，需要逐处接到 2.9 的新 API 上，不是靠 cherry-pick 几个提交就能完成。

## 复现方法

用本地 worktree 直接对比（不必依赖本结果仓）：

```powershell
# 2.2.0 上游树
git -C <radiance-mix-repo> worktree add --detach <tmp22> da7e2c7
# 混合树: 1902525 worktree；clean 2.9: b71a7dc worktree
# 然后按 文件 SHA-256 / 文本行 Counter / difflib 统计
```

（数字对应 2026-12-29 的快照：混合 `1902525`、2.2 上游 `da7e2c7`、clean 2.9 seed `b71a7dc`。）

---

## English summary

Measured 2026-12-29 on the mixed tree `1902525` (2365 files) against Radiance 2.2.0 upstream `da7e2c7` (1879 files) and the clean 2.9 seed `b71a7dc` (2331 files).

- **Files:** 2242 / 2365 (**94.8%**) are byte-identical to clean 2.9; 123 files differ (5.2%; 113 text + 10 binary fixtures); 34 files exist only in the mix. 591 files (25.0%) are identical to 2.2.0 upstream too (unchanged shared upstream); **0** files match 2.2 but not 2.9.
- **Text lines (1,211,334 nonblank):** 64.1% shared (present in both 2.9 and 2.2), 35.5% only in 2.9, **0.0% only in 2.2 (8 lines)**, **0.4% neither (4,280 lines, mix/KVMem-specific)**.
- **Vs clean 2.9:** +4,904 / −218 lines (5,122; **0.42%** of mix text lines); **99.6%** of text lines are identical.
- The "2.2 component" is therefore not the whole 2.2 tree: it is mainly the **KVMem 0.21 Radiance 2.2 ABI43 integration layer** (`af5807b`, 218 files, +8,402/−3,016) merged into 2.9; the net surviving difference is ~5k lines across 113 text files (observer hooks, KVManager tables, history boundaries, scheduler/server/ctx).
- Caveat: content statistics, not legal provenance; line matching is exact-line presence, not per-line origin.
