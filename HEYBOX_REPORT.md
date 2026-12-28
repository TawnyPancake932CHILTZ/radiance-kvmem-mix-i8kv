# 16GB 显存硬跑 96K 上下文：我把 KVMem 强行缝进 Radiance 2.9 的一次实验

> 文章可直接发小黑盒；先说结论：**这是一次“用 decode 速度换上下文长度”的实验，不是全面提速，也不是官方版本。**

## 太长不看

- 起因：看到 B 站视频用 32GB 内存 + RX 9070 XT + Radiance 2.9.0 + DFlash2-7，速度很夸张；我想在 RX 7800 XT 16GB 上模仿。
- 问题：模仿成功后上下文只有 32K，对我来说太短。
- 脑洞：KVMem 能扩展上下文，但它当时只支持 Radiance 2.2.0；于是让 AI 帮我做了一个 **Radiance 2.2/2.9 混合移植 + KVMem 适配**。
- 结果：**96K 逻辑上下文跑通**，90K 级 prompt 的早期事实能正确召回；但 decode 从基线的 35–45 tok/s 掉到 31–38 左右（部分场景 20 多），基线在 ≤64K 仍然更快。
- prefix cache 修好后，15K 多轮续写 TTFT 从 **21.6s 降到 1.18s**。
- 只在 **RX 7800 XT / gfx1101 / Windows 11 / Qwen4-35B-A3B / i8 KV / DFlash2-7** 上实测；不是官方项目，不推荐生产部署。
- 代码实现由 AI 生成；我负责目标、硬件环境、实机测试、验收和发布。详见仓库。

## 起因：那个视频让我想折腾

最初看到的是 B 站这个视频：

