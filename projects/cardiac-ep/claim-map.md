# 命题依赖图

## 当前状态
- 总体任务：problem.md定义的两个阶段——目标一短窗Pure ODE（含P0），目标二带H/不带H分别微调后的自由窗口；蒸馏替换相应阶段和分支的预测器，不改变输入边界。
- 自由窗口最终澄清：仅0–500ms初始化后开放终点持续推进，2000ms后也可继续；当前2000ms内指标是阶段验收。GAP-OPEN-HORIZON覆盖教师/学生续推、长期精度与固定窗口速度，现固定750帧检索器不满足完整功能。
- L3效率分支（11/6更新）：研究者明确完整单例约300ms，替代原暂定100ms，精度优先。NODE-ENCODED-KERNEL-MILLISECOND-001固定90四场均值/完整热路径已核查，CPU全路径均69.14ms、最大70.57ms；当前在预算内。近窗波前/首次漏检及额外600train未来参数库限制仍保留，partial-result，不关闭P0。原CVODE/NN蒸馏负面证据与历史100ms测试记录不改，不拼接不同模型或局部时延；完整口径/参数/证据见archive/历史资料/快速预测/encoded_kernel_release.md及problem.md。
- L2效率旁支：NODE-INFERENCE-SUBSECOND-001（partial-result），5090/原Pure权重/Heun1ms+四核+CUDA图，既有90例平均V9.343180/Ca8.543984%且90热时延均<1s；不是冷启动、跨设备或无损声明。数学/数据/事件与P0一般缺口不因该性能目标关闭，证据archive/性能实验/推理/融合积分/session_010..012。
- 当前最高等级：proof-draft（AR-BASE-002、NODE-GRAPH-003）。
- 当前最小缺口：GAP-S1-1 闭包未检验。
- 最近一次审查报告：无；第一个审查对象 AR-BASE-001。

## 两阶段覆盖（任务要求，不是证据升级）

### GAP-OPEN-HORIZON（开放终点与蒸馏持续推进）

研究者要求0–500ms初始化后可以继续到2000ms以后；500–2000ms只是首段验收。原普通Pure ODE已有无终点上限的forecast/advance，当前CLI不保存可恢复隐态；四核FastPureForecast封装每次重编码、固定750帧且不返回末态，检索器和旧TrajectoryStudent也只有固定输出。需补教师连续/分段全状态推进检查、可延续学生、2000ms后同病例真值的精度评价及明确窗口长度的完整时延。9231五点至3000ms只作有界软件预检，9291的完整初态原步0–10ms重放仅提供参考生成使能，二者都不能关闭远期精度缺口。A11两例teacher监督配置亦未过场/近窗/活动联合门（COMPANION-009），不能代替目标二；后继保留H d172/无H56bb各自≤2000合法监督，进入更远物理区。

| 目标/分支 | 权重依赖 | 当前覆盖与缺口 |
|---|---|---|
| 目标一·不带H | pure_baseline短窗训练权重 | 已有完整90例502–1000ms结果，NODE-PURE-MEMORY-TEST90-001 |
| 目标一·带H | pure_multi短窗训练权重 | 已有同范围完整90例结果，同一台账 |
| 目标二·不带H | ec50ab97…→40更新0392da8d…→60更新56bbf183… | 9229/9230完成，9240复算完整60val/90test通过；后段90test9.990495%/9.068635%，覆盖缺口已补齐，事件与长期可靠性仍未完成 |
| 目标二·带H | pure_multi短窗权重 → 40/60更新等长窗微调权重 | L1已有限定结果，NODE-LONG-HORIZON-TEST90-001及续调记录；不代替不带H分支 |
| 对应蒸馏/替代器 | 同阶段、同分支教师 → 无PCA可续神经学生 | 监督主线为StatefulStudent全窗teacher KD；9696/97两支小试精度失败，9699接续软件过但有负Ca/速度未过。旧检索/POD仅历史对照；详NODE-DIRECT-TEACHER-STATEFUL-KD-001 |

目标二训练监督可到2000ms，属于合法微调；L1只支持已核查分支，不能据其关闭两分支整体目标或P0。不同阶段的训练标签范围不同应标明，不能据此否定研究者两阶段任务。

