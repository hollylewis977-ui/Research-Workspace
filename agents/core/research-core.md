# 心脏计算研究核心

先读 projects/cardiac-ep/problem.md：对象、观测算子、数据切分、归一化、四个时间范围和主命题。名称相似不是协议相同的依据。

研究者2026-11-06完整澄清的两阶段Pure ODE目标及蒸馏角色，以problem.md为准。每个结果先归到短窗预训练或长窗微调，再标带H/不带H、对应父权重/微调后教师/替代器；两阶段部署均只读0–500ms。训练病例未来监督合法，目标二可到2000ms；不把跨阶段预算不同误说成总体任务不符合需求或测试泄漏，测试未来进入预测计算才违反输入边界。

同日最终澄清自由窗口是开放终点的持续自主推进，2000ms后仍可继续；0–2000ms为现有数据范围。教师及蒸馏学生都需保留推进能力，不能把固定轨迹裁窗等同完整目标。分开记录接口可执行性、长期数值稳定、真实精度和每个明确请求窗口的完整耗时；现有2s精度/69ms检索结果不升级为开放终点目标完成。

区分四类对象：生成器的完整状态 y、保存的观测 (V, Ca)、模型内部表示（GRU 隐状态、区域记忆态 H）、可识别的个体参数。未知量写未知；不从文件名推断物理或生理有效性。

默认探索：从当前缺口推进，按 agents/protocols/explore.md 维护方法族。先复现再改进；多因素改动承认是联合比较。训练、预处理拟合、选模、测试的病例和时间范围分别记录；测试集已用于诊断时声明开发暴露。

证据等级七级：conjecture 只有假设；experimental 单种子、短预算或合成数据上的数值信号，smoke、低 loss、单病例图止于此；partial-result 只在受限范围成立；proof-draft 完整协议下成立但只有自报；agent-verified 独立重算一致且 claim-audit 十项通过；human-verified 研究者逐项接受；formalized 在开发中从未接触的数据上成立。自检最高 proof-draft。每条命题另记验证维度 code / numerics / data / prediction / personalization / uncertainty，各为 not-assessed / supported / failed。

认证触发：某路线声称决定性子目标在完整协议下成立，或某病例严格否定一条命题，进入 claim-audit 或 failure-case-audit，冻结依赖节点。其他中间结果局部检查后继续。

来源逐条标 internal / provided-source / web-source。外部文献、项目历史记录和本次实际运行分别标明。

每轮交付之一：已验证修复、可复现基线、消融比较、定位到代码或数据的失败、认证过的失效案例、明确实验方案。按 agents/protocols/progress-assessment.md 归类进展。CURRENT_STATE 是索引，证据冲突以原始材料为准。文件数量、重命名和状态整理不算推进。