[BV1etUXzyEeS](https://www.bilibili.com/video/BV1etUXzyEeS/)

视频里是 **32GB 内存 + RX 9070 XT + Radiance 2.9.0 + DFlash2-7**，速度相当惊人。我心想：RX 7800 XT 也是 RDNA3，能不能照着试试？

照做之后速度确实不错，但上下文只有 **32K**。长文、代码库、长对话都嫌短。

于是我想：能不能把 **KVMem** 的淘汰/回放接进来，把上下文拉长？

结果一查，当时 KVMem 的 Radiance 适配还停留在 **2.2.0**，而我想用 **2.9.0**。中间隔着 observer 生命周期、KV 布局、Qwen4 辅助组、DFlash2 accepted-state 一堆差异。

我冒出一个念头：

> 能不能让 AI 帮我做个补丁，让 KVMem“强行兼容”Radiance 2.9.0？

后来真的做了。不是把 2.2.0 整个搬过来，而是以 2.9.0 为底，把 KVMem 在 2.2 上验证过的 adapter/observer 补丁迁过来，再补 2.9/Qwen4 的差异。最后跑通了这个混合版。

## 机器和配置

| 项目 | 配置 |
|---|---|
| 显卡 | RX 7800 XT 16GB，gfx1101 |
| 系统 | Windows 11 |
| 内存 | 31.9GB |
| 模型 | Qwen4-35B-A3B IQ4R-V4 DF2，约 43.5GB |
| KV | i8 KV、f32 state |
| 推理 | Radiance 2.9.0 混合树 + KVMem 0.21 |
| 上下文 | max-model-len 98304（96K 逻辑） |
| KVMem | budget 24576 tokens；host pool 8192 MiB；cache-sessions=1 |
| 加速 | DFlash2-7（draft-window fixed） |
| 其他 | SSD cache 8GB；`RAD_KVMEM_PIPE=1` |

## 实测结果

### 先看速度：decode 是代价

同样的 prompt、温度 0.6，和“无 KVMem 基线”对比：

| 测试 | 基线（无 KVMem，64K） | KVMem 混合版 |
|---|---:|---:|
| short prose | 35.0 tok/s | 31.3 |
| 15K prose | 45.4 | 33.2 |
| 15K reasoning（1600） | 44.8 | 34.0 |
| clean CPU | 39.1 | 33.5 |

**注意：基线在 ≤64K 仍然更快。** KVMem 的代价主要在 decode；15K 的 prefill 没有变慢（KVMem 约 686–710 tok/s，基线 538–542 tok/s）。所以这更像是“花 decode 的速度，买更长的上下文”。

### 长上下文：确实能跑

90K 级合成早期事实检索：

- prompt 89,161 tokens
- 合成事实放在开头约 token 400（sink 之外）
- 结果正确返回：`COBALT-LANTERN-5827 / 4862 / 林博士`
- TTFT **177.1s**
- decode **35.8 tok/s**（64 tokens，单样本）
- `KVMEM_SELECTION_SUMMARY rounds=254 spill=597 restore=95`

这里的事实是测试用的**虚构数据**，不是真实项目。

### 4500 reasoning

15K prompt + 4500 tokens、high reasoning：

- `finish=length`
- decode **38.3 tok/s**
- `rounds=0`
- 尾部正常，没有数值循环

### prefix cache：提升最明显的一项

多轮续写（15K prompt + 90 token 回答，再追加一句）：

- `cached_tokens=15040`
- TTFT **21.6s → 1.18s**
- `KVMEM_PREFIX_RESUME exact_prefix=1`
- 续写 80 tokens 时 decode 99.3 tok/s（**这是缓存续写结果，不要和冷请求速度混在一起看**）

注意：KVMem 的 prefix 只对**严格续写**生效；完全相同的 prompt 不会命中。

### 复读问题

早期 build 上，6500-token high reasoning 跨 budget 时，尾部出现过明显的语义循环：

> “Hector Ruiz / no / Hector Ruiz …” 反复纠结。

后来在冻结版上重跑了一次 6500：没有复现 “Hector Ruiz” 这个词循环，但尾部仍然有事实漂移和“Also…”式机械列表。DRY 0.8 也试过，没解决，已经回退。

所以目前的态度是：**loop guard 还没做；不能保证不复读，也不能说已经修好。**

## 踩过的坑

1. **Prefix cache 一开始是坏的**  
   `snapshot omitted native pages`、`snapshot does not cover the native execution view`、prefix restore 页分配失败……最后发现是 Qwen4 的辅助 `kv_qsa_bkey` 组没进 PrefixLease，以及 expert slab 借走了 KV 尾部。修掉之后才真正命中。

2. **Ahead 流水线边界 bug**  
   接近 24.5K budget 时少预留了一个 verify block，worker 会报 `observer capture required for an already issued ahead step` 直接退出。后来改成预留 `current_n_tokens + 2 * max_rows`。

3. **streaming abort 把 worker 带崩**  
   客户端中途断开后，已经 ahead 的 verify step 又被 promote 一次，`begin` 看到“没有待消费 token”，报 `target has not consumed the emitted tail`。修复后日志会打 `KVMEM_AHEAD_STALE`，worker 不再崩。

4. **AI 在长调试里也会“降智”**  
   这次 AI 帮了很大忙，但长会话里也出现过反复提同一个假设、把“看起来跑通了”说成“修好了”、版本混淆、在错误方向上追加补丁。我的教训是：**AI 适合跨仓库搬运和提候选，验证必须靠日志、最小复现和可回滚 commit。**

## AI 分工说明

- **本项目的代码实现完全由 AI 生成。**
- 我负责：提出实验目标、提供测试硬件与环境、执行实机测试、观察反馈、验收、要求 AI 检查代码和整理材料。
- 我不声称代码原创作者身份，也不具备独立维护全部底层实现的能力。
- 代码审计主要由 AI 执行，**不能替代独立人工审查**。
- 结论仅限公开的配置、测试和原始证据。

## 已知问题 / 不要期待什么

- **≤64K 基线更快**；KVMem 更适合 96K 逻辑上下文 / prefix 续写实验。
- **完整 pressure pipeline 还没做**：目前的 observer 快路径只在 headroom 内；selection 步仍同步。
- **loop guard 还没做**：6500 单样本没有复现之前的词循环，但语义漂移仍在。
- DFlash adaptive depth、SSD-only、多次统计基准都还没做。
- 90K TTFT 约 3 分钟；只测了 RX 7800 XT，不能直接复用 gfx1101 二进制到其他 RDNA3 卡。
- **不是官方版本，不推荐生产部署，不承诺长期维护。**

## 仓库和下载

- 结果仓：https://github.com/TawnyPancake932CHILTZ/radiance-kvmem-mix-i8kv
- Pre-release（固定 tag + 源码快照 + 脱敏日志 + 复现说明）：
  https://github.com/TawnyPancake932CHILTZ/radiance-kvmem-mix-i8kv/releases/tag/v0.1.0-mix-exp
- 手动部署教程：`DEPLOYMENT.md`
- 详细实验报告：`EXPERIMENT_REPORT.md`
- 来源/许可审计：`PROVENANCE.md`、`CODE_AUDIT.md`
- 完整故事：`ORIGIN.md`

固定组合：

```text
Radiance mix: exp/2.2-2.9-mix-i8kv @ 1902525
KVMem mix:    exp/radiance-mix-i8-port @ b589ab1
Results tag:  v0.1.0-mix-exp
```

## 最后

这不是“16GB 显存秒杀 64K”的故事。它更像一次好奇心的实验：

> 一个视频 + 一个“32K 不够”的念头 + 一个“能不能让 AI 强行兼容一下”的脑洞，最后真的把 KVMem 缝进了 Radiance 2.9。

**如果之后 KVMem 官方版本正式支持 Radiance 2.9.0，并覆盖 I8KV、observer hooks、prefix cache 这些功能，就应该停止用这个混合分支做新部署，优先迁移官方新版。** 这个仓库和 tag 会保留作历史记录和复现依据，但不承诺维护。

如果你也在 Windows + RDNA3 上折腾长上下文，欢迎独立复现、审查，或者告诉我你更想看下一步：**clean 2.9 port、loop guard、完整 pressure pipeline，还是 DFlash adaptive depth？**

---

*本文为个人实验记录，不代表 Radiance / KVMem / AMD / Qwen 官方立场。*