## 依赖图

下图保留原短窗命题与历史方法依赖；自由窗口的分支覆盖以本页上表与problem.md为准。
```mermaid
flowchart BT
    D1["D1 定义与归一化<br/>internal · partial-result"]
    S1["S1 闭包<br/>conjecture"]
    S2["S2 一步算子累积<br/>experimental"]
    S3["S3 低维表示<br/>partial-result"]
    S4["S4 H 充分性<br/>experimental"]
    A1["A1 AR 达标<br/>partial-result"]
    A2["A2 PCA 达标<br/>conjecture"]
    A3["A3 ODE 达标<br/>partial-result"]
    A5["A5 H 达标<br/>experimental"]
    A6["A6 结构化线性潜态<br/>conjecture · planned"]
    P0["P0 主命题<br/>conjecture"]
    E1["E1 AR 七组审计<br/>proof-draft"]
    E2["E2 ODE 第 3/4 轮<br/>proof-draft"]
    E3["E3 六组 H 筛选<br/>experimental"]
    C1["C1 nogru 激活<br/>候选"]
    C2["C2 hard-H 时序<br/>候选"]

    D1 --> A1
    D1 --> A2
    D1 --> A3
    D1 --> A5
    S1 --> A1
    S2 --> A1
    S3 --> A2
    S1 --> A3
    S4 --> A5
    A1 --> P0
    A2 --> P0
    A3 --> P0
    A5 --> P0
    A6 --> P0
    E1 -.->|supports only| A1
    E2 -.->|supports only| A3
    E3 -.->|supports only| A5
    C1 -.->|refutes| A1
    C2 -.->|refutes| A5
```

## 节点登记表
| ID | 命题 | 验证维度 | 等级 | 证据（台账 ID / 文件） | 当前 GAP |
|---|---|---|---|---|---|
| D1 | problem.md 定义与归一化 | data | partial-result | SRC-001、DATA-001、AR-NUM-001 | 全部数据值未逐值认证 |
| S1 | 0–500 ms V/Ca 历史决定 y(500 ms) 21 维 | numerics | conjecture | 无 | GAP-S1-1 |
| S2 | 2 ms 一步算子推 250 步误差可控 | prediction | experimental | AR-BASE-002、AR-GRAD-001 | GAP-A1-1 |
| S3 | PCA256 重建误差低于阈值 | prediction | partial-result | 项目 summary pca_oracle | 阈值未定 |
| S4 | H 补足 S1 缺的信息 | prediction | experimental | NODE-GLOBAL-SCREEN-001 | GAP-A5-1 |
| A1 | AR 在 ≤500 ms 协议下达标 | prediction | partial-result | AR-BASE-002、results/ar/audit_20261008/summary.json | GAP-A1-1 |
| A2 | PCA-GRU 不劣于 AR | prediction | conjecture | PCA-DEPLOY-001 | 未训练 |
| A3 | ODE 同协议下激活 F1 ≥ AR | prediction | partial-result | NODE-GRAPH-003、NODE-EVENT-001 | GAP-A3-1 |
| A5 | 有 H 优于无 H | prediction | experimental | NODE-GLOBAL-SCREEN-001 | GAP-A5-1、GAP-E4-1 |
| A6 | 结构化线性潜态在统一协议下取得可用精度/训练与推理成本折中 | numerics/prediction | conjecture，planned | docs/neural_ode/design.md 同日续节；无运行结果 | GAP-A6-1 |
| L1 | 0–500ms观测，1002–2000ms两场病例平均NRMSE分别<10% | prediction | partial-result，固定合成90/单种子，统计审核通过 | NODE-LONG-HORIZON-TEST90-001；NODE-FREE-WINDOW-ANALOG-002；025/027/031/032/033 | 原ODE9.610623/8.950470%、检索4.907857/4.736534%已过均值线；非逐例/事件全面过线；旧test暴露、近重复及标签预算差异保留；P0/S1一般命题不闭合 |
| P0 | 存在达标算子 G | prediction | conjecture | 无 | 依赖 A1–A5 |
| E1 | AR 七组审计 | prediction | proof-draft | AR-BASE-002；results/ar/audit_20261008/summary.json | 单种子，测试集已暴露 |
| E2 | ODE 第 3/4 轮 90 例 | prediction | proof-draft | NODE-GRAPH-003 | 协议与 E1 不同 |
| E3 | 六组 H 80 更新筛选 | prediction | experimental | NODE-GLOBAL-SCREEN-001 | 短预算 |
| E4 | 九组 500×200 正式训练 | prediction | running | results/neural_ode_full500/session_20261009_recovery/ | GAP-E4-1 |
| E5 | 冻结Pure epoch246保持Neural ODE的求解器加速与误差代价 | numerics/prediction | experimental | archive/性能实验/推理/积分器对比/test90_paired_comparison_v2/；docs/neural_ode/design.md；90例模型2.46倍、全流程1.69倍 | 单卡每配置一次；Ca个例退化，阈值未定，非毫秒级；不替代P0验收 |
| E6 | 低维NODE表示与完整计算成本可行性 | numerics | experimental | archive/方法研究/低维ODE/可行性/；archive/评估结果/历史结果/NeuralODE/results/ode_pure/latent_feasibility_20261017/；9候选，局部4096维oracle1.727mV/14.182nM、激活F1 .91071，未训练GPU计算52.077ms | 仅40例拟合/3val重构/1例计时；动力学未训练，事件保真未解决，不支持预测或90例提速结论 |
| C1 | nogru 场误差低但激活 F1 .179 | prediction | 候选，未认证 | AR-BASE-002 补充指标 | 待 failure-case-audit |
| C2 | hard-H 激活时间 MAE 25.2 → 35.5 ms | prediction | 候选，未认证 | NODE-GLOBAL-SCREEN-001 | 待 failure-case-audit |

