# Upstream Supersession Notice / 上游替代声明

上游替代声明

本分支仅用于保存 Radiance 2.2／2.9 混合实验及其复现结果，不推荐用于新的部署。

一旦 KVMem 官方版本正式支持 Radiance 2.9.0，并覆盖本实验实际使用的功能（包括但不限于 I8KV、observer hooks 和 prefix cache），应停止选用本混合分支进行新部署，并强烈建议迁移至官方新版。迁移前仍应核对功能等价性、配置变化，并重新进行数值、长上下文和性能回归。

本分支及其对应 tag 将继续作为历史记录和实验复现依据保留，但不承诺持续维护，也不推荐用于生产环境。

---

Upstream Supersession Notice

This branch exists solely to preserve the Radiance 2.2/2.9 mixed experiment and its reproducible results. It is not recommended for new deployments.

Once an official KVMem release supports Radiance 2.9.0 and provides the features used by this experiment, including but not limited to I8KV, observer hooks, and prefix caching, this mixed branch should no longer be selected for new deployments, and migration to the official release is strongly recommended. Feature parity, configuration changes, numerical correctness, long-context behavior, and performance should still be validated before migration.

This branch and its tags will remain available for historical reference and experimental reproduction. Continued maintenance is not guaranteed, and production use is not recommended.
