# 为什么做这个实验 / Origin

> 独立实验记录，不是 KVMem 或 Radiance 的官方文档。  
> 这里的“我”是一个在本地折腾长上下文推理的普通用户；AI 是这次迁移里的协作工具。

> **作者**：AAA电子藏品赤鱼茶煎饼（GitHub [@TawnyPancake932CHILTZ](https://github.com/TawnyPancake932CHILTZ)，仓库所有者）——本 AI-assisted 实验项目由作者发起、实机验证、整理并发布。

## 一条视频开始的尝试

最初是看到 B 站这个视频：

- [BV1etUXzyEeS](https://www.bilibili.com/video/BV1etUXzyEeS/)

视频里用 **32GB 内存 + RX 9070 XT** 跑 Radiance 2.9.0，并开启 **DFlash2-7**，速度相当惊人。我当时想：既然 16GB 的 RX 7800 XT 也是 RDNA3，能不能按同样思路试一下？

模仿之后，速度确实不错，但视频配置的上下文只有 **32K**。对长文、代码库、长对话来说太短了。于是我开始想：能不能把 **KVMem** 的淘汰 / 回放能力接进来，把上下文从 32K 拉到更长？

## 从 32K 到长上下文

一查才发现：当时 KVMem 的 Radiance 适配还停留在 **Radiance 2.2.0**，而我想用的是 **2.9.0**，两者之间已经隔了不少接口、ABI、observer 生命周期和 DFlash 相关改动。

我冒出一个念头：

> 能不能让 AI 帮我做一个补丁，让 KVMem“强行兼容”Radiance 2.9.0？

后来真的做了。方案不是把 Radiance 2.2.0 整个搬过来，而是：

- 以 Radiance 2.9.0 为底座；
- 把 KVMem 在 2.2.0 上已经验证过的 adapter、observer、生命周期补丁往 2.9 迁移；
- 再补上 2.9 / Qwen4 特有的差异：i8 KV、`kv_qsa_bkey` 辅助组、DFlash2-7、bounded residency、prefix lease 等；
- 用 A/B、长上下文检索和压力测试一点点验证。

## 结果：真的变长了，但 decode 变慢了

这个结果对我来说有点出乎意料：长上下文确实跑通了，但代价主要在 decode。

- 逻辑上下文拉到 **96K**，实测过 **90K 级 prompt + 早期事实检索**，答案正确；
- **prefix cache** 补齐后，15K 多轮续写的 TTFT 从约 22 秒降到 **约 1.3 秒**；
- 但是 decode 从基线的 **40–45 tok/s** 掉到了 **20–35 tok/s**，具体看内容、上下文长度和 DFlash 接受率；
- 预填充没有明显变差；15K 上 KVMem 的 prefill 约 686–710 tok/s，基线约 538–542 tok/s。真正的代价集中在 observer 同步 / 流水线关闭上。

所以这不是一篇“全面提速”的胜利记录，更像是一次**用 decode 速度换上下文长度**的工程实验。

## 中间踩的坑

1. **不是简单换版本号**  
   2.2 和 2.9 的差异不只是 CMake 文件；observer 生命周期、KV 布局、Qwen4 的辅助 QSA 组、DFlash2 的 accepted-state 都要一起处理。

2. **Prefix cache 一开始是坏的**  
   - `snapshot omitted native pages`
   - `snapshot does not cover the native execution view`
   - prefix restore 页分配失败  
   最后发现是辅助 `kv_qsa_bkey` 原生组没有进入 `PrefixLease` 的 capture/restore 路径，以及 expert slab 借走了 KV 尾部；这些修掉之后才真正命中。

3. **Ahead 流水线有边界 bug**  
   - 接近 24.5K budget 时少预留了一个 verify block，worker 直接报错退出；
   - 客户端 streaming 中途 abort 时，orphaned ahead step 会让 `begin` 认为“还有待消费 token”，又把 worker 带崩。
   
   这些是后来通过 6500-token 跨 budget 压测和主动断开 streaming 才抓到的。

4. **AI 协作里的“降智”和死循环**  
   这次迁移大量借助 AI 跨两个仓库搬接口，但长调试过程里也出现了典型问题：
   - 上下文太长后反复提同一个假设，修同一个东西；
   - 把“看起来跑通了”说成“已经修好”，结果压测一跑就崩；
   - 版本 / submit hash / 文件位置混来混去；
   - 在错误方向里不断追加补丁，而不是回到最小复现。  
   
   我的教训是：**AI 适合做跨仓库的快速搬运和候选方案，但验证必须靠日志、最小复现和可回滚的 commit。**  
   很多次是“AI 提出假设 → 我跑日志 → 发现假设不成立 → 回退 → 换方向”。

5. **复读还没有完全解决**  
   4500 reasoning 在 budget 24576 下保持连贯；但 6500 token、跨 budget、带 prefix hit 的长 reasoning 尾部仍然出现了语义复读（“Hector Ruiz / no / Hector Ruiz”）。  
   试过 DRY 0.8，没解决，只是换成了另一种循环；已回退。这个坑留给后续的 loop guard。

## 这个仓库想留下什么

- 一个可复现的 **Windows + RDNA3 + KVMem 长上下文实验**；
- 尽量诚实的 A/B 数据、失败案例和已知限制；
- 对后来者的提醒：**长上下文可以做到，但 decode 代价、observer 同步、DFlash 接受率和长 reasoning 复读要分开看**；
- 一点个人体会：有时候一个“要不让 AI 帮我强行兼容一下”的念头，真的能把两个本来不兼容的项目接到一起；但接到一起之后，工程才刚开始。

## 接下来想试的

- 把 captureless ahead 扩展到 selection 之间，而不是只在 headroom 内；
- 完整 pressure 步的 observer 流水线 / GPU 侧统计；
- 长 reasoning 的语义复读检测与中止；
- 90K 长期 benchmark、SSD-only；
- 在 ≤64K 场景继续用基线，KVMem 专注 >native 上下文和 prefix 续写。

## 致谢与来源

- [KVMem](https://github.com/kvmem/kvmem)：内存淘汰 / 回放与 Radiance adapter 的上游项目；
- Radiance / Qwen4 / DFlash2 的作者和贡献者；
- 开头那个 B 站视频的作者和评论区；
- 以及这次协作里帮我搬代码、也帮我踩坑的 AI。

> 说明：视频标题、作者和发布日期请在发布前补上；本文只记录个人视角，不代表任何上游项目的立场。