## GAP 登记

### GAP-G2-NOH（目标二不带H分支覆盖）
- 所需材料：pure_baseline短窗父权重、其单独长窗微调权重/父子SHA、相应训练监督和val选模记录；test仅0–500ms输入，自主预测500–2000ms，完整90例分窗场与事件指标。
- 11/6执行：9229/9230已完成，父ec50→0392→56bb各自SHA可追溯，全部60val/90test及9240逐帧复算通过，覆盖缺口关闭。后段90test V9.990495%/Ca9.068635%，验证集10.988452%/10.090455%，激活F1 .149302，不能推为稳定泛化/事件准确或2000ms后可靠。
- 原“记录未确认”状态已被无H自身证据补齐；带H分支及替代器成绩仍不替代无H。开放终点、无标签物理约束与快速学生的缺口另行保留，不因本项覆盖关闭而完成整体目标。
- 影响：目标二的两分支覆盖及对应蒸馏比较；不更改原九组作业或抹掉既有短窗/长窗结果。

### GAP-S1-1
- 位置：S1。
- 所需结论：观测历史相同、隐态不同的两例未来是否分叉。
- 已试路线：无。
- 失效案例测试：用生成器构造，见 library/definitions/closure.md。
- 影响节点：A1、A3、P0。
- 下一步：写构造脚本方案，按 Slurm 预算申请。

### GAP-A1-1
- 位置：A1。
- 所需结论：激活漏检从 46.86% 降到阈值以下。
- 已试路线：七组消融；nogru 反而最差。
- 影响节点：P0。
- 下一步：与 E4 配对。

### GAP-A3-1
- 位置：A3。
- 所需结论：同协议下激活 F1 ≥ .571。
- 已试路线：第 4 轮微调、BCE 激活损失代数诊断（NODE-LOSS-001）。
- 影响节点：P0。
- 下一步：E4 完成后统一协议重比。

### GAP-A5-1
- 位置：A5。
- 所需结论：hard-H 的时序退化是否在 100000 更新后消失。
- 影响节点：P0。
- 下一步：E4。

### GAP-E4-1
- 位置：E4。
- 所需结论：九组各完成 500 轮、60 例验证与测速。
- 下一步：跟踪 Slurm 7186_0/7188 及其余 8 组。

