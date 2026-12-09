# 代码规范

## 读法

- 本文是总纲，只告诉你先做什么与去哪里查。
- 条文回答该做什么，查法回答机器怎么判，文风回答人怎么读。
- 先按第 0 步摆包根，再按十二步进细则，阈值与命名表只在细则查。
- [代码规范细则](coding-style-details.md) 住全部可执行条文，代码规则与总纲冲突时以细则为准。
- [规范扫描器](style-checker.md) 住跑法、判法与豁免，[写作规范](writing-style.md) 住人读文案与发布文案。

## 动手顺序

0. 仓形状：先按 [13. 仓形状](coding-style-details.md#13-仓形状) 摆插件或适配器的包根。
1. 骨架：先按 [1. 骨架](coding-style-details.md#1-骨架) 摆好文件分区。
<a id="拆分粒度"></a>
2. 拆分：函数体超 80 行时按 [2. 拆分](coding-style-details.md#2-拆分) 拆。
3. 复用：写新东西前按 [3. 复用](coding-style-details.md#3-复用) 先找现成件。
<a id="分层职责"></a>
4. 分层：按 [4. 分层](coding-style-details.md#4-分层) 定职责与依赖方向。
<a id="命名与门面导出"></a>
5. 命名：按 [5. 命名](coding-style-details.md#5-命名) 定公私、名字与出口。
6. 注解：按 [6. 注解](coding-style-details.md#6-注解) 写全类型、回调与抑制标记。
7. 注释与 docstring：按 [7. 注释与 docstring](coding-style-details.md#7-注释与-docstring) 只留职责与理由。
8. 文案：按 [8. 文案](coding-style-details.md#8-文案) 收日志、异常与配置说明。
9. 导入：按 [9. 导入](coding-style-details.md#9-导入) 选路径并守门面两档导入。
10. 枚举与常量：按 [10. 枚举与常量](coding-style-details.md#10-枚举与常量) 定落盘值与唯一出处。
11. 按钮：按 [11. 按钮](coding-style-details.md#11-按钮) 只交词、档与回调。
12. 收尾：按 [12. 收尾](coding-style-details.md#12-收尾) 查文档、链接与交付措辞。

## 公开与私有

<a id="对外判据"></a>
- 包外有没有人按承诺依赖它？
- 第三方作者会不会用到它？
- 去掉或改名会不会让外部返工？
- 引用关系只做漂移检查，不作公开依据。

## 冻结公开接口

- 冻结的是包外可依赖的边界与稳定名字，不复述形状，不列待改名。
- 未发布改名不进冻结清单，已发布接口与发布文档是准绳。
- `finshin_sdk` 门面、`FieldSpec.bounds`、`BotError` 一族、适配器与插件契约按已发布接口与发布文档保持稳定。

## 文档地图

- [代码规范细则](coding-style-details.md)：全部代码条文与注意事项，包根形状见 [13. 仓形状](coding-style-details.md#13-仓形状)。
- [规范扫描器](style-checker.md)：怎么跑、怎么判、怎么登记豁免。
- [写作规范](writing-style.md)：人读文案、标点、链接、提交与发布文案。
- [发布工作流](release-workflow.md)：提交、构建与发布步骤。
- [测试](testing.md)：用例写法、运行与放宽范围。
