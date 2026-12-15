# 工程经验

只收能防止真实决策错误、换项目仍成立的实测经验。规则见[代码规范](../coding-style.md)、[写作规范](../writing-style.md)、[发布工作流](../release-workflow.md)和[开发手册](../development.md)。

## 怎么找

- 搬迁与数据升级：[迁移与改名](migration-and-renaming.md)
- 代码归属与依赖方向：[分层与依赖](layering.md)
- 启动链与实例锁：[引导期与启动](bootstrap-and-startup.md)
- 界面、样式与视觉验证：[界面与样式](gui-and-styles.md)
- 协程、线程与重连：[并发](concurrency.md)
- 配置、实例数据与落盘：[配置与数据](config-and-data.md)
- 依赖、子进程与发布：[依赖与发布](deps-and-release.md)
- 模型、人设与权限：[模型与人设](model-and-persona.md)
- 图像、渲染与输出：[渲染与输出](rendering-and-output.md)
- 检查器与测试假绿：[工具假绿](tooling-false-green.md)
- 仍影响决策的否决项：[被否方案](rejected.md)

## 收录规矩

- 每条以适用场景开头，再给结论和必要的原因或验证。
- 同一判据只留一处，规范已覆盖的内容只留指针。
- 内部名称改写成通用类别，数值注明测量条件，删掉易腐实现细节。
- 安全经验只写防护判据，不收攻击原文或泄露过程。