### GAP-A6-1（2026-10-15，探索计划）
- 所需结论：历史条件化的有限维线性潜态能否保留波前交互与再次激活，同时降低训练/推理成本。
- 依赖：许可训练数据上的表示诊断、历史状态推断及解析推进实现；目前均未运行本卡。
- 影响节点：A6、P0。最小实验与停止条件见项目docs/neural_ode/design.md和ideas.md；单种子短筛选不排除整个方法族，不改变现有作业。

## 证据链
v10 生成器 + 实际 NPZ → 结构/值/节点/切分核查 → Scaler 与可选 PCA 拟合清单 → AR/PCA/Direct/ODE 源码与 checkpoint → 固定协议预测 → 指标/图 → 有限结论。任一上游改变都检查受影响下游；run.json 的源码哈希描述当次执行，不能从后来修改的源文件重建过去代码。几何/参数个体化分支需要新的动力学条件和独立校准/验证数据，目前不从 v10 预测分支继承验证。
Neural ODE 分支（2026-09-17）：v10 原始节点与既有参考图 → 固定量程归一化（无 PCA）→ 训练/验证允许 0–1000 ms 标签、预测输入截断到 500 ms → graph_neural_ode.py → 独立源码快照与 budget.json → round_2_graph（激活坍缩）/ graph_memory_initial（初始化配对）/ round_3_graph_memory（微调）→ 完整场与事件验收。原始运行位于项目 results/neural_ode/session_20260916；99 项回归及梯度/遮蔽证据不能代替预测效果。AR 初始化权重 SHA256 9f39d68870b01e34858f03128789c579c3dd625a6d0ce3b960b668b18fbde048；它的严格监督协议与新微调不同。
空间记忆分支（2026-09-30）：服务器 dataset/batch_000..024.npz → 完整批次 20/2/3 切分、0–500 ms 输入、归一化沿用旧 checkpoint → source_best.pt（SHA 70c58549...）→ 六组共同初始化 → 参考细图连通聚合 132 区域 H → Slurm 7051 实现/数值检查与 7052 最终 36 测试 → 7162 六组 80 更新 → 九组 500×200（7184–7188）。原始证据在项目 results/neural_ode_global_memory/session_20260930/。

S1补充（INIT-CONTEXT-001）：训练有限初相位模板上，V0/Ca0字典在另30train病例精确恢复21维0ms初态；仅此受限初态实验，S1的y500闭包仍conjecture，GAP-S1-1不关闭。

11/6无标签物理补充：NODE-MEMORY-PHYSICS-TRIAL-001的9239/9244两小配置未过4val后段10%与近窗护栏，9246最终观测段物理头校准仍通过，不能将读出校准当未来完整闭包。动态q的9249仅4train×512节点、0–500ms初始化对物理参考通过采样门（19分量平均/最大缩放RMSE .007096/.052765）；GAP-S1-1、GAP-OPEN-HORIZON及无标签长期精度仍开放。不得从相同模板与相同方程参考的一致性升级为患者识别或任意长时间准确。

11/5 NODE-MILLISECOND-DISTILL-CVODE-001续：063分片13.62GB CRC/全重载与本机SHA通过；064原历史K1完整90近Ca3.386981%、069加残差3.338482%（原2.865291%），GPU3.407/6.815ms而保精度失败。071原完整h/H混合距离全60选mix.5/K2，近窗2.287487/2.341344%、后段4.688435/4.661728%、晚段F1 .747853，四场相对门通过；缓存编码不作时延。073/8997固定此版本，实际完整251编码+600train真值轨迹参数，先60数值重验再90，速度未证明。范围/固定量程分母/大存储与600未来标签代价、完整源码/日志/report在archive/历史资料/快速预测/progress.md及062..073。原d172权重保留，目标active，最高partial-result，不因软件重载升级预测结论。
## NODE-ENCODED-KERNEL-MILLISECOND-001 — 固定90场均值与毫秒热路径工程验收（2026-11-05）

