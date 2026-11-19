# 研究树

## 当前状态
- 2026-11-06当前总体任务：problem.md的两阶段Pure ODE目标；目标一带H/不带H分别短窗训练，目标二各自从对应权重长窗微调，test两阶段都只输入0–500ms。蒸馏属于对应阶段的预测器替换。
- 当前覆盖：目标一两分支已有90test；目标二带H已有2000ms内结果，无H补齐9229→9230进行中，GAP-G2-NOH未关闭。自由窗口最终要求2000ms后持续推进，见GAP-OPEN-HORIZON；9231教师五点至3000ms可执行但有幅值漂移信号，现固定750帧快速代理器不满足完整功能。500ms分窗传完整状态、共享权重，离线多窗监督与部署固定权重续推分开，详细方案见problem.md。
- 原短窗主命题：P0 时间外推算子；下述九组路线与10月状态保留为其历史记录，最新数值与作业状态以CURRENT_STATE及直接证据为准。
- 当前主路线：A5 区域记忆态 H 的九组正式训练；A1 七组审计作为对照。
- 最新关键事件：2026-10-13 Pure 基线 221/500 轮，4 例 val V 4.85 mV / Ca 26.4 nM、漏检 4.8%。
- 最大障碍：激活 F1 在 A1/A3/A5 上都未达标；S1 闭包未检验。
- 下一步：等九组完成，统一协议配对比较。
- 2026-10-15新增探索计划：训练/推理共同目标下，先评估A4的空间压缩+直接latent时间查询，再比小latent离散推进及A6线性latent；只是候选优先级，不改变既有九组队列。计划见docs/neural_ode/design.md同日续节。

## 路线图
```mermaid
flowchart TD
    P0["P0 时间外推算子<br/>conjecture"]
    A1["A1 AR 一步算子<br/>partial-result"]
    A2["A2 PCA 低维推进<br/>pushing"]
    A3["A3 图 Neural ODE<br/>partial-result"]
    A4["A4 直接时间查询<br/>planned"]
    A5["A5 区域记忆态 H<br/>pushing"]
    A6["A6 结构化线性潜态<br/>planned"]
    S1["S1 闭包<br/>conjecture"]
    S2["S2 一步算子累积<br/>experimental"]
    S3["S3 低维表示<br/>partial-result"]
    S4["S4 H 充分性<br/>experimental"]
    E1["E1 AR 七组审计<br/>proof-draft"]
    E2["E2 ODE 第 3/4 轮<br/>proof-draft"]
    E3["E3 六组 H 筛选<br/>experimental"]
    E4["E4 九组 500×200<br/>running"]
    C1["C1 nogru 激活 F1 .179<br/>候选失效案例"]
    C2["C2 hard-H 时序退化<br/>候选失效案例"]

    P0 -->|decomposes-to| A1
    P0 -->|decomposes-to| A2
    P0 -->|decomposes-to| A3
    P0 -->|decomposes-to| A4
    P0 -->|decomposes-to| A5
    P0 -->|decomposes-to| A6
    A1 -->|depends-on| S1
    A1 -->|depends-on| S2
    A2 -->|depends-on| S3
    A3 -->|depends-on| S1
    A5 -->|depends-on| S4
    E1 -.->|supports only| A1
    E2 -.->|supports only| A3
    E3 -.->|supports only| A5
    E4 -.->|supports only| A5
    C1 -->|refutes| A1
    C2 -->|refutes| A5
```

## 分支卡片

### A1 — AR 一步算子
- 状态：partial-result。
- 核心直觉：2 ms 一步算子 + GRU 记忆可以替代 21 维隐态。
- 有序子目标：复现基线 → 七组消融 → 自适应步长。
- 支持证据：AR-BASE-001、AR-BASE-002、E1。
- 当前障碍：晚期 RMSE 66.80 mV、漏检 46.86%；失败类型 failure-case（C1）。
- 下一步：与 E4 配对比较；ar-adaptive-time 实施待选。

### A2 — PCA 低维推进
- 状态：pushing。
- 核心直觉：空间结构可被 256 维基底表示，动力学在系数空间更易学。
- 支持证据：pca_oracle、PCA-DEPLOY-001。
- 当前障碍：S3 下限；GPU 未启动。
- 下一步：GRU 对 MLP 各训练一次。

### A3 — 图 Neural ODE
- 状态：partial-result。
- 核心直觉：连续积分避免离散一步误差累积。
- 支持证据：NODE-GRAPH-003、E2。
- 当前障碍：激活 F1 .567 < .571；协议与 AR 不同（definition-mismatch）。
- 下一步：统一协议后在 E4 中重比。

### A4 — 直接时间查询
- 状态：planned。
- 当前障碍：missing-tool，无严格选模开关。

### A5 — 区域记忆态 H
- 状态：pushing。
- 核心直觉：区域级记忆补足节点 h 缺的全局信息（S4）。
- 支持证据：NODE-GLOBAL-SCREEN-001、E3、E4。
- 当前障碍：hard-H 时序退化（C2 候选）。
- 下一步：九组完成后每组 best 的 60 例验证与测速。

### A6 — 结构化线性潜态（2026-10-15探索提案）
- 状态：planned，conjecture，无运行证据。
- 核心机制：历史编码潜态后，以固定或病例条件化A的exp(τA)/K^m推进；减少非线性积分和长反传。
- 障碍：GAP-A6-1，有限维线性闭包可能不足以表示波前/阻滞/再次激活；先查表示，再查动力学。
- 下一步：与A4直接查询、小latent离散主干在共同表示和固定GPU时间下比较。预算仅草案，不新增或改动远程作业。
