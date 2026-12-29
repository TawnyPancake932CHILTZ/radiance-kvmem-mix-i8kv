# examples

## pelican-bicycle.html

一个 Qwen4 生成的示例页面（**模型输出样例，不是 KVMem 的验证数据**）。

- 文件：`pelican-bicycle.html`（10,196 bytes；SHA256 见 SHA256SUMS）
- 内容：“一只鹈鹕骑着自行车的 2D 动画”——纯 SVG + SMIL，无 JS、无外部资源；包含太阳/云/远山/草地、自行车（轮/车架/链条）、鹈鹕（大嘴+喉囊/呆毛/扶车把的翅膀/踩踏板的腿/尾巴）与速度线动画。
- 生成时间：2026-12-29（本机 Qwen4 会话输出，用户提供）
- **它说明什么**：模型生成质量在线、渲染链路正常；**不能**作为 KVMem 性能、长上下文召回或补丁效果的证据（KVMem/Radiance 的改动只涉及 KV 存储/回收与调度，不改变模型生成能力）。
- 自校验：SVG XML 合法；12 个 `animate` + 7 个 `animateTransform`；无 JavaScript、无外部请求。

> 这是模型输出示例，不属于 v0.1.0 的实测数据；不声称来自特定长上下文/KVMem 配置。