等级partial-result，范围固定v10/600train/60val/90test、43573节点/132区域、0–500ms观测、502–2000ms2ms网格、RTX5090/32GB预加载。071只按60val固定原h/H与原历史混合距离mix.5/K2，600train完整真值未来rank128/fp16驻留参数；不是NN蒸馏或同一ODE仅换积分器。073/8997全60逐例复现、固定90近窗V2.207493/Ca2.305726%、后段4.158226/3.974876%，原3.192680/2.865291%、9.296750/8.470612%。病例RMSE/固定150mV或1200nM后等权，四场均值门通过；不换分母。90 GPU5热重复均59.180ms、最大60.428ms；正常化CPU输入经H2D至独立CPU全750输出3次均69.141ms、最大70.568ms。实际完整251编码在每次计时内，加载约2.51s、IO/归一化/评分/捕获/导出另计；参数13.784GB、峰值GPU25.543GB。

074/8998分开进程检查24分片/073三参数SHA、3例完整重载0差、输出所有权和未来NaN忽略，全部90用NumPy物理单位重算四窗与persistence通过。075/8999 CLI501帧物理导出0差，076/9000 CPU量化通过；正式NeuralODE/slurm/forecast_kernel.sbatch经9001COMPLETED/Exit0，GPU58.776ms/CPU68.839ms，导出NPZ SHA与075相同。两处完整参数均已同步本机且SHA相同，原d172教师再次SHA未变。新展示目录NeuralODE/results/inference_speed/encoded_kernel_20261105仅五CSV/量化JSON，全部与冻结SHA一致。

范围限制：近窗F1 .894020对原.902346、活动加权V/Ca4.431388/4.767515%对原3.965968/4.576257%，首次漏检增加；后段F1 .742703优于原.174559但首次误激活更多，V14/Ca13例仍>=10%。所以只认定字段均值工程目标，不宣称所有事件/波前无损、逐例<10%、P0闭合或患者能力。单种子、有限合成初相位、600未来标签与旧test开发暴露均保留。十项自审第10项对广泛主张fail而降为partial-result；未申请独立Agent或研究者认证。

直接证据/命令/source：archive/历史资料/快速预测/session_071、073..076、official_entry_9001；适用范围/各SHA/预算/计时在encoded_kernel_release.md，十项在claim-audit-encoded-kernel.md，源包continuation_052_076_source.tar.gz SHA901394f2379845d07a69c6bf8efde0c52a8a1bee2b28aef506a9d83d394dde1f。原队列/权重与用户改动未覆盖，无Git提交或新test。工程验收已通过，研究P0及更广泛生理保真问题保留。

2026-11-07 A13/A14：正式H d172/无H56bb的0–500输入至3000预测已冻结，但原full_init重放在2000严格门失败；dt.01的100ms历史候选也失败。当前构图相同不足以恢复历史生产source/environment，未有可信>2000参考/NRMSE/PNG。量化重放差不是模型预测误差，不以短预检、finite或较小整窗平均关闭GAP-OPEN-HORIZON；直接证据见COMPANION-011/012。

A15/9309–9311是指定RK4网格接口partial-result：完整V/Ca/h/H可保存恢复，500ms接续的5场端点及最终状态在预设容差内一致（582来源门、67行；H非逐值相等，无H本次比较值差0）。它不证明全1250帧逐帧相等、每内部stage有限、物理闭包、远期准确或300ms学生。最大RMS/max来自h原编码，不能称物理预测NRMSE。范围/直接服务器源码、运行和唯一CSV见COMPANION-013；原研究goal/两分支开放终点精度与可续快速学生仍未完成。

2026-11-07 A16：同初态原.02/.01 split map在同点的差，结合两port↔参考max各.001，已使port粗细max.01门数学不可能；9327点位证书partial-result，仅当前case/初态/步长/门，不是学习h/H或10%预测主张失效。A17明确更弱估计对象为当前固定map+闭包，H/无H20ms软件链及独立量化过；已知物理与train0ms全态先验信息预算不同，不能单因果称h/H更准、连续解收敛或远期准确。A18训练prior raw0保持量化相容，在2ms诊断更准，未有500后收益/一般21态可识别/临床或历史source修复。完整scope/直接证据见COMPANION-014–016，原GAP-OPEN-HORIZON/快学生继续开放。

2026-11-07 A19（experimental，同引擎单train初态受限因果对照）：raw0较point0 late V.1647%对.4830%、Ca.2396%对.9930%、F1.9980对.9941，独立实际raw量化/source/500边界复核通过；原teacher均值门过但raw局部max50.74mV/647.97nM，不能称每点或所有时刻准确。20ms编译12.665x不含h/H/NN，旧B长程局部差显著，A16连续分辨率/A13历史source GAP未解决。仅支持该例先验可见精度调整经19物理态影响预测；无学习h/H/Pure改进、一般识别、>2k或毫秒学生主张。直接证据/全分母与冻结源见COMPANION-017；局部错误定位和跨病例验证在前，原两Pure与开放学生GAP继续。

2026-11-07 A20–A23及9358（experimental/partial-result）：A20排除该受限例初始52模板重建错误，但500隐态差与局部Ca多帧大误差仍在；A21仅60存态瞬时RHS一致，不关闭RK内部/历史source缺口；A22取消合法500校正使近窗Ca及多数尾差变差，保留校正。A23教师自主h干预比单H更缓解旧040学生本例，但需慢教师，教师自身该例14–15%且F1低；不证明h普遍更重要或部署成功。9358正式长父阶段二完整2k监督仅44/600，末选15long仅1有1502–2000上穿；可作覆盖候选，非根因，非短预训仅见58例。两父完整750帧BPTT已存在，不能混同旧学生50/100ms段。后继新长监督及活动配比联合适配需分别从各自long父，不将收益单归于采样。直接证据COMPANION-018–020、STUDENT-INTERVENTION-001与TEACHER-COVERAGE-001；正式目标、GAP-OPEN-HORIZON、历史producer/一般可识别与毫秒可续学生均未关闭。
2026-11-07 A24两支新增覆盖/全2k/8+8活动配比联合候选均不接纳，H既有负结果见COVERAGE-TRIAL-001。无H9363固定12val选8步：后段V/Ca11.106228%/9.991178%对父11.166612%/10.061012%，未达两场各改善3%，且首次漏检205933→209869；9366完整性passed不等于模型接纳。9370仅证明H选0张量同父、noH选8确有变化及内部更新血缘；正式H d172/无H56bb各60更新保留，不扩test，不作单因素因果。A25/9371首H active canonical/full最大归一化差4.6789646e-6未过原1e-6门，0反向/0更新，未获得梯度比较；loss相等不能替代全场门，不放宽旧门或推梯度/clip根因。详GRADIENT-PATH-001；一般物理闭包、原A13历史续写、>2k真实精度与可续毫秒学生GAP仍开放。

2026-11-07 A26/9376的受限重复性诊断改变A25解释范围：同H父、train019/s12、同输入及默认执行下，canonical自身重跑750帧max6.9141388e-6也超过原1e-6门；六组配对均超门，四份loss同值、RNG不变。编码H、同初态20ms及固定pool输入亦有小差；只证明这些调用非逐值重复，不证明pool是长程差值的唯一原因，也不排除其他实现差异。原A25仍未取得有效梯度比较，原门与失败保留；后继需另记确定性执行变体，不能用本次结果追认梯度或精度。直接证据见NODE-STATEFUL-REPEATABILITY-001，0反向/更新、仅一H训练病例，开放终点/可续学生GAP不变。

2026-11-07 A27严格确定性变体（NODE-STATEFUL-DETERMINISTIC-GRADIENT-001）：9381完成8尝试/8反向、0参数更新，4组前向及loss逐值同；9382由8原始向量独立NumPy重算214行并核完整参数覆盖通过。全参数full/detach方向cosine为H active .92469631、H quiet .70466451、noH active .70152409、noH quiet .45570758；量化的是同一primal下的信用分配差，不是场NRMSE或精度提升。只2个唯一train病例×2父，未评新权重、val/test或远期真值；CPU核统计未独立重现GPU计算图。原A25默认路径失败/A26重复性证据保留，后继须实际配对微调检验有无收益，不从norm下降选择部署权重；主两阶段/开放终点/毫秒学生缺口均未关闭。
11/7新增激活故障分型：LATE-ACTIVATION-DECAY-001/9383只重聚合冻结H40/H60事件JSON，43末窗真活动组零预测事件20/23，不支持35/43；H60末窗F1.001335比H40.004889低，即使其1002–2000整体场均值改善，仍未解决末窗传播。unsigned首次节点MAE不能解释提前，分组不证明reentry/永久自灭，V1固定基底学生机制另查。先区分错相/阈下振幅/无传播，条件Na h/j observer/恢复辅助读出为待验候选，不因两门条件收缩推全q可观测或长期准确。原两阶段/P0/开放终点与速度GAP保持；A28正式卡须明确末窗活动和quiet误激活，不能仅按整段均值挑新教师。
2026-11-07 A28实际完成补充：9389–9392四臂均训练结束，9397独立元数据/保存指标重聚合通过，但14项科学接纳门四臂均拒绝，原两正式父保留；H窗口末窗TP7→2，无H full/window1672→1461/1316，固定12val，不能以整场微降代替传播恢复。A31的8train两场2ms名义速率上限均无超限，仅排除该必要超限证据，不证明速率头无关。A32复用三份预测/两个val病例，末窗漏激活节点均在−20mV下但仍有约30–33mV峰峰变化，不支持平直静息、普遍提前或永久熄灭的因果结论。A33复用原renderer交付3张长窗Pure教师三点图，非学生/全场新精度。范围、分母与直接证据见台账STATE-GRADIENT-TRAINING-001、FIELD-RATE-CAP-001、VOLTAGE-FAILURE-TYPE-001、VOLTAGE-FAILURE-TRACES-001及SOURCE_MAP。下一步past-only q500通用初始化接线尚未实现；开放终点准确性与两分支可续毫秒学生仍未完成。

2026-11-07 A34在gen源f463新增现场past-only物理初始化，9399旧phase/pair AST+94tests通过，9400旧两臂逐数组/Cbytes相同及019/s12,s17两新train过去/reset门过，9401独立24项重聚合最大差1.0842e-19。三个唯一train病例/四次初始化，受限于额外训练52态先验；只支持过去相容和软件接线，不证明真q/连续CRN或未来准确。初始化约47s，后续可续300ms学生必须同时蒸馏该阶段。当前尚未接新病例h/H反馈，下一A35物理baseline与两原Pure父至2k的同输入精度对照仍未运行；主开放终点与可续快速学生GAP未闭合。直接证据见PAST-PHYSICAL-INITIALIZATION-001与数学note14.13（6d8bdce3…）。

2026-11-07 A35（PAST-PHYSICAL-FORECAST-001）在两开发train019/s12、s17支持现场q500后的已知物理map到2k准确：五窗最大NRMSE .02349%，active末窗14703/14711匹配、quiet0误事件；H/noH active仅1153/0匹配。不同模型/额外52态全态先验，不能归因hH唯一原因或称为原Pure改进；A16连续分辨率/A13原source严格重放和>2k真实精度GAP不因此关闭。physics所有primary/local门仅此两train通过，正式父不替换。47s init+142s future不能算300ms学生；需保留两分支、h/H反馈验证和初始化/完整状态连续蒸馏目标。

2026-11-07 用户质疑后明确A35的强先验范围：train52完整21态/唯一V,Ca0键可在train019全30例100%查回q0，已知CRN+图+参数重模拟的极低NRMSE不证明NN或hH提升/一般19态识别。9408 raw F64二次指标核查通过不改变此范围；约189s是跨job47s init+142s future和，非完整E2E，更非快速代理。A37仅本机代码静审未执行，A38未启动；原两Pure分支和可续300ms学生缺口保持，见PHYSICAL-RESIMULATION-SCOPE-001。

2026-11-09最新任务定义见problem.md：完整750例=600train/60val/90test，H/noH分别监督/无监督，Pure框架微调→可续神经蒸馏；主门改1502–2000ms监督各场≤7%/无监督≤10%，三窗报告保留。旧整窗5%与小试只保留历史适用范围。FULL750-PURE-STATEFUL-001/9705四路已提交，尚无新完整精度，GAP-OPEN-HORIZON、后段准确性与完整时延缺口均未关闭；无监督仅架构/几何复用，不载未来监督参数，物理仅离线，q读出不宣称真实识别。
