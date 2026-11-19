# 验证台账
等级定义见 agents/core/research-core.md；目前没有条目经过 claim-audit，最高 proof-draft。

## 2026-10-22：Latent250训练后90例三时刻误差

- ID：`NODE-LATENT-TEST90-SNAP-001`；experimental，来源internal；单种子v10二维CRN，训练40例/验证选模3例，完整90test单帧误差；非独立复现、临床验证、全窗误差或90例测速。
- 7440日志与最终report证实累计50000更新/250轮结束，最佳仍21600更新/第108轮；使用best.pt SHA13ca9a2b5ee57ec5ef912eef108263620a752a83410699207afaf0f25ad3ccc6，codec SHA7def785005f25d8f237d1f095dded4bf982b566453b51d3586c6c19e79845ad1。4096局部PCA+64记忆、RK4 2ms，未改模型/权重/基底或重新选模。
- Slurm7548（5090）对batch022–024各30例，只输入0–500ms全251帧，自主生成502–1000ms全250帧，全部有限。在600/800/1000ms分别取单帧43573节点空间RMSE，V除150mV、Ca除1200nM后乘100，再对90例算术平均。结果V/Ca分别**9.6773882841%/7.7692521603%**、**13.3531644719%/12.7667077609%**、**14.4008284174%/16.7595747957%**；不是600–800ms等区间RMSE，也不是先平均场或合并病例后开方。
- 原始binary16到固定float32归一化采用65536值查表后GPU精确取值，全部90例观测SHA与既有Pure冻结test90对应值相同。潜态ODE CUDAgraph与首个真实病例eager全250帧/4160状态逐位一致（max差0）；首例三时刻误差与原Latent图一致。后续每例独立重新编码历史并推进，无未来真值回灌。未将此控制升级独立数值复现，test在项目历史已开发暴露。
- 实际保存270行CSV；同Slurm作业内后续CPU步骤用statistics重算均值与物理单位归一化通过。控制器COMPLETED/ExitCode0:0/38秒，完整作业14:16:56–14:17:34；35.27秒内部耗时包含输入准备/哈希/评分，不能除90冒充标准推理时延。CPU7549仅整理量化文件，无新预测。
- 直接证据：`archive/方法研究/低维ODE/评估/session_001/{summary.json,per_case_snapshots.csv,inputs.json,verified_summary.json,final_scontrol.txt,source/,SHA256SUMS,publication.json,training_completion/}`；正式量化交付`archive/评估结果/历史结果/NeuralODE/results/latent/test90/{snapshot_nrmse.json,per_case_snapshots.csv}`，交付目录不含源码/日志/NPZ/校验清单。未新增活跃test或实验代码文件。

## 2026-10-22：正式绘图代码收进NeuralODE

- ID：`VISUAL-SCI-PORT-001`；partial-result，来源internal；验证维度code/既有预测图重现supported，不构成新模型精度或独立科学验证。
- 用户要求保留拼写`visualizetions`。`NeuralODE/visualizetions/`自包含渲染器和批量入口，`NeuralODE/slurm/visualizetions.sbatch`提交；不再依赖外部绘图程序或旧快照运行器。现有模型、数据和权重未修改。
- Slurm7547/254/RTX5090完成三阶段核查：15个Python源文件语法、两个CLI help和bash语法通过；8个核心加载/归一化/绘图函数AST与原版完全相同。复用原epoch246的b022_s00/b022_s01预测重绘，两例calcium.png与traces.png共4张图的RGBA像素和尺寸与原图完全相同，三点CSV及共享场/误差色标一致，未选b023_s13的CSV三行保留。
- 当前统一代码从同一epoch246权重重新导出b022_s00再绘图通过，所有250帧误差与旧test90指标在rtol2e-5/atol1e-4物理mV/nM容差内一致；三时刻NRMSE也通过。重新推理不是原数组逐位复刻，不把这一步称像素相同；未重训或评估新病例。
- NRMSE固定分母150mV/1200nM，三列600/800/1000ms、三行真值/预测/物理绝对误差；三点最近节点4610/16113/31927，曲线显示500ms锚点而评分只含502–1000ms。交付仅PNG/CSV/量化JSON，预测/源文件/命令/manifest留独立工作目录；可选90例模型比较用原Pure与旧ODE4的完整报告实际验证，不把不同训练协议归因于架构。
- 直接证据：`archive/评估结果/常规绘图/session_001/{verified_syntax.json,verified_reuse.json,verified_export.json,slurm-7547.out,allocation_7547.txt,final_scontrol.txt,completion.json,SHA256SUMS,source/,reference/,published_reuse/,published_export/,run_reuse/manifest.json,run_export/manifest.json}`；完整新预测NPZ保留服务器同会话run_export/predictions/。实时控制器确认COMPLETED、ExitCode0:0、运行40秒（12:19:47–12:20:27），与三阶段通过及末尾完成标记一致。源码与已核查冻结副本哈希一致，证据下载包SHA通过；已目视核查重绘Ca和三点曲线。无新增test文件或新增依赖。

## 2026-10-20：原Pure246在5090的PECE速度中途记录

- ID：`NODE-PURE-SPEED-5090-001`；experimental，仅已打印的预测时延观察，完整screen和90test未完成。
- 7487/RTX5090，同一epoch246权重，3val/B1/暖2重5；15条RK4为3.354020–3.447771秒，15条PECE+CSR/high为1.621419–1.693563秒。约3.37→1.68秒/例、约2倍；差异同时包含积分器、CSR和matmul high，不归因PECE单因素。
- 完整251帧历史编码+250帧V/Ca预测，GPU同步计时；排除数据准备、传输、有限性检查和评分。源代码在每条timing输出前验证有限性，已核查日志顺序对应两配置。首次结果延迟来自计时前完整reference事件/空间评分。
- 11:44:01时7487仍RUNNING，screen报告与守卫尚未完成，无新90例精度结论；快测7488排队，无结果。直接证据`archive/性能实验/推理/GPU对比/session_001/status_20261020_1145/{slurm-7487.out,scontrol_7487.txt,status.md}`与冻结source，不升级独立验证。
- 12:00更新：screen守卫已通过；用户明确最终需要90test而非3val。7487内只读CPU进度汇总显示RK4测试12/90，均值3.384723599秒/例、中位3.354683998秒、模型合计40.616683秒，12例观测SHA匹配冻结对应子集，NFE2000；PECE测试未开始。部分均值不能当90例结果，也不能与验证集PECE直接拼接为test加速比。新证据`archive/性能实验/推理/GPU对比/session_001/status_20261020_1201/{partial_metrics.json,summarize_progress.py,screen_verified.json}`；7488仍排队，无额外GPU测速重叠。

## 2026-10-20：v10活动持续时间与原Pure误差分层

- ID：`DATA-V10-ACTIVITY-001`；experimental，来源internal，进展experimental-signal；既有原始数据扫描的重新统计，非新模型预测或独立验证。
- 范围：25个v10批次/750例的本地与服务器副本，大小及首1MiB/尾64KiB指纹全部相同；只证明这部分文件字节匹配，不冒充全量哈希。活动分层当前覆盖原90例test，依7374扫描的完整0–2000ms/2ms真值；7486达30分钟时限终止，750例新raw扫描未完成。
- 定义：活动为保存帧有节点V>−20mV，上冲为V由≤−20跨到>−20。800ms无新上冲34/90=37.7778%；800ms时无活动且之后无上冲23/90=25.5556%，因此每个后续保存帧均无活动；1000ms后无上冲39/90=43.3333%。无上冲不等于复极结束，电活动阈值静默不等于Ca恒定或V为0。
- 原Pure246、0–500ms输入/502–1000ms评分、病例平均RMSE：后1000ms无上冲39例V3.225973mV/Ca13.508013nM；其余51例7.437520/55.646079；后1500ms仍有上冲43例7.397442/55.256049。最后800–1000ms窗口，39例2.606808/15.098309，对51例9.991759/78.706797。分组使用未来真值，仅用于分层评分，不进入预测或权重选择。
- 解释：混合均值受病例动力学组成影响；不证明现有模型无效、数据生成错误，亦不把阈值持续活动直接认证为折返或临床AF。2s以后为未观测/右删失，不能宣称永久终止。既有test已开发暴露，新数据按母轨迹分组并预先冻结划分。
- 用户选择：持续与自行终止都保留，分层评估。D降低仅为待验证方案：实际D_code0.08，网格0.4mm；代码0.36mm/0.193注释与执行值不符。拟0.08/0.06/0.04相同训练初值配对，先CV/传播与时间步核查；尚未生成新数据或执行D扫描。
- 直接证据：`archive/评估结果/数据检查/activity_audit_20261020/{prior_test90_strata.json,file_verification.json,local_file_fingerprints.json,prior_test90_scan.csv,pure_epoch246_per_case.csv,conductivity_plan.json,source/}`；原始7374证据`archive/评估结果/数据检查/quiescence_scan_20261019/`。重分层在7486分配内执行，未本地跑项目代码。

## 2026-10-19：Latent4096真实训练与速度

- ID：`NODE-LATENT-SCREEN-001`；experimental，来源internal；代码/GPU前后向supported，3val预测为有限短训观察，未达到替换现有模型的精度要求。
- Slurm7377在5090上完成1000更新，best1000；40例train/P1000、固定3val，0–500ms历史自主预测502–1000ms全250帧，未看test。模型16区局部PCA总D4096、记忆64、MLP宽128、RK4 2ms；与原Pure的训练病例/预算不同，不归因单一架构因素。
- 真实预测病例平均V/Ca RMSE **25.546219663mV / 162.063293383nM**，固定量程NRMSE **17.030813% / 13.505274%**；激活micro F1 **.003114889**（129匹配/82295真事件、533预测事件），下降 **.203696695**。这与此前oracle重构1.15%/1.18%是不同指标对象，不得混用。
- 训练后best的sample14/B1完整历史投影＋GRU＋潜态ODE＋全场解码，暖2重5：普通GPU流程 **536.640770ms**，仅ODE CUDAgraph的完整流程 **47.647819ms**；完整graph流程加输出D2H共 **106.479629ms**。输入已在GPU，排除磁盘/H2D、评分、冷初始化；不是每帧时间或批摊销。
- 直接证据：项目`archive/方法研究/低维ODE/训练/screen_001/{run/report.json,run/validation.csv,evaluation/report.json,preflight.json,slurm-7377.out,completion.json}`。权重保留服务器同会话run/best.pt及last.pt；源码冻结在source/及run/source。控制器记录已过保留期，以两阶段completed状态及末尾完成标记核验脚本结束，不补写sacct退出码。
- 结论：训练后几十毫秒计算可行；当前预测与激活覆盖不足。只读复核确认best1000与计时口径，不升级独立数值复现等级，不据1000更新否定整个Neural ODE方法族。

## 2026-10-19：PCA重构结论记忆（10/17实验，无新预测结果）

- ID：`NODE-LATENT-RECON-001`；等级experimental，来源internal；表示重构supported，未来预测not-assessed。
- 条件：v10二维CRN，train000–019中40例/P1000的1280快照拟合16个连通区域PCA，每区每通道128阶，总系数4096；固定val `batch020/sample14`、`batch021/sample16`、`batch020/sample05`，502–1000ms全部250帧/43573节点；训练与评估归一化沿用固定量程。
- 数值：病例平均V重构RMSE **1.7271431088mV**，Ca **14.1819236887nM**。百分比是`100 × RMSE / 固定量程`，分母分别150mV、1200nM，故为 **1.1514287392% / 1.1818269741%**；不是丢弃方差比例、相对信号范数误差或总信息损失比例。
- 事件限制：激活micro F1 **.9107103369**、下降 **.9524895629**；升到8192系数时场误差更低但激活F1降至.9067755257，不能把均方误差小概括为无损。未来真值先压缩再还原，仅为oracle诊断；没有证明从0–500ms预测未来的精度，也没有完成新模型训练。
- 直接证据：项目`archive/方法研究/低维ODE/可行性/screen_local_highrank/report.json`中`local_128`及`source/`、`local_max_codec.pt`；三次运行命令在同archive的`completion.json`；量化交付`archive/评估结果/历史结果/NeuralODE/results/ode_pure/latent_feasibility_20261017/{summary.json,candidates.csv}`。181项既有CPU重算存证为`independent_verification.json`，不升级为独立GPU预测复现。
- 源码收尾：一次性筛选/汇总脚本从活跃code移出，迁移前全量副本与路径映射留`archive/历史资料/源码整理/`；旧冻结实验包不改。继续使用的`codec.py`与`opnn.py`在`code/NeuralODE_Latent/`保留。

| ID | 等级 | 有限结论 | 验证维度与证据 | 未覆盖范围 |
|---|---|---|---|---|
| SRC-001 | partial-result | 已定位 AR/PCA、Direct 和 v10 的实际入口与协议 | code/source-inspection：SOURCE_MAP.md 指向的源文件 | 未重新认证生成器物理精度、全部数据值或模型性能 |
| RUN-001 | partial-result | AR/PCA 现有 71 项测试通过 | code：../../runs/20260916T053453-server-tests-ad1f043c/run.json 及 stderr.log | 覆盖测试用例，不是正式模型性能 |
| RUN-002 | partial-result | Direct 现有 17 项测试通过 | code：../../runs/20260916T053532-direct-tests-4d38658f/run.json 及 stderr.log | 不是多病例正式预测 |
| DATA-001 | partial-result | 25 批结构预检及原生数据接口成功 | data/structural：../../runs/adaptation-validation/doctor.json；../../runs/20260916T053538-inspect-data-6ab13662/run.json | 未逐值核查全部轨迹、近重复或物理准确性 |
| RUN-003 | experimental | AR 与 Direct 各一次真实网格参数更新/保存成功 | code：../../runs/20260916T053617-smoke-ar-b42544af/；../../runs/20260916T053623-smoke-direct-ad4a3444/ | 小模型、单更新、无正式验证；不说明精度提升 |
| ADAPT-001 | partial-result | Agent 可连接项目并执行/记录实验 | code：初版工作台 17 测试、技能验证、源码差异见 ../../docs/ADAPTATION_REPORT.md 与 ../../runs/adaptation-validation/ | 初版只保留单次实验；自动多轮能力已由 ADAPT-002 恢复 |
| ADAPT-002 | partial-result | 心脏版自动队列可跨回合传递状态并管理实验 | code：43 项工作台回归通过，其中 26 项队列测试；实际 CLI 参数、研究包与预览通过，见 ../../runs/autonomy-validation/validation.json | 测试使用程序替身；CLI 未登录，真实模型回合未验证；不构成 AR/PCA 研究目标完成或精度提升 |

## AR/PCA 原有目标衔接（2026-09-16 13:44）

下列结论来自实际项目原有实验及本次复核，不属于 Agent 适配测试的新增模型成绩。项目路径均相对 `../../../`。

| ID | 等级 | 有限结论 | 验证维度与证据 | 未覆盖范围 |
|---|---|---|---|---|
| AR-REF-001 | proof-draft | 原 6845 的 90 例晚期自由预测 RMSE 为 66.79545 mV / 405.64495 nM | prediction/supported：`results/ar/reference/metrics.json`，90 例及补充状态 completed；文件 SHA256 `8c4fdb42bdfc50113914a469d83ae045e1d3ac32420e202f396de5f751daed14`；本次从逐例 free_clamp1 窗口 RMSE 重新合并核对 | 仅该固定模型和已查看的测试集，不证明新改动有效；不把条件诊断分数当作预测成绩 |
| AR-DATA-001 | partial-result | 遮掉未来标签不改变一个真实病例的完整自由预测 | code/data/supported（限定该检查）：`results/ar/analysis/summary.json: ar_forecast_boundary_check`；冻结源码、6845 权重，batch_022/sample00，两个正式入口均逐值不变；已观测锚点扰动对照会改变预测，退出 0 | 不认证所有预处理、样本近重复或完整数据质量；prediction 改善未评估 |
| AR-RUN-001 | partial-result | 当前 7 组正式训练为 4 运行、3 等待，运行 PID 与调度状态相符 | code/runtime/supported：13:44 SSH 的 squeue 6907/6909、各 run.json/training_log.json、/proc；423/350/67/67 轮，上界 500 ms；`results/ar/full/suite.json` 保存配置与冻结来源 | 训练和 90 例正式评估尚未全部完成；新模型 prediction 为 not-assessed |
| PCA-DEPLOY-001 | partial-result | GRU/MLP 对照包可在服务器导入，配对参数仅差记忆模式与输出目录 | code/supported（部署检查）：`results/ar/analysis/summary.json: pca_memory_deployment`；包 SHA256 `e6ea5bfecc0325b7203d4aa1deac505750e6bd3106ef58af101ebfbb672265fe`，14 文件一致；Bash/入口/参数检查退出 0；服务器 PyTorch 2.11.0+cu130 | 尚未提交训练，服务器 GPU 前后向留到任务短验证；PCA 新对照 prediction 为 not-assessed |

本轮未新增数值收敛、患者个体化或统计不确定性证据；不重复计入既有测试次数。

## 2026-09-16：训练段增量范围

| ID | 等级 | 有限结论 | 验证维度与证据 | 未覆盖范围 |
|---|---|---|---|---|
| AR-CAP-001 | partial-result | 全部 600 例的 0–500 ms 真实训练状态上，固定 6845 图扩散系数时所需 V/Ca 学习增量未超上限；每通道 6,535,950,000 点步 | code/data/supported（限定幅度范围）：项目 `results/ar/analysis/summary.json: ar_increment_capacity`，源文件/权重/输入指纹、600 个逐例统计与 execution；最大占比 87.18%/82.25%，V 下降阶段 47.72%；合成样例、12 例重叠和汇总恒等式核对通过 | 不证明网络已学会这些增量、不检查偏离真值轨迹后的饱和，不是自由预测成绩；不新增 PDE 收敛、个体化或不确定性证据 |

## 2026-09-16：许可观测历史的精确重复

| ID | 等级 | 有限结论 | 验证维度与证据 | 未覆盖范围 |
|---|---|---|---|---|
| AR-DATA-002 | partial-result | 750 例的 0–500 ms V/Ca 历史均有不同精确指纹，集合内及跨集合无完全重复 | data/supported（限定精确历史）：项目 `results/ar/analysis/summary.json: ar_split_duplicates`；600 例复用同日训练扫描，150 例新读，首尾训练重检及正反指纹对照通过；38.45 秒，预算 180 秒，session 22531 退出 0，无未来字段读取 | 未检近重复、空间等价或统计独立性；已有初态审查单独引用；不证明预测改善或完整数据质量 |

## 2026-09-16：正式汇总的预测边界

| ID | 等级 | 有限结论 | 验证维度与证据 | 未覆盖范围 |
|---|---|---|---|---|
| AR-COMP-001 | partial-result | compare 汇总只纳入权重记录的自由预测；条件诊断不进入改善统计，策略不匹配或缺预测时报错 | code/supported：项目 `results/ar/analysis/summary.json: ar_comparison_boundary_check`；4 个反例先失败，修改后 75 项测试通过；6 组真实短程自由统计逐值不变，90 例参考自比较差值零，2 类策略篡改被拒；内存编译和 diff 检查通过，集成退出 0 | 没有改变训练或模型精度；正式 7 组尚待完成；lint/typecheck 无配置且工具未装，不以软件检查代替预测验证 |

## 2026-09-16：物理与 ODE 候选的文献适配

| ID | 等级 | 有限结论 | 验证维度与证据 | 未覆盖范围 |
|---|---|---|---|---|
| AR-LIT-001 | partial-result | 已区分简化恢复状态拟合、完整离子 FNO 与压力容积 LNODE 的任务边界；形成与当前输入协议匹配的候选验收条件 | literature/source-inspection：项目 `results/ar/analysis/summary.json: ar_physics_literature`、报告同名小节；3 篇原始来源链接、已核章节、已有 PDF 哈希及源码接口映射 | 不是新模型或效果验证；未证明 CRN 隐状态可识别，未穷尽全部文献；LNODE 仅核查原始摘要/索引方法段 |

## 2026-09-16：非均匀步长的训练段可行性

| ID | 等级 | 有限结论 | 验证维度与证据 | 未覆盖范围 |
|---|---|---|---|---|
| AR-TIME-001 | partial-result | 12 个预定训练病例的 100–500 ms 中，快速上升只占 0.937% 点时刻，却在 2391/2412（99.13%）病例时刻涉及至少一个节点；当前数据仅有 2 ms 场标签 | data/source-inspection：项目 results/ar/analysis/summary.json: ar_adaptive_step_feasibility；后向差分 >5 mV/ms，另列 1/10 的说明性阈值，原始指纹/逐例计数/源码哈希/命令；计算 2.535 秒、预算 120 秒、退出 0；来源数据和代码未变 | 仅训练段小样本占用检查；不是自适应预测、未来尖峰探测或提速/精度结论；1 ms 标签和 Δt 联合推进尚未实现 |

## 2026-09-16：新基线完成与第五组启动

| ID | 等级 | 有限结论 | 验证维度与证据 | 未覆盖范围 |
|---|---|---|---|---|
| AR-BASE-001 | proof-draft | 新基线完成 500 轮/10 万次更新，按 ≤500 ms 固定验证选中 best 480；49 项模型状态与历史 6845 逐值相同，90 例主评估复现晚期 RMSE 66.79546 mV / 405.64507 nM | code/prediction/supported（限定复现）：项目 results/ar/full/first/baseline 的 best/last/run/log/metrics；来源、选模和汇总见 results/ar/analysis/summary.json: ar_full_baseline_training；best SHA256 9f39d68870b01e34858f03128789c579c3dd625a6d0ce3b960b668b18fbde048；CPU 汇总退出 0，壁钟 7.87 秒、计算段 0.98 秒，仅取 free_clamp1 | 补充指标未齐，六组正式配对未完；微小重算差异及 1 个事件匹配差异不代表改善/退化；未新增物理收敛、个体化或不确定性证据 |
| AR-RUN-002 | partial-result | clamp 只增加 train_feedback_clamp；已启动五组的单因素差异与冻结源码匹配；clamp 前 8 轮/1600 更新日志除耗时外与基线一致 | code/runtime/supported：项目 results/ar/analysis/summary.json: ar_full_baseline_training.post_baseline_runtime_check；19:23 SSH 原始 run/log 哈希、活进程、Slurm；两端 suite SHA256 5009065ad8eeec7541bc36ae6e8d7928f7c8b560dd0f95e14ac5a3d791ccda71；工具 950d8f 退出 0 | 仅启动与单步前缀；未保留中间权重不能逐参数核对；不预判限幅收益，events/nogru 启动后另查 |

## 2026-09-16：工作台移动后的入口修复

| ID | 等级 | 有限结论 | 验证维度与证据 | 未覆盖范围 |
|---|---|---|---|---|
| PATH-001 | partial-result | 工作台移入项目后，旧配置会指向不存在的嵌套 PDE 目录；修正根路径与入口文档后，doctor 及五个任务计划解析通过 | code/path-supported：项目 results/ar/analysis/summary.json: workspace_relocation；先复现 make_plan 的 Missing task working directory，再检查新根路径、25 批 NPZ 结构、依赖与四个结果链接；11 个 AR/PCA Python 文件哈希不变，验证工具 38addc 退出 0、壁钟 1.84 秒 | 只验证路径与结构，未重跑训练或回归套件；不属于新预测成绩，未修改保护队列状态、模型或远程作业 |

## 2026-09-16：运行资源与基线图核查

| ID | 等级 | 有限结论 | 验证维度与证据 | 未覆盖范围 |
|---|---|---|---|---|
| AR-RUNTIME-001 | experimental | 四卡各一训练进程，未见 CPU 配额节流；12 秒采样中 mixed/noise/range/clamp 的内核 CPU 比例约 5.4%/43.8%/45.3%/68.3%，全局整理停顿增加 3929，节点 1 大块连续内存稀少 | runtime/limited-supported：项目 summary 的 ar_full_baseline_training.runtime_resource_sample；24.77 秒资源样本、12 秒内核补查、cgroup/NUMA/进程/GPU 原始数值及完整命令；工具均退出 0 | 全局计数包含其他任务，未取内核调用栈，短窗非整轮吞吐；CPU 绑定提案已因资源条件变化撤回，未执行，不是精度改善 |
| AR-PLOT-001 | partial-result | 新基线两张正式 PNG 已从服务器 plots 子目录取回，字节哈希一致，图例和时间范围可读 | artifact/supported：results/ar/full/first/baseline/plots/training.png 与 loss.png；summary 的 ar_full_baseline_training.plots；核对 best/log 哈希并查看两图，无重绘或新增验证文件 | 训练曲线不能替代未来自由预测；首轮只查询模型目录顶层，随后按真实绘图入口定位子目录 |
| AR-ODE-001 | partial-result | 现有独立 ODE 的监督/选模协议与 7 组 AR 不同；当前源码 9 项 CPU 测试通过 | code/limited-supported：项目 summary 的 ar_existing_neural_ode_protocol_review；实际脚本、既有 8 次更新记录、源码哈希及工具 5ac320；测试 1.985 秒、进程 5.692 秒，退出 0，无新增文件 | 合成读取边界检查非真实数据遮蔽；既有 smoke 非当前源码完整重跑；无 CRN 残差，尚无配对预测效果证据，本轮未提交/修改远程作业 |
| AR-BASE-002 | proof-draft | 新基线 500 轮/100000 更新及 90 例主、补充评估全完；全部 49 项模型状态张量与 6845 相同，晚期全场 66.795/405.645、波前病例均值 59.912/386.278，首次激活节点漏检 46.862%，下降事件 F1 0.1799 | prediction/benchmark-supported：results/ar/full/first/baseline/metrics.json（af1300…）、full/summary.json（7bb59f…）；summary 的 ar_full_baseline_training.complete_evaluation；收集 1fb897、比较 2f1bfd 均退出 0；控制器确认 6909_0 完成退出 0，本地/服务器 suite 哈希相同 | 这是原失效的复现；仅 1 个历史模型比较、0 个已完成单因素比较，六变体待完成。波前按病例平均，事件时间条件于匹配；sacct 未启用，旧训练作业已超出控制器保留期 |
| AR-FACTOR-001 | partial-result | mixed 五长度各 9880 次正式课程后更新并覆盖晚锚点；range 228 轮范围值全零、日志前缀与基线逐值相同，含 28 轮 64 步训练；两次 mixed 正范围值约 1e-16 | code/training-execution-supported：项目 ar_running_factor_activation，实际运行配置/冻结源码/日志哈希与完整计数；064e95、f1baf3 均退出 0 | 日志相同非中间权重逐值比较；范围值涉及采样损失、标量比非参数梯度比；clamp 尚全单步，七组最终预测仍待完成，不据此取消训练 |
| AR-RUNTIME-002 | experimental | 原节点 0 绑定方案因两节点大块内存条件变化撤回，未执行；四组训练耗时自行回落。真实训练样本分配短测关闭大页均值慢 22.24%，编码数组哈希一致；冻结续训不保存 RNG 状态 | runtime/limited-supported：项目 ar_runtime_slowdown_followup；10 秒进程/全局计数、冻结源码片段、NumPy 2.4.2 的 ABBA 四个 CPU 子进程共 12.83 秒，初始路径失败已记录，恢复后全部退出 0；原四个训练 PID 与 Slurm 均存活 | 无内核栈归因；一个样本及短窗口不代表高压时段或整轮吞吐。未改系统/训练设置、重启或提交作业；不是预测改善，旧 CPU 确认不再待执行 |
| AR-NUM-001 | partial-result | 原 v10 生成器在一个训练病例 0–2 ms 按原保存精度逐值重现双场；两次内步减半的相邻 RMS 差约减半。起点 RHS 单次 2 ms Euler 对真实目标已有 2.304 mV/5.432 nM RMS 差 | numerics/short-interval-supported：项目 ar_generator_replay；原函数体/初态/图/标签哈希，43,573 节点，0.02/0.01/0.005 ms 内步，4 CPU 线程，24.44 秒（不含前置导入），695d3d 退出 0 | 使用完整初态仅核验生成器，未给 AR 增加输入；一个短段不能支持全程收敛、全训练容差或预测精度。仅禁用缓存/改验证线程数，无模型或远程作业修改，无遗留验证文件 |
| AR-GRAD-001 | experimental | 12 个训练窗口中 10 个 V 上升/下降参数梯度余弦为负，中位 −0.8279；范数比中位 2.5084，8 个下降项与总梯度负相关 | gradient/local-supported：ar_parameter_phase；冻结 6845/原 AR 图、372–500 ms，原损失及梯度和核对；最大误差 2.81e-7、相对 L2 3.60e-7，71.79 秒/2.046 GiB，18f611 退出 0 | 固定权重、单时间窗；未模拟 AdamW、裁剪和权衰的实际参数步，未重新加权训练或证明精度改善 |
| AR-GRAPH-001 | partial-result | 既有本地图差异在服务器冻结 AR 上复核：7,405 条边/节点不同于原生成器，距离多重集相同；检查进程设 leafsize=10 后规范边数组匹配 | code/graph-supported：ar_graph_difference；本地 SciPy 1.16.3、服务器 1.17.1 实际数组/源码哈希；876ac8、28a690 退出 0 | 不是首次本地发现；正式图未改、未重训，未确定对晚期误差的贡献，不唯一认证全部历史生成设置 |

## 2026-09-17：无 PCA 的 Neural ODE 本地探索

| ID | 等级 | 有限结论 | 验证维度与证据 | 未覆盖范围 |
|---|---|---|---|---|
| NODE-GRAPH-001 | experimental | 原始 43,573 节点 V/Ca/h 联合积分已实现；200 更新短训练出现激活消失，低 RMSE 不代表有效传播 | code/supported、prediction/failed（有限验证病例）：项目 results/neural_ode/session_20260916/round_2_graph；训练退出 0、458.244 秒，四例激活漏检约 99.99%；独立展示的 batch_020/sample00 有 51,677 真激活/7 预测事件、F1=0.0001935；完整窗口步长差 0.0000984 mV/0.0001252 nM，遮蔽/重载通过，PNG 已查看 | 尚未区分训练不足与结构不足；不是完整测试或 PCA 单因素实验；训练/选模允许未来，与严格 AR 不同 |
| NODE-GRAPH-002 | experimental | AR 网络可初始化一个联合连续场/记忆 ODE；初始化四例预测与 AR 基本持平；长窗口梯度可在本机显存内计算 | code/numerics/limited-supported：graph_memory_initial 的 verification.json/paired_val4，1/0.5 ms 差 0.01358 mV/0.08219 nM；99 项回归通过；graph_memory_backward_recompute 全 500 ms 反向检查 56.976 秒/4.69 GiB，梯度有限、权重逐值不变。前一次高显存检查主动停止，记录 resource_stop.json | 不能继承 AR 为精度保证；下降 F1 从 0.20198 到 0.18611；未完成新微调的预测验证，也未证患者能力或不确定性 |
| NODE-GRAPH-003 | proof-draft | 40更新微调降低全部90例的双场全窗口RMSE，但激活F1退化，联合验收失败 | prediction/partial-improvement：项目 results/neural_ode/session_20260916/report.md 与 round_3_graph_memory/test_all90；全窗25.7726 mV/170.7978 nM，对照53.6497/293.2225；激活F1 .479255/.571008，下降F1 .185571/.179894但下降精度更差。训练984.423秒、评估1119.503秒均退出0；权重选择先于测试且哈希一致；配对工具74c5c6退出0，numeric_gate_passed=false；代表性PNG已查看 | 新模型可用未来训练标签，与旧严格AR不同；非架构单因素归因、非全新盲测、单次短训练；未完成正常传播与患者/不确定性验证 |
| NODE-LOSS-001 | partial-result | 备用BCE激活损失可给自信但错误的状态更强电压梯度，旧恢复默认保持平方误差 | code/algebraic-supported：Live 101项测试（0fc427）、8文件AST/diff（54bfbc）、round4授权上限拒绝检查（57ef4f）；两个验证病例三帧的代数诊断见 activation_gradient_diagnostic.json；未计算参数梯度或优化更新 | 不是性能改善或失败的唯一原因；第四轮未获授权、未启动；不改第三轮冻结代码/权重/结果 |
| NODE-EVENT-001 | partial-result | 2026-09-18 原90例指标显示77例双场误差降低但激活F1下降，漏检与误报同时增多；无时间容差的节点覆盖也下降 | prediction/post-hoc-diagnostic：项目 round_3_graph_memory/event_diagnostic/diagnostic.json 与 PNG；CPU脚本4dbd3a，0.789秒退出0；1bee74核对原指标哈希、配对真值、计数恒等式与AST；激活误报235826→529809，首次激活节点召回.53138→.45860；主报告中文编码另已修复 | 没有执行模型/训练或改变第四轮提案；汇总不能唯一分开位置、时序与重复事件错配，条件时间MAE不能证明整体时序变好；非新盲测，仍未达成联合验收 |
| TRANSFER-001 | partial-result | 代码与图表包已生成，排除数据/权重/基底及逐节点 TXT；按来源收齐 2,798 张 PNG，补 56 张日志或已有预测图 | artifact/supported：`exports/pde心脏代码3.zip`，1,099,858,656 bytes，7,346 条目逐项读取并匹配 SHA-256；ZIP SHA-256 `cfcfd384496ae3b6168b880a01bc699c252a019cf7cd1cd2858cec71ce5a26c5`；5,597 个图表页面链接检查通过；记录在 `runs/transfer-package-20260917/verification.json` | 仅迁移包完整性；原模型代码未由本次整理修改。2,570 张属于 DIMON 参考资料；短实验/缺图及持续更新日志的快照范围在包内注明。未训练、推理或操作远程作业，不是预测改善证据 |

| NODE-QUEUE-001 | partial-result | 已注册 neural-ode 独立任务，只读预览与队列回归通过（2026-10-09 重建，原文编码损坏） | workflow/supported：problems/cardiac-research/items/neural-ode/task.json；runs/neural-ode-task-20260929-111403/checks.json；list/plan/packet/dry-run/queue-tests.log 5 项退出码 0；26 项队列测试通过；ar-pca 任务与历史预算 SHA-256 未变 | 任务注册不等于研究启动或目标完成；未创建任务运行目录、未调用模型；详见同目录 final-verification.json |

## 2026-09-30：空间记忆副本与服务器验证

| ID | 等级 | 有限结论 | 验证维度与证据 | 未覆盖范围 |
|---|---|---|---|---|
| NODE-GLOBAL-001 | partial-result | 独立实现132区域H、单/多尺度和软/硬反馈约束，原五文件哈希未变 | code/numerics：254 Slurm7051真实网格与全500ms检查，7052最终36测试；项目results/neural_ode_global_memory/session_20260930/{report.md,source_integrity.json,real_check.json,full_window_check/verification.json,tests_7052.log} | 新训练0更新，尚无效果改善；硬约束只是同驱动H收缩，非全系统保证；初始零输出分支的全窗验证不能替代训练后检查 |
| NODE-GLOBAL-002 | experimental | 形态评价器已在旧基线两验证例产出指标及PNG | evaluation/implementation：Slurm7049，initial_validation/metrics.json；V16.671mV/Ca109.819nM、Dice.6523、激活F1.6344；7052另测静息窗口缺失指标处理 | 小样本评价器预检，非新模型结果，不能归因缺少H；未选候选/用测试选模 |
| NODE-GLOBAL-QUEUE-001 | partial-result | 新工作台任务和CLI已部署，真实模型循环尚未运行 | workflow/partial：Slurm7050的agent_check.log显示errors=[]但未登录；新预算null由测试确保拒绝训练 | 等待新增时长/次数和登录方式，不复制凭据、不消耗旧预算、不称自主研究已运行 |
| NODE-GLOBAL-AUDIT-001 | partial-result | 离线复核发现并修正记忆约束零点梯度边界、续训计数、异常状态；统一课程和计划/权重校验 | source-reviewed、artifact-supported：2026-10-02 session_20261002/static_review.json；原5源码/3预训练初始化哈希一致，新副本44测试定义，未执行项目代码/SSH | 不是运行验证；新增检查与训练均待254 Slurm，旧36通过不可外推；模型效果与闭环稳定性未知 |
| NODE-GLOBAL-RUN-001 | partial-result | 2026-10-08 Slurm7162通过当前44项回归并开始六组训练，首组已有更新及checkpoint | code/workflow：session_20261002/resume_20261008/{tests_7162.log,job_7162_startup.txt,suite.json,budget.json,train_baseline.log,frozen_7162/sha256.json}；4.643秒全部通过，冻结11源码哈希匹配审查 | 启动快照；需实时查询7162和服务器账，非六组完成；H预测收益/单例推理延迟未验证；sacct历史统计不可用 |
| NODE-PURE-001 | partial-result | 独立直接导数ODE从零训练入口可用，无AR初始化或未来一步算子；历史GRU保留 | code/limited-numerics：CPU Slurm7164退出0，10测试通过；项目results/neural_ode_pure/session_20261008/{tests_7164.log,job_7164.txt,real_check_7164/real_check.json,frozen_7164/}；真实43,573节点/132区域、251帧历史与2ms预测重载通过，89,280参数 | 实现及初始化短验证，真实数据0更新；未新增GPU训练或修改7162；无完整预测效果/加速结论；检查后main仅改一处说明文字 |
| NODE-GLOBAL-SCREEN-001 | experimental | 7162六组均80更新/12验证；hard-H候选V17.57mV/Ca134.71nM/Dice.567优于所选baseline的22.97/148.10/.495；scratch短训未形成有效激活传播 | validation-screen：session_20261002/{suite.json,budget.json,screening_review.json,screen/}；12子进程exit0，6395.09秒，6/6名额使用 | 单种子、非独立测试；best步数25/25/80及scratch65不同；hard时序误差与误报上升；不能把旧scratch当新Pure结果或评价耗时当推理延迟 |

### NODE-PURE-CONFIG-500 — 2026-10-08
- 等级：partial-result
- 用户选择：500 epoch×200随机窗口更新，其余Pure参数不变；这是更新量对齐，未改变训练/验证监督协议。
- 修改：Pure main默认参数、独立Slurm训练脚本和README；正式GPU未提交，旧筛选额度未重置。
- code supported：Slurm7173 COMPLETED/exit0，Bash语法、10回归及真实网格2ms检查通过；CPU作业34秒。
- prediction/numerics/personalization/uncertainty：未新增证据，不能称完成500轮或证明预测有效。
- 证据：项目results/neural_ode_pure/session_20261008/config_500_review.json、job_7173.txt、tests_7173.log、real_check_7173/real_check.json及frozen_7173。

### NODE-FULL500-SUBMIT — 2026-10-08
- 等级：partial-result
- 用户新授权全部九组各500×200并量化推理，源模型不改；新session冻结源码、初始化哈希和单卡串行预算。
- code supported：Slurm7174 COMPLETED/exit0，44+10+9=63测试；7178报告入口exit0。
- 执行：7175 GPU检查/测速排队Resources；7176_0–8正式训练数组等待7175成功；7177最终汇总等待7176。未宣称训练开始/完成或实测速度。
- 方法：同43573节点、251帧历史、250帧预测、float32、batch1，3固定例×5重复/2预热，CUDA同步，分编码/积分/实际rollout计时并验证预测一致；显存峰值含三例常驻输入。训练后每组best自动重新计时及60例验证。
- evidence：results/neural_ode_full500/session_20261008/{manifest.json,submission.json,checks/,submission_*.txt}；新benchmark和runner静态交叉审查发现preview已有目录冲突，提交前已修复并冻结。
- prediction/numerics/personalization/uncertainty：尚无新增结论。旧80步screen不可作为正式500轮结果。

### NODE-BOUNDARY-001 — 2026-10-10
- 等级：partial-result

- 用户要求：内部状态＋各条边界动态→带位置信息的非线性特征→区域H，边界信息融合，不新增独立E。独立复制Pure，保留原框架与正式实验。
- 实现：节点72→16→24先编码再区域汇总；跨区域细边143→16→24，按有向区域对汇总后写入接收区域。观测率是后向差分/2ms，预测率由当前RHS计算，未读未来真值。
- code supported：CPU Slurm7204基线10测试通过；7207完整43573节点/132区域/251观测/250未来帧有限性、精确锚点与重载、记忆梯度检查通过；7208最终23测试通过，退出0。新增空界面验证器修正及因果输入回归仅影响检查入口，7207/7208的opnn.py SHA相同。
- 数量：19335跨区域细边、675有向界面、90568参数，H仍132×24。最后仍压缩各界面，不保证完整逐界面历史。硬约束仅相同固定drive下H方程收缩；新drive经du/dt依赖H，不能由固定u/h或原证明宣称闭环稳定。
- evidence：项目results/neural_ode_boundary_memory/session_20261009_2047/，real_check_7207/real_check.json、tests_7208.log、frozen_7207/、frozen_7208/及source_*.sha256；原Pure哈希记录original_pure_sha256.json。
- prediction/numerics/personalization/uncertainty：新精度、训练后GPU时延、数值收敛、患者能力均未评估。真实数据0优化更新，梯度检查目标是2ms后的记忆平方范数；初始化H读出为零，场损失第一轮写入梯度为零。未追加第十组500×200训练或改动现有作业。

### NODE-PURE-INTERIM-001 — 2026-10-14
- 等级：experimental；来源internal；进展experimental-signal。
- 用户授权：当天完整预测与误差对比。独立冻结Pure无H从零模型best epoch246（49400更新），原训练冻结时完成277轮；不追加训练或修改原九组。SHA256 5b2e93a0d6536f8d2e3f04226a73c9af3d5494cbb28c734984650fde521bc687。
- prediction supported（有限范围）：90例batch022–024，输入0–500ms，完整502–1000ms/250帧/43573节点。病例平均V5.612517mV/Ca37.386250nM，激活事件F1 .889198、下降F1 .939110，首次激活漏检5.343321%、误激活1.477184%、匹配MAE5.234023ms；晚期V6.791614mV/Ca51.143119nM。相对旧ODE第4轮平均误差降低67.48%/68.36%，V90/90、Ca89/90改善；相对AR两场90/90改善。
- code/data limited-supported：7275 GPU评估/测速完成exit0（21分25秒），7276 CPU汇总exit0（2秒）；冻结source与原manifest一致，checkpoint复制前后哈希一致。比较验证90唯一病例、250帧时间、阈值/容差、真值事件计数、persistence误差一致；只取AR部署free_clamp1，ODE不注入未来真值。不是全量原始数据哈希审计。
- runtime supported（当前权重/该设备）：RTX4090、float32、batch1、3例各2预热5重复；完整rollout中位3.518086秒，P90 3.520400秒；仅网络编码/积分及输出，不含数据读取、传输、指标、绘图。完整90例评估子进程约1122.85秒。
- 10/14绘图补充：Slurm7277 exit0/120秒，SCI重绘27PNG。重新导出固定batch022/sample00、01并与原test90逐帧指标核对；最大差异V2.45e-7mV/Ca1.40e-6nM以内。NPZ场图、三点与误差直方图统一固定分母，初始500ms不评分；90例比较只复用已核对的指标。56个下载产物哈希一致，抽查7张PNG显示正常。证据plots_sci_20261014/{manifest.json,artifact_sha256.txt,slurm_job_7277_final.txt,README.md}；这是绘图与两例一致性检查，不是独立90例复现，等级不变。
- 绘图口径修正：7277空间标题使用整窗NRMSE，用户指出重复4.08%后，7278修正单帧标注；随后7279合图exit0/50秒，最新plots_sci_combined_20261014/。六组单帧值与保存指标一致，两例三时刻共享物理色标与原节点绝对误差上限；sample00 Ca1.303658/4.447405/6.856186%，sample01 Ca.537900/.540169/1.115443%。sample01 1000ms真实V[−80.375,−77.688]mV，低值均匀颜色有原始范围支持。27下载文件哈希核对；查看三张合图。用户要求尽量不写test，移除本轮新建的当前test源码，冻结旧运行证据保留；最新核查只用真实产物。原预测/90例指标及证据等级不变。
- 参考PDF样式修正：7284程序正常完成13.567秒，两个绘图子进程exit0；33下载文件及提供的calcium.pdf原文件哈希核对一致，实际PDF渲染已查看。场viridis/绝对误差magma，3行类型×3列时间、原节点scatter、12×9英寸紧凑图，已覆盖原plots_sci_20261014/。共享显示范围V[−83.717552,22.25]mV/Ca[114.820046,1161.575317]nM，绝对误差上限60mV/696nM；单帧/全窗评分仍用原固定分母，六组值及250帧与原指标一致。最终Slurm控制器记录被清理、记账服务禁用，只保留分配记录/完成日志与查询输出；不声称独立复现或升级证据。
- 10/15仅整理交付：原plots_sci_20261014/保留11PNG、3CSV和纯量化summary.json；其余35项材料移动到archive/评估结果/训练评估/evaluation_20261014/plots_sci_20261014/，含原NPZ/source/manifest/日志。保留与移动的全部50文件本机/254哈希一致，归档映射及清单可追溯；历史运行路径记录不改写，后续重用入口改传归档目录。无新计算、科学结果或等级变化。
- 10/19追加失效病例图：研究者要求另选一例可视化并量化时间。选batch023/sample13，它是本权重90例中全窗V RMSE最大者（13.784737mV/142.326962nM，激活事件F1 .570053，首次激活漏检1020/25734节点、误激活6725节点、匹配时间MAE31.873918ms）。Slurm7368（CPU分区+1张4090，4CPU/16G）exit0，程序14.551秒：rollout导出子进程7.7秒（含启动、数据映射、权重加载与NPZ写出）、绘图子进程5.1秒；250帧误差与test90/metrics.json逐帧一致，最大差1.77e-7mV/1.09e-6nM。单帧NRMSE V2.475792/9.265811/16.872185%、Ca1.646260/11.130819/22.931832%（600/800/1000ms）；逐帧V NRMSE在732ms越过5%、816ms越过10%，Ca在738ms越过5%、784ms越过10%、946ms越过20%，均在1000ms达最大。预测于800ms后在右下区域生成真值没有的激活波，三点A/B约950ms出现虚假上冲。该例显示范围单独计算（V[−82.843414,19.875]mV、Ca[126.691564,1111.984253]nM，误差上限84mV/792nM），与两例b022共享色标不同。纯推理时延沿用runtime条目（同权重同设备中位3.518086秒/例，RK4固定2000次RHS与病例内容无关），本次未另做计时作业。源码改动：code/NeuralODE_Snapshot/plot_snapshot_sci.py新增--cases（默认仍为原两例），slurm/snapshot_plot_sci.sbatch透传额外参数；运行区archive/评估结果/训练评估/evaluation_20261014/plots_sci_20261019_b023s13/（22文件本机/254哈希一致），交付archive/评估结果/历史结果/NeuralODE/results/ode_pure/eval/plots/b023_s13/与254的plots_sci_20261014/batch_023_sample13/，snapshot_errors.csv两端各追加3行。等级不变，单例图不提升证据。
- 10/19数据集静息核查与真值时间线：对dataset/batch_022–024.npz只读memmap（Slurm7374扫描90例、7376打印b022_s01原值、7380画b023_s27真值；源码与输出在archive/评估结果/数据检查/{quiescence_scan_20261019,truth_timeline_20261019}/，本机/254哈希一致）。b022_s01最后上冲624ms，1000–2000ms共21,830,073个V值无精确0，V[−80.6875,−77.6875]mV、Ca[119.15,236.51]nM，相邻帧最大变化0.0625mV；生成器二维循环无刺激，湮灭后无再激发。90例按最后上冲：<1000ms 39例、1084–1296ms 8例、≥1736ms 43例（其中2000ms帧仍有激活节点且最后上冲=2000ms者19例）。b023_s13最后上冲2000ms，属持续折返组，先前“半路湮灭”说法已更正。b023_s27（19例中全窗V RMSE中位，90例第58位，7.036mV/53.05nM）真值：上冲66723/53006/101617次（0–500/502–1000/1002–2000ms），激活节点500ms 23394峰、1100ms 667谷、1600ms 18242、2000ms 2128，三点各激活4次。交付results/waves/v10/b023_s27_*；预测图作业7379按研究者改口在PENDING取消。只读数据集事实，不改模型、指标或等级。
- 10/23追加测试例正式图：研究者明确“先允许这次”本机运行（254不可连接；无远程作业提交/修改），按文件顺序选下一未绘病例batch022/sample02，不根据测试成绩筛图。同epoch246权重SHA256 5b2e93a0…521bc687，冻结main/opnn/utils哈希与原snapshot一致；RTX5070 Laptop、Torch2.10.0+cu128、原RK4/1ms、FP32 highest，观测0–500ms，自由预测502–1000ms。250帧空间RMSE与原test90最大差3.16e-7mV/1.29e-6nM；单帧NRMSE V2.952268/3.572279/1.507262%、Ca1.508612/1.192925/1.554270%（600/800/1000ms），整窗2.864710%/1.229194%，均为RMSE除以固定150mV/1200nM，不是相对真值范数。沿用b022_s00的三行三列viridis/magma、三点曲线与误差分布；本例显示色标单独取范围，不与旧病例直接比颜色。交付archive/评估结果/历史结果/NeuralODE/results/ode_pure/eval/plots/b022_s02/四PNG、traces.csv、量化metadata.json，根snapshot_errors.csv保留旧9行并追加3行；六文件发布哈希一致，电压/钙/曲线已目视检查。源码、预测、manifest、首轮打印中文路径失败日志及UTF8后复用预测成功记录在archive/评估结果/补充绘图/session_001/，未改变活跃模型源码/数据/权重。此为单例可视化与原指标一致性检查，experimental等级不变，非独立90例复现/新训练或速度结论。
- evidence：results/neural_ode_full500/evaluation_20261014/{evaluation_plan.json,snapshot.json,checkpoint/best.pt,test90/metrics.json,inference/inference_benchmark.json,comparison/summary.json,comparison/report.md,comparison/per_case.csv,slurm_job_7275_final.txt,slurm_job_7276_final.txt,artifact_sha256.txt}；PNG已查看；下载5个关键哈希与远端一致。
- 限制：单种子中途权重，不是500轮最终结果；AR监督/选模≤500ms，ODE监督可至1000ms且用4例未来窗选模，初始化/累计预算/clamp不同。旧第3/4轮为AR初始化后短微调，复用历史90例原始指标，未于本次重跑。测试集已开发暴露；未新增独立复现、dt收敛、患者个体化或不确定性证据；不宣称P0达标或架构因果。
- 10/23同例原始数据核查：研究者质疑b022_s02波形近似不动，沿用本次同例本地出图授权作必要追查；直接只读NeuralODE/data/750sample/batch_v10/data/batch_022.npz、sample02，原shape[30,1001,43573]/float16。全部251个500–1000ms导出真值帧与原值经固定Scaler往返逐值一致，坐标亦逐值相同；往返引入的最大物理差7.63e-6mV/5.82e-5nM。0–2000ms原始真值最后上冲778ms（前帧≤−20、后帧>−20），最后V>−20节点存在于812ms；600/800/1000ms该节点数18785/152/0，1000ms V[−80,−77.4375]mV，1002–2000ms新上冲0，2000ms V[−80.6875,−80.4375]mV。说明此例活动终止，预测窗后段主要为复极和Ca回落，不支持持续旋转波展示；终止的具体生成机制未在本次归因。复用已冻结plot_truth_timeline.py生成每100ms原始真值场和三点/活动曲线，全部与模型预测分开，PNG/CSV/纯量化JSON交付archive/评估结果/历史结果/NeuralODE/results/ode_pure/eval/plots/b022_s02/raw_truth/。直接证据、冻结源码、逐值核对、日志archive/评估结果/数据检查/truth_b022s02_20261023/session_001/；experimental，单例数据事实与绘图一致性，非独立全数据认证或新模型精度结论。

### NODE-PURE-INTERIM-001 — 2026-10-26 逐帧展示补充
- 等级沿用experimental；同一epoch246/49400更新冻结模型，90例batch022–024、43573节点/例、0–500ms观测与502–1000ms评分；训练/选模可使用后半段标签。本次只汇总既有全测试报告，无新增推理。
- 指标：每帧每例全节点空间RMSE后病例等权均值；NRMSE为100×RMSE/150mV或1200nM，阴影为病例间25%–75%分位，不是置信区间。600/800/1000ms V/Ca均值分别2.435807/1.209917%、3.998671/3.410920%、4.815508/4.837015%；这些是单帧均值，不能替代原全窗RMSE。
- 证据：archive/评估结果/历史结果/NeuralODE/results/ode_pure/eval/test90/time_errors/{nrmse_over_time.png,rmse_over_time.png,time_errors.csv,per_case_time_errors.csv,summary.json}；原metrics.json SHA256 5c86c9c822d258f51f0fd65356310242bc8ddfa84341b016a82b809a1b977242。CPU Slurm7610完成0:0，冻结archive/评估结果/时间误差/session_002/{source/,reference/,manifest.json,job_7610_final.txt}。90病例完整性、整窗重构、历史均值曲线、CSV/PNG与文件哈希一致；只读复核不提升为agent-verified。原中途权重/测试暴露/二维合成限制不变。


### NODE-PURE-MEMORY-TEST90-001 — 2026-11-02 完成500轮训练后的两组best全测试
- 来源internal；等级experimental，单种子二维合成数据的完整90例数值结果，本会话检查不构成独立复现或agent-verified。code/data/prediction在本次冻结实现和已暴露测试集范围supported；numerics的步长收敛、personalization及uncertainty校准not-assessed，不宣称P0已通过联合验收。
- 对象：Pure无区域记忆pure_baseline（训练500轮/100000更新，best epoch418/83800更新，SHA256 ec50ab9767cb110f96776cb4b209b88bbd05937aee077ff80b2b8940b96baa09）与区域记忆pure_multi（相同总训练预算，best epoch482/96600更新，SHA256 5dad5b13d04ebe1caa75695e343e86795c3022cb4ca7dd840de3ab71e910880d）。epoch从0起；各自按预先固定的4例验证选模，未用本次测试重选。硬约束pure_multi_hard未纳入本次比较，原训练继续。
- 数据/时间：训练batch000–019共600例，val020–021共60例；训练监督可至1000ms、选模未来窗502–1000ms；测试batch022–024各30例，共90例、每例43573节点。输入0–500ms，评分502–1000ms共250帧，500ms锚点不计分；部署rollout不接受未来真值。测试集有历史开发暴露，不称新盲测。Scaler V[-100,50]mV、Ca[0,0.0012]mM，固定NRMSE分母150mV/1200nM。

| 指标 | 无区域记忆 | 区域记忆 |
|---|---:|---:|
| 病例等权平均全窗V NRMSE（%） | 3.208044 | 2.767024 |
| 病例等权平均全窗Ca NRMSE（%） | 2.947906 | 2.337073 |
| V NRMSE病例间标准差（百分点，ddof=1） | 1.907174 | 1.476526 |
| Ca NRMSE病例间标准差（百分点，ddof=1） | 2.370274 | 1.493824 |
| 病例平均V RMSE（mV） | 4.812066 | 4.150536 |
| 病例平均Ca RMSE（nM） | 35.374873 | 28.044873 |
| 活动加权V/Ca NRMSE（%） | 4.105733 / 4.426006 | 3.862374 / 3.770775 |
| 激活事件F1 | 0.888409 | 0.899753 |
| 下降事件F1 | 0.942047 | 0.949378 |
| 激活区域Dice病例均值 | 0.865017 | 0.868376 |
| 首次激活漏检率（%） | 4.575281 | 4.755237 |
| 误激活率（%） | 1.662232 | 0.558133 |
| 匹配首次激活时间MAE（ms） | 4.406310 | 3.012070 |
| 90例纯模型推理平均（s/例） | 3.509198 | 5.096417 |
| 90例纯模型推理中位（s/例） | 3.509907 | 5.089851 |
| 90例纯模型推理合计（s） | 315.827863 | 458.677545 |
| 完整评估程序耗时（s，含预热/加载/I/O/指标） | 751.858342 | 828.102450 |

- 聚合/百分比分母：每例先在43573节点×250帧上求RMSE，NRMSE%=100×RMSE/固定量程，再对90例等权均值；不是逐帧RMSE均值、不是按真值范数归一化。事件F1=2×匹配事件数/(真事件数+预测事件数)，按全部病例事件数汇总、阈值−20mV、20ms一对一匹配容差。首次漏检率分母为测试节点-病例中真值发生上穿的节点数；误激活率分母为真值未上穿的节点数；首次MAE按真/预测均有首次上穿的匹配节点加权。无匹配时不能把缺失MAE当准确。
- 有限结论：区域记忆降低平均双场误差、提高激活/下降F1并减少误激活与时间误差，但首次漏检率4.575281%→4.755237%，推理更慢。配对V误差79/90例更低、11例更高；Ca54/90更低、36例更高，不能称逐例或全面改善。NRMSE均值差（区域−无区域）为V−0.441020、Ca−0.610833个百分点。单种子不证明所有H设计优越；与严格<=500ms监督/选模AR的协议不同，不单独证明架构因果。
- 计时协议：本次Slurm同一张RTX4090、4CPU、batch1，torch.no_grad、FP32 highest；每个模型首例完整预热2次，90例各做1次CUDA前后同步model.rollout计时。含历史编码、未来积分和250帧输出stack；排除数据读取、归一化、H2D/D2H、模型加载、图构建、指标/绘图及预热。90例均值是单轮逐例实测，不是每例重复5次的稳定性结论；时间标准差约0.009574/0.042577s。旧3val、暖2/重复5的正式benchmark（中位3.606006/5.154872s）独立存reference，口径不混用。
- 执行：254 Slurm8295，1张4090、4CPU、32GB、2h上限；2026-11-02 15:06:05–15:32:32 +08:00，COMPLETED/0:0、Restarts=0，运行26:27。先baseline后multi，各独立Python进程；复用原冻结evaluate_shape.py，新增包装仅计时并导出指标。语法检查及真实90例产物核查在Slurm内完成；未添加test文件或修改活跃训练代码、原始权重/数据及原训练作业。
- 直接证据与冻结源码：archive/评估结果/区域记忆/指标/session_001/，包含source/{pure/,run_test90.py,summarize_pair.py,evaluate_pair.sbatch}、checkpoints/{pure_baseline,pure_multi}/best.pt、training_manifest.json、reference/原训练记录/60val/旧benchmark、两模型metrics.json/timing.json/inference_times.csv、checks.json、Slurm起止与终态、命令计划plan.json及日志。原始best执行前后SHA不变，复制权重与训练/测试/计时/旧benchmark身份一致；两模型均90唯一病例/250帧、全部预测有限，空间时间物理/归一化误差及病例均值核对通过。
- 正式量化交付：本机NeuralODE/results/test90/{comparison.csv,per_case_metrics.csv,snapshot_nrmse.csv,summary.json}；254为results/neural_ode_full500/test90_final_20261102/。仅CSV/纯量化JSON，180行逐病例数据包含推理秒数；600/800/1000ms单帧均值另表，不混为全窗均值。45个下载文件哈希及4个发布文件一致；原epoch246测试与图原样保留。完整传输包remote_result.tar.gz SHA256 4d4bb938ce40b27fb4be0f4d83a90634a9cc4ce385f8749b9771ae3a80d13168。
### NODE-PURE-MEMORY-TEST90-001 — 2026-11-02 同病例正式图补充
- 复用上述两组最终best及同90test报告，experimental证据等级不变。Slurm8333 COMPLETED/0:0，1×4090/4CPU/32GB，3:43；无训练变更。6例×2模型：b022_s00/s01/s02、b023_s00/s13、b024_s00，12个导出均核对全250帧误差与8295报告一致。
- 58PNG：每组24张空间/常规三点/误差图，外加三病例完整AP合图及原单节点AP两图；对比区4图复用90例报告和已记录推理时间。三列600/800/1000ms、三行真值/预测/误差，V/Ca分图、viridis/magma、原始节点、单帧NRMSE。两模型/所有病例共用场与误差色标；显示范围与150mV/1200nM评分分母分开。
- 常规三点节点4610/16113/31927，展示完整0–1000ms真值，预测限于500ms锚点及502–1000ms；CSV观测段预测留空。完整AP保持原固定病例/节点26398、17440、20879及单例24624，不重新按当前模型效果选点。参考节点曾经历旧误差筛选，不能把单例图或选点结果当总体性能；以原90test指标为准。
- 直接证据/冻结源：archive/评估结果/区域记忆/绘图/session_001/{source/,reference/,manifest.json,plan.json,slurm_8333_final.txt,qa_contact.png,artifact_sha256.txt}；12份NPZ仅保留254同归档exports/，正式权重继续保留原8295冻结包。128个下载文件与远端哈希一致；109个发布文件核对通过，58PNG可解码并完成选图目视核查。
- 交付：NeuralODE/results/plots/{pure_baseline,pure_multi}/{b022_s00,b022_s01,b022_s02,b023_s00,b023_s13,b024_s00}/{voltage,calcium,traces}.png；同批error.png、metadata.json、traces.csv、traces_metrics.csv、comparison/、snapshot_errors.csv、point_errors.csv自11/2整理起在archive/评估结果/历史结果/NeuralODE/results/ode_pure/eval/test90_final_20261102/plots/，只含PNG/CSV/量化JSON。原epoch246图与原平均NRMSE/推理计时数据保留；本次不新宣称精度、推理加速或个体化结论。
### NODE-SOLVER-TRAIN-001 — 2026-11-02 Heun训练计时与完整60val复核
- 来源internal，等级experimental，进展enabling-result：降低固定Pure模型的求解计算成本，未闭合P0，也未证明长训收敛。code/numerics/prediction仅在本次有限检查范围supported；personalization和不确定性校准not-assessed。
- 对象：正在训练的pure_multi_hard冻结best epoch134（从0起，27000更新），SHA256 ec0d58120f164af33780c6d3d9bd6af285a01fe54adeefa6c85a9be25c17a20d。不是180轮last，也不是之前完成500轮的无区域/普通区域模型。所有候选用同权重、43573原始节点、h64、两图层、132区域H、原loss/AdamW、FP32 highest/COO。只有未来联合状态积分法/内步改变；观测历史GRU和历史H的RK4保持原实现。
- 代码：NeuralODE/models/integrators.py新增可微Heun两阶段，pure_ode.py新增可选solver，configs/default_config.py支持--ode-solver rk4/heun，trainer.py将其传入新模型。默认RK4与1ms不变；非默认solver写入model_config，恢复优先沿checkpoint。现有33项Pure/边界检查通过；Heun解析指数衰减呈二阶收敛、参数梯度正确、checkpoint内外梯度一致且solver重载通过。新类RK4对旧冻结类首例全预测最大归一化差2.3842e-7，非逐位相等。没有新增test文件。
- 预算/执行：8357单4090/4CPU/32GB/1h上限，COMPLETED/0:0，9:57；4种求解设置×5展开长度×3次更新=60次优化器更新，每次先重载同一best及AdamW状态，1次预热/2次正式，属于训练耗时/梯度微基准，不是累计60步续训。8359同资源、40min上限，完整60val两种设置分进程顺序运行，COMPLETED/0:0、17:37；8362 CPU汇总出图COMPLETED/0:0、2s。原7614/7186等训练与依赖未修改、取消或重复提交。
- 时间/数据：训练微基准固定batch000/sample00，0–500ms历史，后续8/16/64/128/250帧目标；loss_nodes4096仍推进43573节点×66维细状态及区域H。训练标签可至1000ms，原选模4val未来窗；验证输入0–500ms，评分502–1000ms/250帧。三例筛选用val seed20261008；Heun1ms在完整60val生成前选定，随后固定batch020–021全部60例确认，未用90test选积分器。原test结果未改变。

| 三例筛选 | V NRMSE % | Ca NRMSE % | 激活F1 | 纯模型均值s/例 | 原混合展开200更新估算s |
|---|---:|---:|---:|---:|---:|
| RK4 1ms | 4.061954 | 3.285342 | .884498 | 5.603107 | 2596.917409 |
| RK4 2ms | 3.956137 | 3.667693 | .875865 | 3.068887 | 1319.184313 |
| Heun 1ms | 4.058985 | 3.265395 | .885199 | 3.033742 | 1316.035548 |
| Heun 2ms | 4.535327 | 4.451266 | .734155 | 1.773605 | 686.656454 |

筛选护栏预先固定为双场平均NRMSE相对RK4各不增超过5%、激活F1不降超过.01、首次漏检率不增超过1个百分点；不是P0验收阈值。RK4 2ms与Heun2ms未过，不能只看耗时采用。

| 完整60val，同best | RK4 1ms | Heun 1ms |
|---|---:|---:|
| 病例平均全窗V NRMSE % | 4.422322 | 4.418623 |
| 病例平均全窗Ca NRMSE % | 4.580263 | 4.534644 |
| V RMSE mV / Ca RMSE nM | 6.633482 / 54.963158 | 6.627934 / 54.415731 |
| 激活 / 下降事件F1 | .845517 / .804567 | .847611 / .810389 |
| 首次漏检率% / 误激活率% | 4.196249 / 2.509436 | 4.149788 / 2.549111 |
| 匹配首次激活MAE ms | 8.407443 | 8.238177 |
| 纯模型推理平均 / 中位 s/例 | 5.472769 / 5.470234 | 2.936197 / 2.929357 |
| 250步完整优化器更新 s | 35.209106 | 17.194439 |
| 其中反向 s | 26.456112 | 12.445422 |
| 原混合展开200更新训练估算 s | 2596.917409 | 1316.035548 |

- 聚合与分母：每例全43573节点×250帧求RMSE，90/60病例均值不可混用，此处为60val等权均值；NRMSE%=100×RMSE/(150mV或1200nM)，不是单帧均值或真值范数比。事件F1按全部匹配事件计数汇总，−20mV、20ms匹配容差；首次漏检分母真激活节点，误激活分母真未激活节点，MAE按两者均有首次上穿的节点汇总。Heun在V32/60例更低、28更高，Ca49更低、11更高。相对均值变化V−0.083637%、Ca−0.995989%，分母为相应RK4病例平均NRMSE，不是下降百分点。误激活略升，不能称全面保真。
- 计时：同SlurmGPU分配内配对，CUDA前后同步；60val每例一次、首例暖2，纯模型含历史编码/未来积分/输出stack，不含I/O、归一化、H2D/D2H、模型/图加载、指标或出图；推理1.863897倍，耗时减少46.348960%（分母原RK4均值）。训练计时含扰动/前向/原损失/反向/裁剪/AdamW与额外梯度有限性核查，数据预驻GPU、不含I/O，完整250步2.047703倍、耗时减少51.164795%。200更新估算=五种展开长度各40次的实测均值之和，1.973288倍，不含验证/保存；固定单病例、500ms最长历史、仅2次正式重复，不是实跑整轮或对原34min/轮的承诺。
- 瓶颈与限制：250步RK4前向2000次完整网格RHS入口，反向重算3750次；Heun1ms为1000/1750。入口计数含checkpoint早停重算，非完整FLOPs数。该条原RK4更新35.209s中历史编码仅.527s、反向26.456s；说明此样本未来积分与反向重算主导，不把全部102h归为求解器。Heun250步裁剪前参数梯度相对RK4的L2差为0.151116（分母RK4梯度L2范数），不是相同训练轨迹；没有长训后精度/收敛结论，没有新增90test或患者个体化证据。
- 直接证据和冻结源：archive/性能实验/训练/求解器/session_001/{source/project/,source/legacy/,reference/best.pt,report.json,solver_checks.json,pure_tests.log,boundary_tests.log,slurm_final.txt}；session_002含固定候选计划、完整60val metrics/timing与source；session_003含CPU汇总源、checks.json、图与量化。109个文件传输SHA256及4个活跃求解器文件与验证源码一致。完整包evidence_all.tar.gz SHA256 54db59d1c2343ddd87850b356c5945b95e70efc6dc5e46a7e577e58b896ce057。
- 交付：NeuralODE/results/ode_pure/solver_training_20261102/，仅solver_comparison.png、validation60.csv、validation60_per_case.csv、screen_val3.csv、training_phases.csv、summary.json；254为results/neural_ode_full500/solver_training_20261102/。源码/权重/日志留archive。一次性驱动从开始即在archive；可复用Heun模块与正式训练入口保留。新训练可显式选--ode-solver heun --ode-step-ms 1；不会改变现有冻结队列。

### NODE-PECE-TRAIN-001 — 2026-11-02 可微PECE与分组检查点的训练加速

- 来源internal；证据等级experimental，进展enabling-result。用户明确需要训练加速，因此本条以完整反向和累计优化器更新计时为主。code/numerics/data=supported；长期prediction与personalization/uncertainty=not-assessed。不把旧PECE仅推理的计时作为训练证据。
- 对象：pure_multi_hard的固定best epoch134/27000更新，与NODE-SOLVER-TRAIN-001同一个冻结权重；SHA256 ec0d58120f164af33780c6d3d9bd6af285a01fe54adeefa6c85a9be25c17a20d。不是当前last或两组500轮最终权重。43573细节点、宽64、24维区域H、原AdamW状态和原loss；RTX4090、torch2.11.0+cu130、numpy2.4.2、4线程、最高FP32精度及原COO图。全部计算通过254 Slurm，原九组训练、依赖、权重和数据未改。
- 代码：NeuralODE/models/integrators.py新增可微AB3 predictor/AM4一次corrector，前两小步用RK4启动并缓存端点导数；初始及导数历史不detach，跨分组显式传递所有历史张量。pure_ode.py支持solver=pece、checkpoint_interval=4、rhs_checkpoint=False，非默认配置进入checkpoint。只替换未来V/Ca/h/H积分，不改观测历史的GRU与H-RK4。4输出帧为一激活检查点、关闭内部逐RHS检查点，减少重复反向重算，以显存换速度。默认RK4/interval1/rhs=True不改，resume沿用checkpoint，不受CLI新solver覆盖。正式slurm/train.sbatch可传模型名后的参数，并从NODE_CODE_ROOT或项目NeuralODE目录冻结源码，修正旧code/NeuralODE部署指针；无自动正式长训。
- 数值/软件核查：已有Pure10与Boundary23项检查通过；解析指数衰减8/16/32步误差2.0423e-6/1.3743e-7/8.8539e-9，PECE四阶检查、初值/参数gradcheck通过。Heun/PECE分组前后预测值一致，checkpoint开启/关闭的全部参数梯度一致且有限；新solver/策略的模型恢复通过。实际三分支20更新权重分别保存，重载后的首例完整250帧预测allclose(1e-6)。没有新建test文件。Slurm8374 COMPLETED/0:0，20:17:53–20:34:44，16:51；CPU汇总8378/8380成功；8379重绘因输出目录已存在失败，修复exist_ok后8380成功，训练测量不受影响，所有执行均在Slurm内。
- 微基准：固定train batch000/sample00、0–500ms历史；目标16/64/250帧，每配置每长度1暖机+2正式，**每次更新前重载同权重与AdamW**。计时CUDA同步，含扰动/前向/原loss/反向/裁剪/AdamW，不含数据装载。峰值为CUDA max_memory_allocated绝对值，十进制GB，不等于nvidia-smi保留显存。下表为250帧完整更新的两次均值：

| 配置（全部1ms） | 更新s | 反向s | 峰值GB | 前向RHS / 反向重算入口 |
|---|---:|---:|---:|---:|
| 原RK4，逐帧+逐RHS检查点 | 34.394333 | 25.620643 | 4.313514 | 2000 / 3750 |
| Heun，原检查点策略 | 16.574689 | 12.157798 | 4.263630 | 1000 / 1750 |
| Heun，4帧分组且无内层RHS检查点 | 13.364987 | 9.391931 | 6.269132 | 1000 / 1000 |
| PECE，同4帧分组策略 | 12.512506 | 8.471167 | 8.942027 | 1005 / 1004 |

Heun仅改积分器2.075112倍；同Heun改检查点策略额外1.240157倍。相对原RK4，优化Heun/PECE完整250帧微基准2.573465/2.748796倍。RHS入口计数不是总FLOPs，不能以其直接外推整轮训练。

- 实际短训：三分支各**累计20次更新，只在各分支开始恢复一次相同权重/AdamW**；共同seed20261102与training_plan.json，8/16/64/128/250帧目标各4次。随机取train前20批各30例；一半anchor=500ms、一半在0–500ms均匀抽样，输入止于anchor，标签不超过1000ms。每步配对相同噪声/损失采样种子。保留原优化器状态与学习率，不在这20步内调用epoch调度器；不是从头训练、20轮或完整200更新的一轮。OS页缓存预热一次，分别记录数据和计算；分支固定顺序且单次block，不构成严格I/O性能统计。训练块wall含取数/归一化/H2D及日志等，不含前后验证或保存。纯更新和wall均列出：

| 配置 | 20次更新wall s | 更新计算合计s | wall加速倍数 | 计算加速倍数 | 峰值GB |
|---|---:|---:|---:|---:|---:|
| 原RK4 | 258.028705 | 245.345220 | 1 | 1 | 4.313514 |
| Heun分组 | 113.596184 | 104.310760 | 2.271456 | 2.352061 | 6.270386 |
| PECE分组 | 110.508428 | 104.509566 | 2.334923 | 2.347586 | 8.942409 |

加速倍数=原RK4对应耗时/该配置对应耗时；Heun/PECE纯训练计算几乎一样，PECE相对Heun为0.998098倍，wall差主要在数据/其他开销，不能宣称PECE混合训练稳定更快。当前优先Heun分组作为后续训练候选，PECE保留可选。

- 验证与负结果：各分支训练前后固定3val=batch020/s14、batch021/s16、batch020/s05，输入0–500ms、完整评分502–1000ms。先每例全43573节点×250帧RMSE，再3例等权；NRMSE%=100×RMSE/(150mV或1200nM)，不是90例、60例、单帧均值或真值范数比。事件−20mV阈值、20ms匹配，F1按事件计数汇总；首次漏检分母真激活节点，误激活分母真未激活节点。

| 配置 | V NRMSE% 前→后 | Ca NRMSE% 前→后 | 激活F1 前→后 | 后首次漏检% / 误激活% | 后首次MAE ms |
|---|---:|---:|---:|---:|---:|
| 原RK4 | 4.061954→5.566503 | 3.285342→4.512969 | .884498→.668661 | 43.201424 / .099537 | 14.127728 |
| Heun分组 | 4.058985→5.018956 | 3.265395→3.824946 | .885199→.658854 | 42.928129 / .149305 | 15.723082 |
| PECE分组 | 4.102299→5.366292 | 3.254425→4.351253 | .885129→.689096 | 41.390495 / .200789 | 11.041684 |

三分支均有限，但20更新后双场误差与事件指标相对起点退化，原RK4也出现，不能据此把退化全归于新积分器。Heun后双场误差低于同预算RK4，但激活F1略低；PECE事件F1较高、场误差较Heun大，也不支持全面更优。短预算、单种子、3val、已训练中间权重且无完整epoch选模，**只支持训练速度改进，不支持长期收敛或最终精度保持**。没有新test90推理，原两组最终test90与正式图不变。
- 直接证据/冻结源码：archive/性能实验/训练/PECE/session_001/{plan.json,training_plan.json,reference/best.pt,source/project/,source/legacy/,source/train_compare.py,source/run.sbatch,checks.json,report.json,pure_tests.log,boundary_tests.log,slurm_final.txt}；各*_before_val3.json、*_after_val3.json与*_20updates.pt为三分支直接产物。session_002/source含CPU汇总与排版前源，checks.json及Slurm记录和quantitative为汇总证据。活跃4个模型/配置文件与GPU验证冻结源码哈希一致；slurm脚本在CPU汇总核查bash语法及新CLI解析。完整传输SHA256清单artifact_sha256_all.txt，冻结包evidence_all.tar.gz。
- 交付：NeuralODE/results/training_speed/pece_20261102/，仅training_acceleration.png、training_microbenchmarks.csv、short_training_comparison.csv、training_steps.csv、summary.json；254为results/neural_ode_full500/pece_training_20261102/。所有一次性驱动从开始即留archive；可微积分器、检查点策略及正式训练入口保留为复用代码，不清理数据、短训权重、原冻结包或现有作业。

- NODE-PECE-TRAIN-001冻结完成：79个下载产物逐文件SHA256一致，5个发布PNG/CSV/JSON与冻结输出一致；4个活跃模型/配置源与GPU验证快照一致，训练sbatch与CPU核查副本一致。最终evidence_all.tar.gz SHA256 9abbfde7ef5ad4cab50004fa86c0882c55112fb25994bfced845225c45b4f6a0。8379的失败日志/源码与8380成功记录均保留。无活跃一次性实验脚本需要清理。

### NODE-RK4-OPT-001 — 2026-11-03 保持RK4的检查点与图存储训练对照

- 来源internal；experimental/enabling-result。用户追问如何减少反向重算与每次GNN求导成本，故固定RK4 1ms、最高FP32与COO参考图数学定义，独立比较检查点位置及CSR存储。code/numerics=supported，data沿用已有冻结输入，长期prediction/personalization/uncertainty=not-assessed；不升级原模型科学结论。未修改原九组作业、权重、数据或默认策略。
- 对象：同pure_multi_hard固定best epoch134/27000更新，SHA256 ec0d58120f164af33780c6d3d9bd6af285a01fe54adeefa6c85a9be25c17a20d。43573节点、h64、24维区域H、原AdamW状态、原loss/噪声/4096损失采样节点、COO图或一次转换的CSR图。RTX4090，torch2.11.0+cu130、numpy2.4.2、4线程、matmul_precision=highest。没有更换求解器、混合精度或截断未来计算图。
- 预注册plan.json：train batch000/sample00，观察0–500ms，预测64/250帧（502–628/1000ms），每配置/长度1暖机+2正式；每一次更新都恢复同best及AdamW，各长度用同seed20261103+horizon。不是累计续训、完整epoch或原长训计时。计时CUDA同步，数据已驻GPU，包含扰动/历史编码/未来积分/原loss/反向/梯度裁剪/AdamW；用于核查的CPU梯度快照在计时外，不含I/O/验证/保存/模型加载。每次回收前模型并清理空闲缓存，CUDA峰值为进程max_memory_allocated绝对值、十进制GB，计时开始占用均.253683GB；不是nvidia-smi保留显存。
- 254 Slurm8513 COMPLETED/0:0、Restarts0，15:03:53–15:12:38 +08:00，8:45/25min上限，1张4090/4CPU/32GB；CPU汇总8514 COMPLETED/0:0、2秒/3min上限。已有Pure10项和Boundary23项检查通过，没有新增test文件或修改活跃数值源码。

| 250帧完整更新、全部RK4 1ms | 更新s | 前向s | 反向s | 峰值GB | 前向RHS / 反向重算入口 | 相对原策略加速 |
|---|---:|---:|---:|---:|---:|---:|
| 逐输出帧+逐RHS双层检查点，COO | 31.257019 | 8.461359 | 22.786606 | 4.307813 | 2000 / 3750 | 1 |
| 只保留逐输出帧检查点，COO | 24.288106 | 7.579605 | 16.700839 | 6.327138 | 2000 / 2000 | 1.286927 |
| 四输出帧分组，无内层检查点，COO | 24.092271 | 7.394452 | 16.690155 | 11.036808 | 2000 / 2000 | 1.297388 |
| 同四帧分组，CSR | 23.178276 | 7.117249 | 16.055785 | 11.037192 | 2000 / 2000 | 1.348548 |

64帧对应更新8.294954/6.604314/6.707056/6.448193s，峰值1.841954/3.857353/10.328795/10.327438GB。加速分子为本次原RK4策略同长度均值、分母为对应候选均值；不可混用11/2的34.394s基准。RHS入口包含checkpoint提前停止的重算，不等于完整FLOPs。保留RK4，只去掉内层检查点已有约1.287倍速度；四帧分组额外收益很小且显存明显增加，64帧还略慢。当前优先逐帧外层、rhs_checkpoint=False。CSR在同四帧策略上为1.039433倍，仅约4%的额外速度，不将其包装成大幅GNN提速；尚未测试逐帧外层+CSR，不能相乘外推其速度。

- 梯度/真实更新核查：比较首个正式重复与同长度基准，记录全部预测、裁剪前全部参数梯度、一次AdamW后的参数及原loss。预先容差：归一化预测maxabs≤1e-4、梯度相对L2≤5e-3（分母原RK4梯度L2）、更新后参数maxabs≤1e-4、loss相对差≤1e-3。8行均通过。250帧外层/分组COO/分组CSR的预测maxabs分别5.61774e-6/8.62777e-6/2.78652e-6，梯度相对L2为9.37972e-6/1.16131e-5/5.37881e-6，一次更新后参数maxabs均1.49012e-8；不是逐位相等，不能保证多轮轨迹完全一致。
- 同权重3val：batch020/s14、batch021/s16、batch020/s05，输入0–500ms、评分502–1000ms，全部43573节点×250帧每例RMSE后3例等权。NRMSE%=100×RMSE/(150mV或1200nM)，不是60val/90test或单帧平均。三种COO设置V/Ca均4.061954220/3.285341896%，CSR为4.061954220/3.285342020%；激活F1均.884497617，首次漏检4.506618449%、误激活1.736742749%。事件−20mV阈值、20ms匹配，F1按事件计数汇总；首次漏检分母真激活节点，误激活分母真未激活节点。本次无新累计训练或新90test，不把原权重等价性核查称为训练后精度验证。
- 首次算子采样：每种COO/CSR在真实0–500ms历史所得联合状态上，固定状态requires_grad，直接调用单个_rhs做输入/参数反向，2暖机+3次profile；包含全部节点、相同原权重，但**不包含整段积分、历史反向或checkpoint重算**。报告中有aten::addmm/mm、native_layer_norm_backward、COO的_coalesce和CSR的sort等显著项目，说明后续可检查密集矩阵乘、归一化融合和稀疏布局转换。CSV同时保留算子归因与设备kernel条目，存在重叠，不能直接求和当完整训练占比；未据此证明某单个算子支配全部训练。TF32/AMP、编译/融合、缓存转置、自定义反向、本次都未验证。
- 方法说明的web-source：PyTorch2.11官方checkpoint文档 https://docs.pytorch.org/docs/2.11/checkpoint.html 说明激活检查点以反向重算节省内存；官方sparse.mm文档 https://docs.pytorch.org/docs/2.11/generated/torch.sparse.mm.html 说明COO/CSR稀疏×稠密支持反向。上述文档只支持API/机制，不支持本项目速度或科学精度。访问2026-11-03。
- 可直接使用：新训练`--ode-solver rk4 --ode-step-ms 1 --ode-checkpoint-interval 1 --no-ode-rhs-checkpoint --checkpoint-steps`，已有入口支持，README补充同次对照。resume继续沿用原checkpoint内策略，不自动切换运行中训练。CSR仅在本次独立冻结驱动中一次转换，不改默认数据图或新增活跃配置。
- 直接证据/冻结源码：archive/性能实验/训练/RK4/session_001/{plan.json,source/benchmark.py,source/run.sbatch,source/project/,source/legacy/,reference/best.pt,report.json,*_val3.json,pure_tests.log,boundary_tests.log,slurm_final.txt}；session_002/source、slurm_final.txt和quantitative含CPU汇总、PNG与量化。84个下载文件逐项SHA256一致；evidence_all.tar.gz SHA256 591be62fd0dc7b799da637046173db7448290f99141070c3e099fcd46fc897ce。一次性驱动从开始就在archive，无活跃数值源码需清理。
- 交付：NeuralODE/results/training_speed/rk4_optimization_20261103/，仅rk4_training_optimization.png、training_timings.csv、gradient_consistency.csv、rhs_profile_operators.csv、validation3.csv、summary.json；254为results/neural_ode_full500/rk4_optimization_20261103/。原plots/test90和既有加速结果保留。证据范围仍是单权重、单训练病例、少量重复及3val的实现/性能试验，未确认整轮时间、长期收敛或患者预测能力。

### NODE-LONG-HORIZON-PILOT-001 — 2026-11-03 自由未来窗口调研与两组微调初筛

- 来源internal（代码/实际作业）与web-source（4篇原文机制对照）；等级experimental，进展enabling-result + experimental-signal，不是候选主问题解。code接口/锚点/梯度/保存支持；数值选点与连续状态核查支持，步长敏感性补充作业8640尚在排队；prediction只获得4val探索信号，未验证90test或独立病例泛化，personalization/uncertainty未评估。
- 授权/范围：研究者提出固定0–500ms真实观测，先预测502–1000ms再连续至2000ms，可选未来输出区间。本会话误将“50轮”解释为50训练epoch，研究者明确撤回；没有提交50epoch作业，也不沿用该预算。当前研究只启动plain/balanced各12次累计优化器更新的小pilot，原九组训练、权重、数据及依赖均未改。
- 父权重：已完成500epoch的pure_multi，best epoch482/96600更新（epoch从0起），SHA256 5dad5b13d04ebe1caa75695e343e86795c3022cb4ca7dd840de3ab71e910880d。不是pure_multi_hard中途权重。h64、24维区域H、43573节点，RK4 1ms、最高FP32；每组新AdamW、lr1e-5、原loss其余权重/历史噪声/4096损失节点/裁剪1，完整未来计算图，不在1000ms重置GRU或回灌真值。使用先前已验证的逐输出帧外层checkpoint、rhs_checkpoint=False；两组设置一致。
- 数据/时间：原600train/60val/90test文件切分。只输入0–500ms历史；训练标签/验证选模可用到2000ms。原模型无微调直接延长为基线。训练计划在开始前固定seed20261103，12个不同训练病例，终点1000/1250/1500/2000ms，先短后长；两组用同计划/同噪声种子/同损失节点。不是严格未见训练时间范围的外推，也不是移动真实观测窗口。所有25文件只读头核对1001帧；test未来值和预测均未读取/计算。预测原始数据不放交付目录。
- 机制/代码：NeuralODE/models/long_horizon.py与scripts/finetune_horizon.py为复用入口；trainer.field_loss新增可选target_anchor、selected_nodes，默认调用不变。plain用整个窗口原loss；balanced将502–1000和1002ms至终点分别按原loss归一化，各占.5。后段预测差分与事件用模型1000ms预测锚点（保留梯度），真实差分与事件用真实1000ms标签锚点，后者仅参与loss，未进入模型。共享节点只抽一次以隔离时间损失策略。终点查询1000/1500/2000与完整750帧输出、分段保留全部V/Ca/h/H状态的推进、真实锚点差分toy检查均通过，已有10Pure+23Boundary检查通过，没有新增test文件。
- 验证：60val按1500ms后是否有新上穿−20mV分层，35例有、25例没有；“无新上穿”不等于严格全静息。训练前固定seed分层选4例：batch021/s04、s09、s29，batch020/s22，两组各2例。选择和评分均在val，不是测试。NRMSE%=100×每例空间时间RMSE/(150mV或1200nM)，再4例等权；窗口分别502–1000、1002–1500、1502–2000及502–2000。事件按匹配计数汇总，−20mV、20ms容差；首次漏检分母真激活节点，误激活分母真未激活节点，无事件/匹配的F1或MAE为None。

| 4val / 各12更新 | 502–1000 V/Ca NRMSE% | 1002–1500 V/Ca NRMSE% | 1502–2000 V/Ca NRMSE% | 1502–2000激活F1 | 前段护栏 |
|---|---:|---:|---:|---:|---|
| 原模型，0更新 | 3.301053 / 3.233151 | 13.444026 / 12.607133 | 44.337246 / 82.032835 | .027824 | 基线 |
| plain | 3.431409 / 3.274629 | 12.943456 / 11.948026 | 31.901631 / 51.621565 | .010122 | 通过 |
| balanced | 3.488162 / 3.322531 | 12.844993 / 11.955466 | 31.250507 / 50.821204 | .010594 | V超限 |

- 用户关心的新增完整1002–2000ms窗口（500帧）另在Slurm8642从每例两个等长子窗的平方误差精确合并，再病例等权：原模型V/Ca33.306219/58.998379%，plain25.115147/38.196847%，balanced24.665781/37.658782%。没有直接平均两个子窗的病例均值，也没有拼加事件计数冒充该窗事件F1（跨1500ms的匹配需要原事件序列）；该补充仅报告双场指标。
- 相对变化：1502–2000ms plain双场平均NRMSE较基准下降28.047785%/37.072070%，balanced29.516354%/38.047729%；分母为对应基准44.337246%/82.032835%，不是百分点。plain前段V/Ca相对增加3.948944%/1.282919%，balanced5.668172%/2.764501%。探索护栏是前段双场各不增超5%、激活F1不降超.02，不是P0验收标准；plain通过，balanced的V未过。评分场误差权重早/中/晚.5/.25/.25、晚段F1罚项.02*(1−F1)，plain .172081、balanced .170405、基准.226306。依预注册护栏优先plain作为后续研究起点，不把较低总分的balanced自动替换原模型。
- 负结果/限制：晚段场误差仍很大，激活F1反而由约.028降至.010，长时波动结构未恢复；plain晚段首次漏检11.053→51.399%、误激活99.249→68.897%、匹配MAE240.400→277.956ms，存在明显权衡。原权重直接积分能运行不等于2000ms准确，少量微调场误差下降也不是自由窗口预测成功。后段“无新激活”两例的plain V/Ca仍38.423/73.124%，有新激活两例25.381/30.119%，不能只报总均值。没有新90test、长训收敛、独立复核或真实患者结论。
- 样本覆盖诊断（Slurm8641）：每组12个不同训练病例，但只有2次更新监督至2000ms，这2例在1500ms后均有新激活，没有“无后段新激活”的完整长窗训练样本。这是覆盖不足的证据，不单独证明它是全部漂移的原因；下一阶段优先扩大/平衡长窗状态覆盖，同时保留短窗回放并给晚段事件设独立护栏。前后等权并不自动保护前段；它在1250ms终点时还会相对加重较短的后段，这一机制和学习率/采样需要进一步区分。
- 保存/失败恢复：GPU8609于16:58:06–17:11:39运行13:33，plain12训练与4val已完成并保存，随后重载逐元素容差1e-5失败（max1.07437e-4），JobState FAILED/1:0。源码、权重、验证保留，plain没有重训。8621于17:20:39–17:32:37运行11:58，复用父权重/原计划/原baseline，先做plain检查点往返与重复推理控制，再仅完成balanced12，COMPLETED/0:0；CPU8625汇总成功2秒。原8613依赖失败未运行，未擅自改依赖/取消作业。
- 长窗浮点控制：plain检查点往返state/config逐值一致，同实例重复max6.00517e-5、重载5.76079e-5，RMSE1.53530e-7/1.54230e-7；balanced state/config也一致，重复/重载max1.52290e-5/9.89437e-6、RMSE9.50775e-8/8.87790e-8。新检查明确为state/config逐值一致、max≤1e-3且RMSE≤1e-5，并记录同模型重复控制；这是在失败后修订的检查标准，未伪称原1e-5逐元素检查通过，也不承诺逐位预测一致。两组源版本的PureGraphODE、trainer与默认配置哈希相同，后续只改变重载核查/恢复入口。
- 计时：plain训练取数/前向/反向/优化器合计约485.50s，仅从原stdout恢复打印精度（loss6小数、grad3有效数字、秒数2小数），峰值显存未恢复，交付留空；balanced493.288949s、峰值CUDA allocated13.073467十进制GB（不等于nvidia-smi占用）。不同作业/缓存且plain精度有限，不据此作策略性能结论。所有一次性恢复/绘图/诊断源均在archive，可复用模型/入口保留。
- 调研：4篇primary-source原文机制与差异已写references.md的2026-11-03对照表。Neural ODE只支持连续查询接口依据；GNS给出滚动分布误差/扰动思路；MP-PDE的pushforward与temporal bundling不等同本次完整梯度微调；2026 MPINeuralODE为LV预印本，其全状态/已知物理残差不能直接用于只有V/Ca的CRN。文献未证明本项目长窗泛化。
- 直接证据/冻结源：254:/data1/mhl/PDE 心脏代码2/archive/long_horizon_20261103/pilot_001含原计划、父权重、旧冻结源码、baseline、plain12权重/验证、失败日志；pilot_003含恢复与最终复用源码、plain往返控制、balanced12权重/验证、两组汇总report；pilot_004含CPU汇总源及PNG/量化；pilot_006含CPU训练样本覆盖与1002–2000ms精确合并。半步长补充诊断的源码/排队状态在pilot_005，Slurm8640仍PENDING/Priority，尚无数值结果，不纳入当前完成结论。
- 交付目标：NeuralODE/results/long_horizon/pilot_20261103/，仅PNG/CSV/量化JSON；权重/源码/日志/manifest留archive，不覆盖原plots、test90或现有正式模型。完整运行清单与最终传输哈希在归档根；当前结果止于单种子、单次小pilot、4个开发验证病例的数值信号。
- NODE-LONG-HORIZON-PILOT-001交付冻结：已完成阶段173个文件传输SHA256逐项一致，12个发布PNG/CSV/量化JSON与归档一致，4个活跃数值/入口文件与pilot003冻结源码一致；包evidence_all.tar.gz SHA256 0bef3722bcf14be337a65c88e299222b90eebd8fb3fd01bf3adbcba480a2ad39。pilot005仅冻结补充诊断源码/提交/排队快照，后续8640运行产物不在该完成阶段包内。数值入口/模型为复用代码保留，一次性驱动均在archive，无活跃一次性文件需清理。

### 2026-11-03 19:21补记：8640半步长诊断已取得，后段漂移非步长减半可消除

NODE-LONG-HORIZON-PILOT-001补充数值证据，仍为experimental。8640实际于19:11:26开始；脚本全部产物齐备、stdout EXIT_CODE=0，退出快照RunTime1:18仍标RUNNING；19:21在线Slurm已查不到该job，不能伪称已采集COMPLETED终态。核查原父权重的两个预先指定val病例（原固定4例中的第一/最后，batch021/s04及batch020/s22），比较RK4 1ms与0.5ms至2000ms，未训练新权重。

1502–2000ms，s04的V NRMSE 30.442561→30.436628%、Ca46.248101→46.284489%；s22的V55.083096→55.082974%、Ca131.082929→131.083053%。分母150mV/1200nM，先该病例该时间窗空间时间RMSE，两例未合并成总体结论。减半步长没有消除这些巨大的后段误差，支持当前主要是所学轨迹/动力学的长期漂移，而非这两个病例上的积分步长误差主导；不等于证明所有病例、所有步长均无数值敏感性。

原模型2000ms预测值还出现显著越出训练归一化参考范围：s04在1ms时V[-55.806,270.116]mV、Ca[333.085,5097.066]nM，半步时V[-55.866,269.898]、Ca[336.161,5107.055]；s22在1ms时V[-88.900,65.477]mV、Ca[1518.166,3804.503]nM，半步近似相同。这里是预测值，不是对应真值范围，也不是用参考范围裁剪后的结果。原4val逐帧平均误差从1000ms V/Ca5.459914/5.999101%增到1500ms20.469749/19.806543%、2000ms72.881178/165.668821%，属于逐帧病例均值，不与整窗NRMSE混淆。

机理解释区分事实与推断：预训练只监督到1000ms、实际从500ms自主积分到2000ms达1500ms、微调每组仅两次完整2000ms监督均为后段有新激活，是已记录事实；偏离训练状态后神经网络导数/内部h/H可能加剧漂移，是与结果相符的解释，具体哪个模块主导尚未消融，不直接归因于区域H。tanh限制导数大小不等于限制积分后V/Ca状态或保证正确吸引子。本轮没有实现新的物理残差或稳定性正则。

直接证据254:/data1/mhl/PDE 心脏代码2/archive/long_horizon_20261103/pilot_005/{source/,slurm-8640.out,slurm_start.txt,slurm_exit.txt,quantitative/}；10文件传输SHA256一致，独立补包supplement_8640.tar.gz SHA256 5ffbf19f66f5271c4c4d736a20ca93845ba1af591fa027ad7ea3e2cbd86c3564。原已完成阶段evidence_all.tar.gz保留不改。step_refinement.csv与diagnostic_summary.json已补到NeuralODE/results/long_horizon/pilot_20261103/，原主试验指标不变。
### NODE-LONG-HORIZON-TRAIN-002：10%整段目标、真实预检查通过，360更新已启动（2026-11-03 21:12）
用户明确要求1000–2000ms的V/Ca NRMSE分别<10%，并答复按整段平均，不要求逐时刻。计算保存帧1002–2000ms：每病例在500帧/全部43573节点求RMSE，除固定150mV/1200nM，再对病例等权；不要求每个病例均<10%。原0–500观测，train监督至2000、val选模至2000，未来真值只进入loss/评分，不反馈进模型；是扩展监督后的病例泛化，不是未接触监督时间区间外推。
独立从pure_multi best482（5dad5b13d04ebe1caa75695e343e86795c3022cb4ca7dd840de3ab71e910880d）初始化fresh AdamW1e-5，plain原损失、FP32/RK4 1ms、完整未来反向、外层逐帧检查点/关闭内层RHS检查点。360更新含270个2000ms终点和90个1000ms终点，600训练例无放回抽取360，seed20261103。每20更新在固定分层12val选max(V,Ca整段平均NRMSE)最小且早段NRMSE相对≤+5%/激活F1绝对≥−.02的best，原子保存每步last。结束固定best评全部60val，仅通过10%和前段条件后核验90test；test不参与选方法。原九组作业与正式权重未改。
8649 FAILED/1:0（21:00:57–21:01:07），提交脚本错误指向服务器不存在的NeuralODE/data；33旧测试通过，load_data失败，训练0更新。完整失败证据train_10pct_001/failed_8649.tar.gz，SHA256 5f7eb426afce04118ffcdd4fdacc5964a1630988e853e933ec9d0219193fae08。已核实服务器实际dataset路径，另建train_10pct_002，不覆盖失败冻结源码。
8650 COMPLETED/0:0（21:02:01–21:10:43，8:42）：10 Pure+23 Boundary通过，4真实更新完成（3完整长窗+1短窗），peak13.138GB。定期best保存、真实整窗RMSE与两半窗平方加权恒等式、病例等权聚合、全部源码AST检查通过；360例唯一/270完整长窗计划核查通过。重载state/config逐值相同，重复max2.8014e-6/reloadmax2.5630e-6，RMS7.3685e-8/7.4080e-8归一化，均在既定容差内；typecheck/lint未配置。此预检查仅证实执行和指标一致性，2val/4更新不能支持达标或泛化结论。
8651于21:11:21开始RUNNING：1张4090、4CPU、48G RAM、10h上限，预计约7–8h实际阶段耗时（排队另计，非保证）。当前阶段尚无达标结果；L1可行性仍conjecture，原pilot科学结果仍experimental。直接证据/冻结源码254:/data1/mhl/PDE 心脏代码2/archive/long_horizon_20261103/train_10pct_002/{source/,preflight/,training/,preregister.json}。预检查及初始Slurm状态独立包preflight_evidence.tar.gz，SHA256 0ba9e3bc8797b4a22543c9333004f6d08161c326fe390a28bc042aeb6586e1f0；源包2d527929af83a883a1d66deb8616bb5b28189b31c5822dd1d95cf2b0b86e9b1e，提交脚本284c61173763c4d43621ee409e70662bac2c42efa1846421d1faf9664f06d7f1。
### NODE-FREE-WINDOW-STATE-001（2026-11-03 21:48）：状态干预两例结果与后续一致性训练
本goal前一回合归类progress：完成长窗训练入口与真实核查，启动8651；本回合继续得到可改变路线选择的新数值证据，并实现/启动独立配对训练，不以状态整理当进展。
8656 COMPLETED/0:0，21:33:24–21:36:57，5090/4CPU/32GB，两个预先固定val病例batch021/s04、s29（一个1500ms后有新激活，一个没有；后者不等于完全静息）。原pure_multi best482权重不训练，500ms起自主推进，1000ms实施一次状态干预，评1002–2000ms（500帧全部节点，每病例RMSE/150mV或1200nM后两例等权）。两例模型/干预严格配对，不能与4val或12val结果混算；未来测试集未使用。
策略：V/Ca NRMSE%、激活F1、下降F1。原推进30.662165/48.500228、.167286/.271614；仅用自身预测前缀重编码16.106534/13.346306、.195563/.239447；真历史编码后仅替换场31.838352/50.490501、.171242/.284794；仅局部h11.110913/8.281627、.386301/.417064；仅区域H28.572842/45.105919、.167031/.286261；完整编码态20.269645/16.289226、.298253/.344321。后四项消耗≤1000ms验证真历史，明确oracle，不能列作可部署性能；h/H只是编码估计，不是真实CRN隐态。各组激活评分的1000ms预测锚点对应干预后实际场，真值锚点仍是真实1000ms。self_reencode只用≤500ms真观测及其后自身预测，原观测及可训练权重不变。单例s29该可部署候选V8.22821/Ca5.60761%，但两例均值仍未达10%，下降事件F1还恶化，不声称恢复长期动力学或总体达标。
局部态1000ms自由推进RMS .62458/.63812、maxabs3.47705/3.37865；真历史编码RMS .32706/.31438、maxabs .93216/.94038，显示两种状态构造存在差别，但坐标并非物理真隐态，不据此证明h单独因果、充分闭包或H无用。两个病例仅改V/Ca未改善、改局部编码态改善更大，支持优先研究记忆态一致性的适配假设；不能裁定一般机制。证据等级experimental、data/numerics/prediction限此诊断，其他维度未认证。
8658 CPU汇总COMPLETED/0:0，21:44:24–21:44:26，2秒。图已目视核查（原始与self组和oracle组分色/纹理、10%线、诊断注记清晰）；7个PNG/CSV/纯量化JSON交付NeuralODE/results/long_horizon/free_window_methods_20261103/，对应服务器results/neural_ode_full500/free_window_methods_20261103/。单帧曲线为病例平均单帧空间NRMSE，柱图为病例平均整窗NRMSE，两者不混淆。直接证据254:/data1/mhl/PDE 心脏代码2/archive/free_window_methods_20261103/session_002/及session_004/quantitative/；原源包及结果在completed_stage.tar.gz，SHA256 5841b1141e413baf349f532b6ce0cb278fc8c8d1f6dd67107f3062b904606799，129文件传输哈希一致，session003冻结的21个Python源码与当前活跃源码一致。包只冻结已完成阶段和在跑/排队作业的源及初始状态，不能冒充8655/8657结果；8653/8656终态曾直接查询见成功，后下载final.txt已purged，保留Invalid记录，不伪造终态快照。运行stdout EXIT_CODE=0及完整结果支持执行成功。

NODE-FREE-WINDOW-CLOSURE-001：依据上述诊断做最小适配试验，非宣称新颖。在原plain场/事件损失外，完整自主轨迹在1000/1500ms轮换抽一个边界，比较推进得到的局部h/区域H与当前编码器从该训练病例真历史得到的stop-gradient估计；加0.001*(局部MSE+区域MSE)。真历史编码态只作训练loss目标，不替换预测状态、不进入验证/部署预测；自主500–2000ms梯度保留，历史编码仍沿原16帧梯度规则。该一致性不是实际21维隐态监督，合理性和收益待实测。
现有long_horizon.py新增rollout_with_anchor/memory_closure_loss，finetune_horizon.py新增closure策略。原默认plain/balanced不调用新路径；未把辅助loss强加原8651。37项既有/扩展检查通过（12 Pure+25 Boundary），新核查证明提取边界不改自主输出、边界梯度能到hidden_head；barrier往返及默认兼容检查仍通过。8657为单独5090配对plain/closure各12更新，两个策略相同best482、fresh AdamW1e-5、种子20261103、病例及75%完整长窗计划（每组9次到2000ms+3次到1000ms），4个固定val每4更新，1小时上限。field_bounds默认None，无额外模型参数；仅改变是否加入记忆一致性loss。当前RUNNING，尚无方法胜出结论；不拿4090原8651与该5090作速度比较。源码/命令254:/data1/mhl/PDE 心脏代码2/archive/free_window_methods_20261103/session_003/，源包c9a4e2c641e249db39a9732f24af958472296d1d29fa4d6028f7e97ec3478fd3，sbatch dd02fe0805ef4a9bc6fcf72887cbe585c5bb6ca9616332d2d4ae59432d1aa941；保留原九组和8651，不自动取消或修改任何作业。
8655有界导数4val对照仍PENDING/Resources，8653的600train范围审计已成功；不在未完成时写预测改善。8651已到21更新，20更新的12val最大通道NRMSE14.4282%，未达10%且原前段护栏未过（best_update仍0），说明当前选模结果须结合前段条件解释；仅为中途结果，不替代最终60val/90test。L1仍未解决，goal保持active。
### 2026-11-03 22:20续：连续局部记忆、周期自重编码与主目标选模
前一goal回合归类progress：完成两例真/自身历史状态干预并取得新证据、实现并启动8657配对；本回合新增具体动力学/推理候选和真实权重核查，不把等待或整理当推进。
NODE-FREE-WINDOW-MEMORY-FORM-001：针对局部h推进与编码差别，新增两个可检验机制。其一为可选local_relaxation_ms：h'=(tanh(hidden_head(features))-h)/τ，固定τ=20/80/250ms候选；历史GRU给出[-1,1]内初态，连续方程在边界朝内，RK4实际轨迹/误差另验。它是固定时间常数的泄漏型记忆，参考LTC/CT-RNN原文的有界性动机，不是LTC输入依赖τ、fused solver或生物物理CRN门控变量复现；直接重解释原导数头为目标头会改变模型含义，零微调结果不能排除训练后架构潜力。None默认仍为原导数式，不增加权重/buffer，不改旧checkpoint配置数值路径。
其二为rollout_reencoded：固定500ms观测起点，每250或500ms按全局保存网格用已有真实观测+自身预测前缀重编码，优先仅替换局部h并保留V/Ca与推进H，对照每500ms同时替换h/H。不读取未来真值，更新时刻不取决于用户请求终点；当前实现用于2ms保存网格的自主rollout，不宣称已完成任意实数查询/持久化流式接口。现有Pure测试增加prefix独立于请求终点/第一次重编码前与原轨迹一致，以及泄漏动力学常目标解析解核查，未新增test文件。
8659已提交GPU5090、4CPU/40GB/30min，4固定分层val上比较原权重+3个周期自重编码+3个τ共7策略，trainable weights不变；报告1002–2000、末段、原前段、事件/波前与完整重载/短反向，耗时含I/O与CPU指标不作纯模型速度。source/project_source.tar.gz SHA256 883f9400ef61421550b0065a4a88bd6f6c0cf67d0ca59b3a9723bc06c8a3fedd；run.sbatch 83b0d15d756e66282ca844b245807e52b3b2663b07330cf8d3d9aabfd84f794d；driver 3b4c0f47eb0a25b6b4176f4e75dc798b7db370e3b0652907e164e696b6214bbd。证据254:/data1/mhl/PDE 心脏代码2/archive/free_window_methods_20261103/session_005/，目前PENDING/Priority，尚无预测结论。
选模对齐用户目标：研究者只明确1002–2000ms整段两场均<10%，前段相对≤+5%/F1≥−.02是此前我们设计的辅助护栏，不应替代主验收。active finetune_horizon.py新增独立target_best保存、最终60val/90test使用target_best并按两场10%判断；保留原guard best和前段指标作为辅助。原8651/8657冻结作业及其旧规则不改。当前改动已做源码AST与既有回归，新的完整GPU训练入口逻辑尚待下一次真实运行；不将旧作业声称成新规则。为避免原main护栏丢失较佳主指标，22:09左右在40更新验证期间只读复制plain_last到training/validation_checkpoints/plain_update_000040.pt，后经CPU8661确认头部long_horizon_updates=40、state/config恢复一致，SHA256 67db848b59c424248c512a9b6f909d680745704919d6b7fca15b0477ad89b978；没有改写运行中的checkpoint或作业。
8661 COMPLETED/0:0，22:17:54–22:18:06，2CPU/8GB/12s：14 Pure+27 Boundary共41检查通过（含新增两项），全部冻结Python源码AST通过，40更新真实权重恢复逐tensor一致。源码冻结254:/data1/mhl/PDE 心脏代码2/archive/free_window_methods_20261103/session_006/，源包e205adb8ff69d12dae4d7bbacb321bda671a4a61e16fd6563075e688d0b969d8。typecheck/lint未配置，无新GPU候选精度结论。
main固定12val的1002–2000 V/Ca病例平均NRMSE%、激活/下降F1：0更新33.471543/61.080651、.102059/.171137；20更新14.428201/13.259111、.173194/.190065；40更新10.810858/9.943391、.157952/.178170。原502–1000分别3.113471/2.806275→3.701986/3.669491→3.510886/3.239947%；40更新仍V未过10%，不能判达标，事件指标也须单列。分母150mV/1200nM，12例同病例、先每例全节点500帧RMSE再等权；不同于之前两例/4例，不跨队列混算。原runner按附加前段护栏仍best_update0，此值不能解释成原parent长窗误差更低。量化/进展图由Slurm8661生成，科学等级experimental、中途/单种子，未做60val或90test。
8657第4更新plain/closure的最大场NRMSE25.8225/25.8223%，差别极小；第8closure17.7045%，尚未12更新终态，不判优势。原8655仍等待4090资源，8651继续360更新；goal未解决，保持active。
### 2026-11-03 23:12续：配对结论、零微调记忆形式结果与60val队列
NODE-FREE-WINDOW-CLOSURE-001两组各12更新/每组9完整长窗+3短窗已完成，脚本EXIT_CODE=0、两组重载均通过；scontrol终态记录后已purged，不伪造终态截图。afterok:8657的CPU8663已实际运行并COMPLETED/0:0，22:29:54–22:29:56，支持父作业成功。固定4val、同parent best482/病例/终点/种子/FP32/RK4，1002–2000病例平均V/Ca NRMSE%(150mV/1200nM)：plain15.916041/15.716004，closure(.001)15.897800/15.733372。V仅改善.018241个百分点，Ca恶化.017368个百分点；激活F1 .160802→.160217、下降 .170291→.170029，均无明显收益。前段3.857236/4.367434→3.863794/4.376388%，两组辅助护栏均未过；不提升为方案胜出或生理正确。该负面/近零结果只限此系数、预算和4例，不排除更强监督或分段策略；本轮不重复相同配置。相对于早先pilot每组仅2次完整长窗，新plain每组9次，不能把覆盖增加带来的改善算作closure创新效果。
两组完整2000ms重载state/config逐值一致；plain repeat/reload max1.0133e-6/2.9504e-6、RMSE6.7805e-8/6.8108e-8，closure1.9073e-6/9.2387e-7、RMSE6.7782e-8/6.7674e-8。CPU8663检查病例/终点计划一致并汇总图表，源/直接证据session_003、007/。continuation_stage.tar.gz SHA256 ebcfe9531e1d30954a74c1fdafd1d96f594b359480d37674ff6229eee526df47，204文件哈希一致。此包含已完成003/006/007、005的源与当时状态，不把当时在跑005当作完整产物。

NODE-FREE-WINDOW-MEMORY-FORM-001：8659脚本成功EXIT_CODE=0、report.status=completed；41个既有/扩展检查通过（14 Pure+27 Boundary）。原权重4固定val，0新训练，全部策略只用0–500ms真实观测及自身预测，无oracle。1002–2000 V/Ca NRMSE%：original33.306220/58.998381；每500ms仅h重编码14.388255/11.619674；每250ms仅h17.083957/15.082036；每500ms h/H14.612391/11.666325；固定τ20ms29.809839/23.801773、80ms25.120713/20.042405、250ms23.807236/17.828258。所有策略仍未双场<10%。每500ms仅h的激活/下降F1 .177046/.215397（原.125370/.208226），前段保持3.301053/3.233151%；每250ms已改变前段，前段4.318791/3.901371%。固定τ直接替换后原前段约V19.8–24.1%/Ca15.3–19.2%，事件F1几近0，不采用其未微调权重；这不排除重新训练后的架构，因为旧导数头被重解释为目标头。三个τ短反向有限/完整重载均通过。耗时表是4例总I/O+模型+CPU指标，不能当纯模型时延。
8659实际终态已purged，保留日志和完整report，不补写未见的Slurm终态。CPU8666汇总成功的stdout EXIT_CODE=0、PNG/CSV/JSON完整，后下载scontrol也已purged。图表已目视核查：7策略全报、明确4val/0新训练、10%线，包含旧头语义改变注记。新memory_stage.tar.gz SHA256 07a0691c59233810dc94c11239e536111e66121d8996ea7268869b1a9ac7c921，131文件传输一致；含005/009完成证据及008启动前冻结材料。两次阶段包和最初completed_stage.tar.gz均保留，不覆盖原冻结证据。交付当前18文件（5PNG、9CSV、4纯量化JSON）在NeuralODE/results/long_horizon/free_window_methods_20261103/，对应服务器results/neural_ode_full500/free_window_methods_20261103/，无log/源码/权重/清单。

NODE-FREE-WINDOW-COMBINED-001已预注册并提交8665（23:01实时查询PENDING/Priority、调度预测11/4 00:45，非保证）。固定已验证40更新权重(67db848b59c424248c512a9b6f909d680745704919d6b7fca15b0477ad89b978)，在原12个val上同GPU比较原推进与每500ms仅h自重编码，按1002–2000两场均值较大者更小固定策略，再评全部60val，两场均<10%才一次90test。前段/末段/事件/波前单列，无未来真值回灌。原推进核对1000/1500/2000ms查询与保完整状态流式推进；若选自重编码，核对真实网格上请求不同终点的前缀一致性。沿用预定maxabs1e-3/RMSE1e-5归一化容差，失败保存而不硬判通过；该候选仅声明2ms保存网格，不宣称任意小数时间的周期自重编码接口已完成。GPU同步新增model_seconds计时，含历史/未来、排除I/O/评分/D2H；筛选已先运行，不声称冷启动benchmark。source008源包39aa94b203a366150bc58d58c304c7557fe30c7499ac912aeb74e01922608ca9，driver31422ca524ab772e10d8854b541a6c8107181e756e99666148d7e1ccde17d980，sbatch c4df9a6c486cc45dddd8ffe6af759d819b9957ed4fc27bfa232e289123fc3611；1张5090/4CPU/48GB/90min上限。仍无60val或新90test结果，L1未达成，goal active。

原8651的12val：40更新10.810858/9.943391%为目前已评时点中更佳主指标；60更新最大通道11.5224%、80更新11.6255%，并非单调改善，不能把训练更久当作已达标。当前88/360更新后仍运行，原九组及任何既有作业未取消、修改。8655有界导数对照仍PENDING/Resources，23:11调度预估11/4 00:20:52，实际另查。
快照核查CPU8668于23:08:55–23:08:56 COMPLETED/0:0：名义40头部确为40，SHA67db...；名义80确为80，SHA3824052366c6e6e4b21889a91b68984bb0f9badbf0865adec4ef2394dd4783b8；名义60文件实际61，SHA53b29b95bc003270df74c47318ccc1064cf8a10a6a1b165bebd54a910ebb2f11。最后一项是捕获晚一更新，不与60指标配对、不用于选模；008将该文件复制为中性名captured_near_update60.pt且另记实际头部。为后续验证时点留档新增只读CPU观察器8667（1CPU/4GB/10h），以完整字节读取后解析真实头部，再按真实计数每20更新保存，不依赖progress与checkpoint写入时序，不改原训练。作业当前PENDING/Priority，尚无自动捕获，不谎称已在监听；手工已保留并核实80。源和checks在254:/data1/mhl/PDE 心脏代码2/archive/long_horizon_20261103/train_10pct_002/observer_001/；源码watch.py72b72f95a69d9c9210c077db5e0d5a05e00e42620ca58b09e4126315ed36445a、sbatch7f79ab5a2334accd872dc8f991eaf8b33b0d42527b54beb86d89e1d7b7ffcc64。next：实时核查8665/8655和8651、保留更佳真实权重，等60val完整证据再决定90test与后续训练，不把小样本图或软件检查当作10%已解决。
### 2026-11-04 00:15：60val未达标、持续活动分层与目标对齐配对
NODE-FREE-WINDOW-COMBINED-001：8665实际report.status=completed，stdout FULL_VALIDATION V=10.959009% Ca=10.348602% pass=False、EXIT_CODE=0；查询时Slurm终态已purged，不补造COMPLETED截图。固定40更新权重SHA67db848b59c424248c512a9b6f909d680745704919d6b7fca15b0477ad89b978，原12val比较原推进10.810858/9.943391%与每500ms仅h自主重编码13.467145/10.944996%，选原推进，再评全部60val。原parent上的零训练重编码收益不迁移到此微调权重，因此不继续直接叠加。完整验证1002–2000ms病例均值V/Ca NRMSE10.959009/10.348602%，对应RMSE16.438513mV/124.183233nM，分母150mV/1200nM；每例500帧全部43573节点先RMSE，再60例等权。两场均未<10%，未新增90test，不声称目标完成。train监督与val选模均至2000、部署真输入仅0–500，未来真值只评分/训练loss。
60val后段激活/下降事件F1为.156931/.173535，首次激活漏检率.801246，说明近10%的场误差并不代表正确持续波传播；事件并列报告，不擅自替换用户仅整段NRMSE的验收条件。分层35例1500ms后仍有上穿−20mV者为V/Ca14.156154/13.083130%；其余25例6.483005/6.520263%，后者仍可能在更早时段活动，不能称完全静息。分层由真值诊断，不作为部署输入。
同步纯模型计时RTX5090、torch2.11.0+cu130，0–500历史编码+自主未来至2000，排除读盘/CPU评分/D2H，前序筛选已运行，非冷启动测速；60例均值15.102238s、中位15.098697、最小14.920792、最大15.344326。原查询/保留全部h/H流式推进的maxabs为1.78814e-6/2.56300e-6，RMSE1.11466e-7/1.14596e-7，均过预先设定1e-3/1e-5容差。直接证据session_008/{report.json,selected_val60.json,query_checks.json,slurm-8665.out,source/}；源包39aa94b203a366150bc58d58c304c7557fe30c7499ac912aeb74e01922608ca9不改。

NODE-FREE-WINDOW-PERSISTENCE-001：CPU8671于23:26:25–23:30:13完成，3:48，曾实时观察COMPLETED/0:0；本次下载时已purged，完整stdout EXIT_CODE=0与产物保留。只保持500ms最后V/Ca不变，60val同指标1002–2000为33.141095/27.823514%，12固定val33.516154/27.808334%，4固定pilot32.871623/27.119162%，事件F1均0。60val持续活动35例27.803149/23.042184%，其余25例40.614218/34.517376%。这说明40更新模型相对于常值预测已有收益，但不能证明新机制、全时间精度或患者能力。证据session_010/，CPU8674从真实逐例指标复核聚合与计时均值一致并输出60val对照图、逐例CSV和量化JSON；stdout EXIT_CODE=0，终态已purged。图例遮挡数值的排版修订单独由8677执行，原图/源保留在冻结包，沿用交付路径。
完成结果阶段包completion_validation_stage.tar.gz SHA256 6c2b880a56c0d143acb7166fc15d9f4ac31660b314c2d234f25456574b6ea452；首次汇总包validation_summary_stage.tar.gz SHA27861361e27c5791f35e43bc7fd703b0b3175c7b0cd71718691623483e09d175。前者含008/010完成材料及012提交记录，排除已单独冻结的权重；后者含011首次完成结果和源码，旧包保留不覆盖。

NODE-FREE-WINDOW-OBJECTIVE-001：独立8673已提交，当前PENDING/Priority（00:10调度估计11:49，仅估计）。同40更新权重分别fresh AdamW5e-6，plain原综合损失 vs late_nrmse；每组16更新，其中12完整2000+4短1000，seed20261104，history_noise=0，两组病例/终点/节点采样相同。完整更新新损失为所有节点1002–2000ms的每例每通道归一化RMSE后均值，加0.1*原综合损失；短更新沿用原损失。loss在两通道取均值，选模仍取通道病例均值较大者；不把平均loss误写成最大通道。完整未来梯度/自主预测保留，非teacher forcing。相对于旧360更新另改变学习率、优化器重置、noise、种子，因而仅此新配对内部可归因目标差异，不把跨实验差异全算新损失。
固定原12val每8更新选target_best（包括起点），从两组各自最优中选max(V,Ca)较小者，再评60val；两场均<10%才仅选定权重一次90test。前段5%护栏是辅助报告，不参与主目标选模；原8651旧冻结runner未改。阶段/父级/累计long_horizon_updates分开保存，40+16是累计56次微调更新，不是56轮。运行上限2h30、1任意GPU/4CPU/48GB RAM；原九组及其他已排作业未取消/修改。不沿用已撤回的50轮预算。代码models/long_horizon.py:late_nrmse_loss与scripts/finetune_horizon.py，新检查追加到既有tests/test_pure_ode.py，无新test文件。冻结源session_012/source/project_source.tar.gz SHA30a122b2aec286d700f29df741bb36988841978acdafa7f522c8dd5498279b5a，driver5079a221ddb6b652e547fb82f62f36a3789c7385c734b24161d4dfded2bb63a6，sbatch63676949a0e40a3b94cbf5e2ccd7a060576cff09da3f8e9d672c5e46bb03466c，方案preregister.json在结果前冻结。新增CPU8676检查中，不能预称新训练已通过或已改善。
原8651已137/360更新，100/120验证最大通道11.3049/11.5896%，更久非单调；原12val40仍更佳。CPU8676实际头部检查确认100/120分别为100/120，SHA019b29ad3640c6a938048821c7cc88e29860632bb7b5a8df0c2704c38c792bf4和35adb32256f6bb49d58f108971ce59cb6a661d745d5599a73e7b3ccf1d493fa3。原名义60实际61依旧不与60指标配对。8667观察器尚排队，8655也排队。所有上述结果等级experimental、单种子/既有合成val开发结果；本轮归类progress：完成全部60val候选核验并暴露负面结果、执行persistence及分层诊断、实现新的配对目标并启动授权队列。L1仍未解，goal active，不能因接近10%标complete。下一步核实CPU新检查、收取8673实际训练与完整验证，再按验证门限核验90test；若持续活动仍差，重点研究相位/重复事件，而不是只追加相同训练。

2026-11-04 00:18补充核验：CPU8676脚本成功EXIT_CODE=0，15 Pure+28 Boundary共43项全部通过；22份冻结Python源码/driver AST通过，16训练病例唯一、12完整长窗、12固定验证病例已核实，40/100/120真实checkpoint头部与SHA如上。其Slurm终态查询时已purged，保留完整日志/产物，不把trap中的RUNNING记录当COMPLETED。8677绘图修订成功EXIT_CODE=0，目视核查图例移到图上方、全部柱值可见、10%线与分层说明完整；原图在首次汇总包中保留，修订沿用原交付路径。展示目录当前26文件（6PNG+14CSV+6量化JSON），26/26均有完全相同SHA的archive量化副本，未放入日志/权重/源码。首次汇总包58文件哈希一致；新metric_alignment_stage_001.tar.gz SHAd8c15d814e1decd3b79710217b4449ea604016bbcf998fbce16fcde52cbf75e4，55个文件传输哈希一致，包含012提交/CPU预检查和011绘图修订；原包均未覆盖。新训练8673仍PENDING/Priority，CPU检查通过不能替代实际GPU微调结论。现有未配置typecheck/lint，Git差异空白检查通过。active脚本后续仅修正test-on-pass的过时help文案，冻结运行源码30a122...不变。

### 2026-11-04 00:26：局部记忆区间导数约束（新机制诊断，待预测结果）
上一goal回合归类progress/enabling-result：全60val确认未过10%、原12val仅h重编码在40微调权重变差、persistence和持续活动分层给出具体失效位置；已实际执行并归档，不属于纯等待或状态复述。本回合实时核查：8651继续RUNNING，已143/360，140时最大场NRMSE11.4040%，仍不优于40；8673/8655/8667仍PENDING，非终止。节点Slurm报告4×4090和4×5090；不在登录节点运行nvidia-smi或项目代码、不修改/取消原作业。
NODE-FREE-WINDOW-LOCAL-BOUND-001：GRU的零初值、sigmoid更新门与tanh候选使每个编码h分量在[-1,1]内；直接学习有界dh/dt并不让积分态h有界。先前两例原parent在1000ms的h最大约3.4，与编码坐标范围不同，但该差异不是h漂移导致误差的因果证明。新分支仅对局部h导数施加box条件：f_hat=clip(f_theta,-k*(h+1),k*(1-h))，k=1和.1/ms；原导数可行时保持，未来仍连续联合推进V/Ca/h/H，不重编码、不喂真值、不裁剪场。属于既有稳定性/CBF方法族的另一控制对象，非新全球方法族，不宣称完整物理模型或完整复现论文。
连续方程的比较论证：w_plus=1-h满足w_plus'≥-k*w_plus，w_minus=h+1满足同式；若初值非负，w(t)≥exp(-kt)w(0)≥0。此为分量区间的直接推导，不能自动转移成RK4离散不变性或预测精度保证；真实轨迹单列h越界比例。h为学习表示、非CRN真实门控；已训练ODE可能有用地使用编码区间外坐标，强行限制可能损害前段或长窗，需保留原权重对照。来源：Xiao et al. ICML2023《On the Forward Invariance of Neural ODEs》https://proceedings.mlr.press/v202/xiao23d/xiao23d.pdf ，本次重读前两页定义与Theorem2.6；项目实现是简单分量导数投影，论文对参数/输入的高阶CBF/QP并未复现，不能移植全部定理前提或实验结论。
实现models/pure_ode.py可选local_state_bound/local_barrier_rate，默认None、旧config/state格式与数值路径保留，无新raise/输入校验；现有tests/test_pure_ode.py追加一项有界常导数解析解、区间外向内导数与checkpoint续推一致性，Boundary继承同测，无新test文件。独立归档session_013/，parent为best482（5dad5b13...）及真实40更新（67db848b...），各比原推进/k1/k.1，0新增训练，同4固定val(b021/s04,s09,s29,b020/s22)，0–500唯一真历史，1002–2000全节点500帧每例RMSE/150mV或1200nM再等权，早窗/事件/推理时长/h在500/1000/1500/2000ms的RMS、absmax和越界比例全部报告。4val诊断不能声称60val/90test达标，尚未使用新test。
8679已实际RUNNING：00:25:25开始，1张5090/1CPU/12GB主存/30min上限；16 Pure+29 Boundary共45项在作业内通过。冻结源包e45a0579356ab1809d47835cbde1cf8b23ddd21f4f4c878aa4099fdd4551ee0d，driver9d881af23d2dacb468c971ab3fc35e7353ea6aa49a408584c0db3830aa89dca9，sbatchc7479cb1983237dd4e882e650a9e463a7d5a56bbd49d91a99faf147301556dfe，preregister与完整命令/种子在session_013/。只证明实现可运行，预测尚未完。原8673仍是冻结30a源的目标对齐训练，不受新可选分支影响。goal active，目标仍两场整段病例均值均<10%并核验90test；不能以记忆有界代替目标。

### 2026-11-04 00:45：局部h约束结果与短作业训练分解
NODE-FREE-WINDOW-LOCAL-BOUND-001已经完成：8679 stdout EXIT_CODE=0、report.status=completed，后继afterok:8679的CPU8681汇总成功EXIT_CODE=0；两者查询时终态已purged，保留完整日志和直接产物，不补造终态。45项检查通过；4个有约束配置的短反向均有限、完整750帧重复/重载一致性均通过。源e45a0579...冻结不改。模型0新训练，原best482与已验证40更新各在同4val(b021/s04,s09,s29,b020/s22)比较三策略；1002–2000全部43573节点与500帧逐例RMSE/150mV或1200nM后四例等权。
原best482：原推进V/Ca33.306220/58.998381%，k1局部h约束19.448690/15.700136%，k.1为19.179753/16.820665%。原早窗3.301053/3.233151%，约束后6.595339/6.815704%和9.058263/11.276768%；后段激活F1 .125370→.139267/.010384，下降 .208226→.150057/.011929。限制漂移降低原parent大幅后段场偏差，但损害前段、无双场10%。
40更新权重：原推进12.086957/11.021956%，k1为17.787218/14.984089%，k.1为18.139820/15.914332%；原早窗3.674575/3.571140%，约束后6.563473/6.688591%及8.846073/10.798160%；激活F1 .192685→.143504/.002755，下降 .216911→.155521/.003386。故本次两个零微调box设置不叠加到当前微调候选，不再重复这两个直接替换；不能由此排除重新训练后的有界架构。h范围被限制而精度变差，说明控制编码范围本身不足以解决当前自由窗口目标；学习记忆是坐标，不把[-1,1]包装为生理门控定律。
完整证据session_013/，CPU8681图/量化session_015/；31个展示文件（8PNG+16CSV+7量化JSON）在NeuralODE/results/long_horizon/free_window_methods_20261103/。新2PNG已目视核查：六组全报、4val/0更新/10%线明确、共享图例、锚点图明确非连续数值保证。local_bound_stage_001.tar.gz SHA805910941d569c4ba8c54bd473aa8b5f3fff885e806874516ea4f7c64ca734a7，96文件传输哈希一致；包含013完整结果/权重/源、015完整汇总、014待调度静态材料。

NODE-FREE-WINDOW-OBJECTIVE-001资源复现及分解：原8673仍等待，计划12:36等时间属动态估计。新8680与原冻结30a122b2...相同源码/父权重/病例/seed/16更新/每8验证，只改1CPU/12GB主存/显式5090、2h30，仍PENDING（00:36估计15:06）。不是新方法或小预算替代，若之后运行，将所有复现结果一并报告，不按test选择资源配置。不更改/取消任何已有作业。
观察到半小时1CPU/12GB的5090诊断8679实际能启动，而2h30申请仍等待，不能据此断言是哪条Slurm资源规则或CPU线程造成；因此将同一配对协议拆成独立30min进程，保持每策略16更新、12完整长窗+4短窗、fresh AdamW5e-6/noise0/seed20261104/固定12val每8更新/包含父权重target_best，优化器仅每策略开始重置一次。新session_016/冻结沿用30a源，不包含h box实验。8682原loss训练、8683 late_nrmse训练；8684 afterok:8682:8683选择两组target_best中max(V,Ca)较小者并验证全部60val。8682已于00:40:55实际RUNNING；8683等待Priority，8684等待Dependency。两组源/案例计划/父SHA在验证driver实际核对；前段护栏仅辅助，不能阻碍主目标保存。原360训练8651已162/360，160时最大通道11.1246%，依然未优于40。
8684对选定权重核对完整rollout、1000/1500/2000ms直接query、保留全部h/H流式推进，并新增1000.5/1500.25/1999.5ms独立查询与同请求列表的数值一致性；沿用maxabs1e-3/RMSE1e-5归一化容差。通过软件核对后评60val，双场整段均值<10%才由后续提交同一固定权重的三个不重叠30case test分片（batch022/023/024），GPU各30min，CPU严格验证90case唯一/全集/同权重并使用原aggregate汇总。test不能用于挑选策略、checkpoint或复现配置；各分片的10%不是全90验收门槛，最终只按90例整段病例均值分别判V/Ca。现尚无新test作业，不能把分片方案当90例已验证。source/evaluate.py、aggregate_test.py与对应sbatch已具体实现；CPU8685正在核对AST/脚本语法/冻结源SHA/12固定病例；实际训练、query和后续整体验证仍待结果。
strategy_review：当前最接近目标的证据仍是40更新全部60val10.959009/10.348602%，尚非达标；单纯更长原损失训练、零训练重编码、固定τ换头、局部box均无当前双场<10%证据。closure .001短配对无明显收益。继续直接目标对齐的理由是有已实现的、改变目标函数且配对控制的实验正在跑，能直接判断综合loss与验收指标的取舍；这轮不继续调同样两个box/τ超参。若直接目标对齐仍不能改善持续活动病例，下一路线优先为多起点训练与完整自主rollout联合、训练时使用自身预测的记忆重编码/观测器，或有已知扩散项的局部反应新表示；这些改变训练分布/表示而非直接改旧头语义，现均planned，不宣称已实现或物理约束已验证。继续完整0–500真观测和原10%目标，不弱化为4val、无事件病例或未验证连续窗口；goal active。本回合归类experimental-signal/enabling-result：新受控诊断负面结果改变采纳决定，完整训练协议拆分后实际取得资源；不存在纯计划替代进展。

2026-11-04 00:55阶段补充：8685脚本EXIT_CODE=0，23 Python AST、3 Bash语法、30a冻结源SHA及12固定验证病例核对通过；8682内旧冻结15 Pure+28 Boundary共43项通过，初始化全网格query/完整h/H续推checks通过。parent40的独立12val重算10.810858/9.943391%，纯模型均时14.781501s；本次CUBLAS_WORKSPACE_CONFIG=:4096:8且1CPU，不能把前一诊断7.1s与这里14.8s的差异归因于CPU线程，环境与执行循环差异尚未受控比较。实际训练第1短窗24.45s，前4个完整长窗71.86/70.41/70.60/75.29s，未观察到本次资源申请改变带来的训练单步加速；拆分的实际收益为获得了短时资源。当前5/16，只报已发生的更新，尚无新验证精度。
短申请30min包括初始化、12val基线、8/16时验证及末尾重复验证/重载；按目前实测长窗70–75s，末尾核验可能超过申请时限。不得修改/取消已提交8682/8683/8684；后续先实时查看真实终态及checkpoint的long_horizon_updates。若训练已完整16、仅末尾评估被限时截断，应从同一已保存权重补齐验证/重载与选模，保留原失败日志，不能无谓重新训练或把不全更新冒称16；若真正未完成16，再按实际缺口和已存优化器/训练计划处理。观察/SSH超时不等于训练终止，必须重查live句柄，不因观察超时重启。8684 afterok依赖只有父作业成功才运行，终态非成功时需另建恢复核验作业，不改旧依赖。该风险是实测时间引出的待核查项，当前8682仍RUNNING，不能提前宣布超时失败。
新静态与初始运行证据split_objective_stage_001.tar.gz SHA748e062efb1a908b15c5b46354f9427a9b1303008079444fabccf35f09ef1bc4，59文件哈希一致；source/core/preregister/提交/CPU预检查与monitor_001初始运行快照齐备，不把快照当完成实验。当前31展示文件均与archive量化副本SHA一致，目录仅PNG/CSV/量化JSON。后续完整结果另分阶段冻结，不覆盖原包。goal active；目前完整60val仍10.959009/10.348602%，没有新增90test结果。

### 2026-11-04 03:00：NODE-FREE-WINDOW-OBJECTIVE-002 / QUERY-002 / INIT-CONTEXT-001
对象与主指标：既有Pure区域H的40更新父权重（67db848b...），只以0–500ms真观测自主预测至2000；1002–2000ms每例500帧×43573节点RMSE分别除150mV/1200nM，病例等权；允许train监督/val选模至2000，非未监督时间外推。完整60val仍V10.959009/Ca10.348602%，目标未解决，无新长窗90test。
OBJECTIVE-002：原loss与late_nrmse+0.1原loss，同seed20261104、同16唯一训练病例12长+4短、fresh AdamW5e-6/noise0、固定12val每8更新，均选含父权重的max(V,Ca)最小点。plain16为11.3525605/10.6152643%，late16为11.2567390/10.5424912%，均不优于父40的10.810858/9.943391%，target_best新增更新0。仅限本配对/预算，未排除一切目标对齐训练。8682训练16后评估TIMEOUT，日志EXIT0不能覆盖Slurm超时；8687补齐评估0新更新，CPU8686已证同AdamW序列化续训逐值一致。8683启动旧逐元素断言失败0训练；8688因此缺checkpoint失败0训练；8693新入口重用基线、同源码30a/步进helper完成16更新，完整保存/重载通过。原排队资源复现8673和8680后来也在旧断言失败0训练，绝非完成的重复精度结果，全部失败日志保留。8694在小数查询一致性失败，尚未开始60val；其afterok test作业8699/8700/8701未运行，CPU8698只是玩具gate证明失败val分支不读test，不算90测试。直接证据session_016、017、018/；原helper SHA508f06dd...、core30a122b2...；等级experimental，prediction只限12val。
QUERY-002：两个独立软件问题分别修复。20版启动核验使用早已声明maxabs1e-3/RMS1e-5双阈值，未放宽预测验收。CPU8696 47检查通过，GPU8697在原失败b021/s04重复3次，旧逐元素assert两次失败而全轨迹两阈值均通过（CUDA图归约微差）；core90d0aefe6e131da13998fad668ae73f57d9b92ae024b86b00cd3161887693cf8。22版将RK4/Heun小数时刻输出从固定内部网格左端临时求值，避免查询点改变后续积分分区；CPU8704 49检查、GPU8705 b020/s00及b021/s04真实网格通过。前者旧小数RMS4.927615e-5→1.117359e-7，后者1.319058e-4→1.898481e-7，maxabs也均≤1e-3；旧/新常规2ms、整网格续推均符合双阈值。该差异相对同模型输出，不是真值NRMSE，不改变60val未达标结论。PECE原限制未改，单独advance非网格续推未实现全局相位缓存。core5e155a1529255c96e817a88778f18ad6b2aa082d53a2f392a27c995be9c042bd；证据session_020/022/，等级experimental/code/numerics，非独立认证。
INIT-CONTEXT-001：生成器初态来自单细胞相位表，NPZ full_init[30,915033]保留21变量0ms。CPU8695仅以训练batch000/s00拟合52个float16 V0/Ca0键，无碰撞；训练batch019全部30例1307190节点推断的21初始变量逐值100%一致，所有变量误差0。没有val/test拟合、没有未来帧，结论仅0ms有限模板初态；不据此证明y500可观测或一般S1成立。训练字典和报告session_019/，生成器源码SHA7aadd8180689a12029937f5630ae5de981c14bbc8d1ead149faf4b6258f84999。三份纯量化已交付initial_state_lookup_{summary.json,cases.csv,variables.csv}，展示共34文件。
新私有InitialConditionODE把19个初始隐变量固定保留在节点状态，导数0；零初始化19→64投影经0.25*tanh加入局部条件。ionic用上述仅训练字典从V0/Ca0推断，encoded对照用原h500前19维stop-gradient摘要；真实输入预算均≤500，但ionic用额外初态训练标签，此优势必须披露。原V/Ca/h/H继续联合自主ODE，既不是当前21态的重建，也不是全CRN残差。CPU8703小网格两模式零权重等价/常量上下文/梯度/保存重载通过。CPU8708扫描600train为303晚期活动、297无晚期激活，seed20261106预定16唯一病例，12长窗为6+6，4短窗。GPU8709真实活动病例b008/s20：两组90496总参数、14082可训练（只field/hidden heads与投影），零适配器全750帧一致，梯度有限且投影梯度非零，冻结骨干逐值不变，完整保存重载通过；ionic65.274826s、encoded65.138545s，峰14.069337GB，对照全89280参数72.109752s/13.310284GB。仅单例1更新预检，不据此声明训练总体加速或预测改善。预检pt继承父计数字段40，实际另做1步，外层报告明确；这些pt不得作正式训练父权重，后加metadata说明保留原件。正式训练必须从原67db40+零投影开始。证据session_021/023，class SHA e28430ea47a2c3a396cdf68454f763d2b5d6eaeba3d2cf14a082cda1f7f7a016，core22；当前正式16配对未提交。等级experimental/enabling-result，prediction not-assessed。
原8651不改，observer_002捕获实际240权重SHA cae9ac1b8979a1fb27a7087e6c5051ebba3181ef7416c9ceb5f6a92c1178d809，经CPU8707核实12val11.0569179/9.6139953%，max通道未优于40；8706曾过早读未生成JSON失败，保留失败并在文件实际完成后独立重核。8655有界导数4val完成，两个barrier率V约30.68/Ca44.73%，不采用。既有作业/源码/权重与用户修改保留。
strategy_review：直接损失与更长原训练仍无主指标通过，零微调box/τ不继续同参重复。新初态字典给出此前未用的可部署输入条件，初始静态记忆是有具体新数据依据的表示改变；用等参数encoded控制检验是否优于普通摘要，并保留原父0步基线。预检只解决可执行性，下一步正式分块16更新两组、保留AdamW后固定12val选模→60val→通过才90test；无90证据前不宣告达标。本回合progress=enabling-result（初态可提取和记忆实现）+已验证软件修复+12val负面配对，不把文档整理算科学进展。goal active。

11/4 03:03执行补充：初始条件记忆正式配对session_024已提交。CPU8710退出0，28AST/3Bash/源与父SHA/16唯一计划/12val核对通过；两模式双参数组AdamW两步连续与1步序列化续训后1步的模型/优化器逐值一致，冻结骨干不变。正式父67db40，core22，class21，helper17；8714 ionic8已RUNNING，8715 afterok续至16；8716 encoded8/8717 encoded16等待；8718选定一组target_best做全部60val+query核验；8719/8720/8721为通过60val双10%才读test的30case分片，8722同权重90汇总。尚无正式context精度，不把提交当结果。每组两20min分块，全未来反向，种子20261106，6活动+6其他长窗/4短窗，固定12val每8更新，保留原40父作为0新增更新候选。
完成证据新冻结initial_context_query_stage_001.tar.gz，SHA a71e28b23740cf3f34a4cb6f2e10637ef8652c25c130df91ef144463f00a5aa3，304文件本地逐项SHA全一致；包含018完成/失败、020/021/022/023完整代码与检查、原8673/8680启动失败/8655结果补充、observer_002实际240头部与配对验证。023预检计数addendum明确原pt继承40但实际1新增步，不改原权重/计数，正式024另从原40零投影开始。旧冻结包不覆盖。展示仍34件（8PNG/18CSV/8JSON）。goal active。

11/4 03:07正式训练冻结补充：initial_context_training_stage_001.tar.gz SHA7c8c7048767c485440c17a29978a2d73faa1fd6b0322b3a3d4bcdb73662c2073，含024静态源码/父权重/仅train拟合字典/验证基线与病例/预注册/CPU8710完整核查/所有提交元数据/monitor001当时快照，不含正式训练完成结论或当前权重。逐项本地校验全一致，实际文件数见checksums。8714现场已6/16，8716仍Resources；主8651新12val u280 max10.831945%，仍未优于保留40的10.810858%，没有全60新精度。goal active；继续等实测8/16验证及固定60，不按训练loss判断达标。

### 2026-11-04 03:22：固定90例审计与训练轨迹类比路线
前一goal turn分类progress：已取得真实初态记忆预检/CPU续训验证、冻结源并实际启动8714。本回合取得第8步验证11.2428714/10.1521557%，不优于原父40的10.810858/9.943391%，仍保留0新更新候选；8714日志EXIT0/重载与冻结骨干检查passed，8715续训实际RUNNING已13/16，encoded尚等待。仅8步/12val，不能提前排除整个初始条件表示。
NODE-FREE-WINDOW-FIXED90-001：研究者目标是固定90test整段病例均值，两场分别<10%；此前助手加的“60val也先<10才test”不是用户要求。为补齐真正的基准测量，新session_025独立审计固定40微调权重67db848b...，不修改或取消任何既有gated作业；原024及其test门槛保持原样。本次权重在任何新长窗test结果前冻结，CPU8736核对截至u280的12val历史，40是max(V,Ca)最低；23AST/2Bash/core22与父SHA/实际头部40均过。8737/8738/8739为4090三个30test分片，8740全90汇总，不以分片是否10%决定是否纳入。所有90均报告，同90persistence、事件/最差病例、纯模型同步时间/排除IO与CPU评分均预注册。0新训练、0真值反馈、0额外clamp，选择不读test；仍声明历史test开发暴露，不称盲测。GPU分片将计算各自NPZ SHA，shard0在val病例额外重载/整网格续推/小数query核查。此时各分片PENDING，动态预计03:42/04:12/04:42非保证，尚无新90结果。training_updates40是微调步，预训练best482为96600步，counter_note另明示，避免误当从零40步模型。
NODE-FREE-WINDOW-ANALOG-001：新机制依据为已核实的有限52初态模板，检验数据流形/检索参考而不重复相同原loss或box参数。session026预注册四策略initial/history×k1/k3，训练600例catalog。initial为全43573节点V0/Ca0；history为1024固定节点、26帧0/20/...500ms，固定150mV/0.0012mM归一化，无val/test拟合尺度。用输入特征平均平方距离选训练近邻，Gaussian权重在k内归一，复制/加权该训练病例502–2000未来；任何验证未来不进入邻居或权重，训练未来是许可监督。仅12固定val按max通道选；不优于父40则不推广，优于才另做全60val。CPU8741已提交30min且目前PENDING，source在session026，尚无结果。它是训练轨迹类比直接预测基准，不是原NeuralODE微调、21维物理残差或2000ms外自主预测；大型训练轨迹目录的存储/IO代价必须报告。CPU时间含排名+未来catalog读取、不含观测特征提取/评分，不能直接与GPU纯模型时延比倍率。
web-source：Zhao/Giannakis “Analog Forecasting with Dynamics-Adapted Kernels”, arXiv1412.3831v3，https://arxiv.org/pdf/1412.3831 。读摘要、正文2.2/2.3：最近类比及Gaussian归一加权未来公式(2.10)/(2.12)。本实现是四种简单截断近邻对照，不复现Nyström/Laplacian pyramids/完整动态核。原文长期遍历序列/不变测度假设不直接覆盖本600独立有限初相位病例，不迁移其收敛保证或性能；只借算法结构，无新颖性声明。实验卡假设/协议/停止条件已先冻结。
当前最强完整60val仍10.959009/10.348602%，目标未解决，goal active。本回合主进展是初态记忆第8步真实负面信号及纠正目标审计流程，新增比较源代码已实物化/提交；未把等待/文档更新当科学结果。

### 2026-11-04 03:37：初态记忆一组完成、90例审计实际运行
INIT-CONTEXT-001正式ionic组已完成16新增更新，8714/8715各8，第二段保留AdamW；两段日志EXIT0，state/config保存重载、双阈值归一化一致性、冻结骨干逐值不变均通过。第8步12val V11.2428714/Ca10.1521557%，第16步V11.1309455/Ca10.0593734%（RMSE16.696418mV/120.712486nM）；均未优于同12例父40的10.810858/9.943391%，target_best为0新增/累计40。这排除本16步/冻结骨干/两头+静态19维投影设置的收益，不能排除更长或其他初态结构。16步激活/下降F1 .155412/.175606、首次漏检.808068，未解波前问题。encoded组8716已实际RUNNING并训练完前8步正在12val，8717续至16尚待；配对结论必须等其结果，不能按ionic一组裁定额外标签因果。
FIXED90-001的8737、8738已03:27左右实际RUNNING，03:36日志分别到batch022/s15及batch023/s18；8739仍Resources，8740汇总依赖等待。当前没有90均值，不能汇总部分病例冒充总体。固定微调40/原预训练96600，所有90均纳入、无test换权重/策略；当前test结果不会进入已预注册026检索设置。CPU8736确认选模截至280最佳40；之后原8651 u300最大通道11.327964%，亦未超过40，原作业不改。
SOURCE序列化修复：检查原025聚合发现单例CSV错误读取first_miss_rate，而raw window只保存first_missed_nodes/first_true_nodes，组聚合原本正确。保留排队8740及其冻结源码，新增session027/source/aggregate_fixed_v2.py只从计数计算单例比值（无真实事件则None），不改模型/预测/NRMSE。CPU8742退出0，23AST及既有实际60val×5窗共300行全部序列化核验通过；同时实际train000的026初态/稀疏历史特征与规范化观测逐位一致，最大输入帧250=500ms，训练自近邻排名正确。未读test、未伪造test结果。新8743依赖8737/8738/8739及8742，完成后替代025汇总交付；旧8740可能在该字段处失败，尚未运行，不提前写终态，也不改/取消作业。
026 CPU8741仍PENDING，没有类比预测结果。大程序30min申请，输入校验由独立短作业8742先核实；所有项目执行均Slurm，无本地或登录节点Python运行。
冻结baseline_retrieval_stage_001.tar.gz SHA a95d9eb269b467f6a9b2133b676716658ab96d95f09f02e677faac9a685415d1，117文件逐项哈希一致：025/026/027静态源/预注册/基准父权重/选模历史/提交和当时快照，不能当完成结果。冻结context_ionic_completed_stage_001.tar.gz SHA28db98f0f29f9c26727f4a0b29df63127010cbd495d61906bb5f2dc48b67612f，88文件逐项一致：只包含ionic16完整与8742真实检查/完整相应冻结源，scope明确encoded、90test和类比未完成。旧包不覆盖，展示仍34件。当前最强完整60val10.959009/10.348602%，目标未实现，goal active。
本turn progress=experimental-signal（静态初态19维短适配未改善）+enabling-result（真实300行汇总及特征信息边界核验）+实际启动固定90测量；等待只针对已确认live的8737/8738/8716，非失联即重启，未碰既有作业。

### 2026-11-04 04:05：L1固定90例首次达到用户均值目标（审计/交付进行中）
NODE-LONG-HORIZON-TEST90-001 candidate：已按验证历史固定的原区域记忆Pure模型，预训练best482/96600步后新增40完整长窗适配，checkpoint67db848b59c424248c512a9b6f909d680745704919d6b7fca15b0477ad89b978。原观察0–500ms；train监督可至2000ms、val选模至2000ms；test只用0–500ms真观测，自主到2000ms。1002–2000ms每病例500帧×43573节点RMSE/150mV或1200nM后90例等权，完整90test V9.6106227819% / Ca8.9504695997%，物理14.41593417mV /107.40564030nM，严格双<10%。这满足研究者明确的整段平均线，不表示逐时刻/每例/活动事件均过线；不称未经监督时间外推、患者验证或2000ms外泛化。
三个分片8737/8738/8739均日志EXIT0、完整30预测+persistence及report.status=completed；各自V/Ca9.235335/8.871083%、9.520417/8.770073%、10.076116/9.210253%。第三片V>10仍按预注册纳入，全90正是目标；不能按分片筛选。原8740确因预先识别的raw单例first_miss_rate字段失败（需保留原失败日志）；新8743用已由8742实际300行核对的v2成功EXIT0，核对全集/无重/同权重/软件checks后汇总。直接证据session025/test与quantitative、session027/aggregate-8743.out，原源码不改。全90均值不是12/60val值：同权重全部60val仍10.959009/10.348602%，固定12val10.810858/9.943391%。测试历史已暴露，模型本次选择在新长窗test前冻结；选模未使用这90结果。
全90晚期persistence34.546532/29.040272%，激活/下降F1均0；模型激活F1 .171523322、下降 .181020738，首次漏检 .774853791，匹配首次时间MAE22.407387ms。仍漏掉多数晚期激活，不能由场均值达标宣称恢复正确电活动。43例在1500ms后有新上冲、另47不等于1000ms起全静息。最坏V b024/s18=20.353233%，最坏Ca b022/s06=16.355681%，再次强调非每例10%。同90例RTX4090同步纯模型0–500编码+自主至2000平均14.73183672s，中位14.67800860、范围14.43406772–15.50802873s，排除IO/评分/D2H；无统一重复预热基准（shard0先做软件核查），只是本次90例时延，不做跨作业加速因果比较。
正式可复用自由窗口入口已新增NeuralODE/scripts/forecast_window.py及slurm/forecast_window.sbatch：固定0–500输入，接受绝对起止或--times-ms，允许小数/无序/重复，先按唯一时刻积分再还原请求顺序；从500ms共同起点保留完整u/h/H，不在1000处重置。默认NPZ只有预测，--include-truth在预测完成后才读真值并线性插值保存2ms帧；不把插值真值当连续物理解。运行输出默认archive/free_window_predictions，结果目录不放NPZ/源。CPU8746全部55项（21Pure+34Boundary）、22AST/2Bash通过，无新增test文件。GPU8747实际val b020/s00经官方Slurm wrapper查询[2000,1000.5,1000,1500.25,2000]，重复位预测逐位相同、默认无truth，物理单位往返后整点对750帧rollout max2.54e-6/RMS1.25e-7，小数对独立查询max9.83e-7/RMS6.87e-8，均原定max1e-3/RMS1e-5通过。单例查询14.570896s不是90均时。源码/完整核查session029/，不修改先前冻结源/作业。
其他研究结果：026 CPU8741完成4策略12val，固定history_k3 V7.756213/Ca7.678781%，激活/下降F1 .670838/.697632，大幅高于NN但仅12val且需要训练轨迹存储/IO；无test检索或选模。新030/8748已固定该策略做全部60val、原12重叠一致性核查，正在运行，未得全60结论，不能替换原NN测试结果或称原NeuralODE已达7.7%。024 encoded16已完成，12val最大通道10.586014%，略优于原40；ionic16未改善。8718选encoded16全60val正在运行，原test过线gate仍按原代码，未修改或取消。
连续GRU候选028私有类已实现h'=(GRU(obs(u,2du),h)-h)/2ms，原同态u'/H'保持且原历史初始化不变；无新参数，旧hidden_head保留但未来导数不再使用。CPU8744 23AST、none/multi小例初始化/瞬时u和H导数一致、边界向内、未来GRU梯度、保存重载通过。15min GPU8745四固定val/原与40两父权重对照PENDING，尚无精度，不把结构有界当准确。参考GRU-ODE-Bayes正文2.1/2.2而非Bayes/随机模型复现，PyTorchreset结构/2ms/GNN输入差别已声明。
本turn progress=candidate-solution（L1固定90指标达标，需claim-audit）；依赖40权重/core22/025输出冻结，下一步独立CPU由每帧NRMSE重建每病例整窗再均值、核对CSV与90覆盖/时间/哈希，并下载/目视核对两张汇总图和冻结完成包。单训练种子、旧test开发暴露及事件低准确度仍在，证据不升级human/agent-verified。goal保持active直至交付与核查完整，不以当前日志一行立即宣告全部完成。

### 2026-11-04 04:45：L1两条方法完成固定90评估与审计，准备最终冻结交付
NODE-LONG-HORIZON-TEST90-001：原区域Pure ODE40次适配的完整90 V9.6106228/Ca8.9504696%（14.415934mV/107.405640nM），达用户整段均值<10%。8749同会话独立统计公式从各帧空间NRMSE按物理时间掩码重建5个窗、所有90病例及CSV/事件F1/推理时间一致；三个test NPZ重新SHA均与GPU评估一致，core022/025/029相同SHA77c9975bd258c370cd03fc855db0a6b86ca9f4521f8f1a5027911ad9e111a6c2。V51/90、Ca50/90仍≥10%；晚期激活F1 .171523、首次漏检77.4854%，1500–2000激活F1仅.004889；所以只能说场均值过线。500–1000全90 V3.236183/Ca2.864043%，旧原权重约2.767/2.337%，原前段并非不受影响。物理输出和长期事件风险均保留，主目标未新增逐例/事件阈值。
NODE-FREE-WINDOW-ANALOG-002：原12val选history_k3后保持设置，030/8748全部60val V5.267186/Ca5.235417%、激活/下降F1 .708284/.734183，原12重叠重算1e-10一致。032/8750随后固定全部90test V4.9078574/Ca4.7365336%（7.361786mV/56.838406nM），激活/下降F1 .628077/.662041，首次漏检15.3963%、首次误激活2.1866%、共活跃节点首次时间MAE约56.0ms。原ODE对应首次误激活.1282%、MAE22.4ms；检索不是所有指标都优，更高覆盖的时间误差仍大。CPU排名+未来训练库读取平均2.218232s/例，排除观测特征提取及评分；与GPU仅模型14.731837s时延范围不同，不报加速倍数。
检索模型只用0–500ms26帧×1024节点稀疏V/Ca特征，固定Scaler；从600train选3邻居，Gaussian权重读取其502–2000训练标签。测试未来在预测完成后只作评分，不进排名/权重/拟合；无梯度训练但不能叫无监督或零数据学习。原ODE40更新按75%长窗/25%短窗，仅覆盖少量2000ms样例，检索读取全部600完整长窗，训练标签覆盖和存储不同，不能把改进全归因于结构。范围仅当前2DCRN有限初相位族，非不受监督的时间外推或2s外/患者性能。
033/8751独立公式核对检索90、全部5窗、邻居仅train000..019、每例3个权重和1、policy固定于验证，均通过；V13/90、Ca12/90仍≥10%。再次哈希全750的0ms V/Ca，750初始观测全部不同；train-val、train-test、val-test精确重复数均0。032的事后初态审计同样无train跨集匹配，因此条件式full_init/整段历史比较未触发；不把隐藏初态用于预测。精确无重复不排除近重复/分布简单。特征文件SHA e6eefcc9bfd853943ec13c7656f5477398f32de712ba18e801f9acba882c1589。两条结果等级partial-result：固定合成90、单训练种子/单训练库、历史test暴露，同会话审计非独立重训/人类认证；不自动提升agent-verified。
其他候选收尾：024 encoded16在12val最大通道10.586014%，全部60val V10.561791/Ca9.790688%，V未过其自设验证gate，8719/8720/8721/8722按原协议跳过，cases0；没有encoded90结论。ionic16未改善12val。028/8745连续GRU2ms零微调完成，4val原best482从33.306220/58.998381%变15.082296/17.437495%，40权重从12.086957/11.021956%变14.900891/16.832263%，不采用其零迁移。CPU8744与GPU短反向/完整重载通过，仍不能由负面zero-shot排除经过训练的GRU-ODE架构；不继续调这些固定tau。所有原源码、权重和失败日志保留。
29可复用窗口接口55检查/GPU真实节点均通过：默认只读0–500，支持本次RK4权重绝对时刻/小数/无序重复；物理输出mV/mM，未来真值只在可选预测后导出，查询0–2000内，不宣称非网格状态缓存或2s外准确性。本次权重SHA67db848b...不随原360长训覆盖。原8651/8667及7186_2仍实时RUNNING，未改未取消；其旧辅助护栏best不代表本次选中40权重。
已将NN90与检索60图/量化同步本地，44件=11PNG/23CSV/10纯量化JSON；三张新PNG已目视核查，整窗柱图与单帧曲线有明确区分、10%线和模型/数据范围清楚。检索90四件待同步后共48。delivery001.tar.gz SHA8bb89a0eeab1573c033cc546401dfc462d24abe4627a1e75ce8144d963fcf784，10文件SHA一致。所有正式权重/源码/NPZ/日志继续只放archive。最终release将含selected_40.pt、验证过的inference_source、完整025/027/029/031及新检索证据、原训练源/原始初始化和固定训练计划；下一步仅冻结、传输核对、查看最后一张90图并完成goal，不再扩展方法或重新训练。主L1约定已经满足，原P0/真实患者命题不因此关闭。

### 2026-11-04 最终交付与验收核查收尾
本L1约定的0–500ms输入、1002–2000ms整段90例平均双NRMSE<10%已经实际满足：ODE40更新9.610623/8.950470%；独立方法训练轨迹检索4.907857/4.736534%。接口、数据完整性、全部90覆盖、统计公式、精确初态跨切分重复及量化文件均已核查；独立公式作业8749/8751均EXIT0，未把它们说成独立重训。训练/验证/测试初始V/Ca共750个全部不同，近重复与有限相位族限制仍保留；NN有51/50例、检索13/12例各字段仍≥10%，事件并非全部准。既定均值验收满足，不扩成逐例或无限时域的结论。
最终release archive/历史资料/长窗口/发布备份/：selected_40.pt、验证过的inference_source、README与完整evidence（原训练源/原预训练初始化、所有选定方法与失败日志、统计核查）；外部原dataset保留原处。完整tar SHA4039ea496d35cc5717d822ed79c2fb94cc222f2f0969f985855beaeddfafc1af，730文件本地逐项SHA一致0差异，selected.pt再核SHA67db848b59c424248c512a9b6f909d680745704919d6b7fca15b0477ad89b978。活跃forecast_window.py与测试过冻结副本字节一致。新入口未增加raise或参数形状范围校验，无新增test文件，55既有/扩展检查及GPU真实网格通过；git diff --check无格式错误，不提交Git。
本地NeuralODE/results/long_horizon/free_window_methods_20261103已48文件=12PNG/25CSV/11纯量化JSON，仅允许类型；新14件均与冻结量化副本哈希一致。4张新对比/时间图已目视核验（NN90两张、检索60/90各一张），10%参考线、病例范围、整窗/单帧度量区别与标签清楚。源码/日志/NPZ/权重未混入交付目录。研究方案结果与标签预算差异在release README、label_coverage_note与台账，原P0/个体化一般命题不关闭，证据等级partial-result。
completion audit：已实现可用窗口推理、冻结并测试原区域H微调模型、按明确10%统计协议测完90、记录模型推理时间、交付可视化/逐例数据、冻结复现与更新agent记忆；没有本L1的必需工作剩余。原8651/8667和九组任务按既有授权继续，未改/取消，不等待其辅助best替换本次已验收权重。本goal可标complete；不自动继续追加模型或试验，不声称新患者、无监督外推、所有单例/事件或2000ms外准确性。最后一轮progress=candidate-solution→已核查的约定有限基准结果，而非状态整理充当进展。

### 2026-11-04 10:05 研究者新授权：从40权重追加100次低学习率微调
研究者问“再微调多几轮行不行”，已直接启动而非只给建议。实验NODE-FREE-WINDOW-CONTINUE-100-001，archive/历史资料/长窗口/续调记录/session_001/；既有free_window_release_20261104全部保留，不覆盖此前90测试选中40权重。父SHA67db848b59c424248c512a9b6f909d680745704919d6b7fca15b0477ad89b978；源码为已交付inference_source原样副本，未修改活跃模型/训练入口，未新增test文件。stage.tar.gz SHA2e7560f938d44ea76a56481f0992bd30bc023a0f54099b2650822c911f59c945，27个冻结文件传输核对通过。
新训练100次参数更新、最多累计140（不是100epoch），fresh AdamW，lr2e-6，seed2026110401，历史噪声继承.002；100个不同train病例，75次监督到2000ms/25次到1000ms，完整自主反向，无teacher forcing，原plain复合loss与RK4 1ms/最高FP32不变。观测0–500；训练和val选模可看2000；评分1002–2000各例500帧全部43573节点，RMSE除150mV或1200nM后病例等权平均。默认既有600/60/90切分，test历史暴露不隐去。
固定12val每20次按1002–2000均值NRMSE较大通道最低选权重，包括parent40作为0新增更新候选。训练结束重算父/候选全部60val；只有候选新增更新>0且全部60val最大通道均值低于parent40，才冻结SHA并自主评90一次；否则保留parent40且跳过新test。该继续实验的比较门槛是val相对改善，未新增要求60val一定<10%或所有病例/时刻<10%；原研究者L1均值验收不变。早期/晚期事件和推理时间一并记录，不能用test反馈选模。
已提交CPU预检8760（EXIT0，21 Pure+34 Boundary现有检查、23 AST、两份bash语法、父SHA/更新数/训练及val清单核查通过），afterok依赖GPU8761，10:04:39启动RUNNING，资源1 RTX4090/4CPU/48G/3h。正式训练内仍执行真实网格查询/续推一致性和保存重载核查。当前仅是获资源并通过软件预检，尚无此次微调改善结论，等级experimental/进展inconclusive（运行中）；不得把排队/记忆写入称为科学推进。后续读取progress.json、plain_validation_history.json、continuation_report.json及quantitative目录，核查后再同步图/量化，不把源码/日志/预测混入results。
同时实时核验原8651已360更新正常结束（2026-11-04 05:29，EXIT0），8667也结束；原同12val的40更新V10.810858/Ca9.943391%，360更新V10.980096/Ca10.113064%，因此继续实验选择保留的40父权重并降低学习率，未将360权重当作优于40。该360比较仅固定12val，不声称其新90表现；旧runner辅助护栏best=0不等于本次长窗最优。直接证据原254:/data1/mhl/PDE 心脏代码2/archive/long_horizon_20261103/train_10pct_002/training/plain_val_000040.json、plain_val_000360.json、report.json与slurm_exit.txt。原九组7186_2和既有失败依赖作业均未修改或取消。

### 2026-11-04 13:53 追加100更新完成，评估超时后独立恢复
8761已实际完成100/100更新（累计长窗140；其中75长/25短），末更新loss .11212267、梯度norm18.0783、长步69.3037s；12val在新增20/40/60/80/100的目标max(V,Ca)分别10.5810555/10.6593/11.2569/11.4373/11.6866%。最优预先固定为新增20（累计长窗60），不是最终100；权重SHA d17208abbbe89444788c2466926525c0c84a9a1f3b1daa9df1929ef2ae64ad81。该候选完整60val已于12:44保存，1002–2000病例等权NRMSE V10.604458978468048%、Ca9.934873095995046%，物理RMSE15.9066885mV/119.218483nM；以前同父40完整60val为10.959009/10.348602%，有限验证改善。固定0–500输入，逐例500帧全部43573节点RMSE除150mV/1200nM再平均，训练/val监督可看2000，不是未监督时间外推，90test历史暴露。60val候选激活F1 .1587941，1500–2000激活F1 .00013315，不能宣称电活动问题解决。
8761在重算父40的全部60val途中达到03:00:00上限，Slurm日志明确13:04:56因TIME LIMIT终止；末日志到batch021/s23。候选60文件完整，但baseline_val_all.json/continuation_report.json/新90均未生成。其shell trap显示EXIT_CODE=0是误导，原report仍running，不能当作训练与评估全部成功。训练/权重未丢，不重新训练。保存原失败/超时日志及产物；本地training_done_evidence.tar.gz与解包权重/报告已下载，原冻结源码不变。
已在相同授权内新增恢复评估作业8764（1 RTX4090/4CPU/48G/2h），独立recovery_001/source/recover.py与run.sbatch，原8761源码/脚本/日志均保留。先核对100连续更新、75完整长窗、12val选定权重为20、累计60、候选60独立病例与父SHA，以及原27冻结源文件；已实际通过并RUNNING。随后仅重新评父40完整60val，写缺失baseline_val_all.json，再调用原finish.py按预注册相对val改善规则固定候选测90一次并出纯量化/图。没有新增优化器更新、没有从test调选checkpoint。恢复检查与输出在recovery_001/checks.json、slurm-8764.out；最终看continuation_report.json而非原trap退出码。
进展归类experimental-signal：额外低学习率微调的早期20次出现小幅60val改善，继续到100的固定12val反而回升；只支持这一次单种子/固定验证集的有限比较，等级experimental，不能声称新90结果或所有方法族被排除。当前90候选仍待完成，既有40权重90的9.610623/8.950470%仍保留，原正式release未替换。3h评估时间预留不足已通过独立恢复补齐，未请求不必要授权、未修改/取消旧作业。

### 2026-11-04 架构判断与微调最终补评（ARCH-REVIEW-001 / NODE-FREE-WINDOW-CONTINUE-100-001）
用户要求读paper/Neural-ODE-Flowchart.pptx并独立判断Claude关于Au-u、GCN/TC/FNO的说法。本轮只读原PPT单页的XML模块文字（缩略图为空白，不假称看了清晰渲染图），核对Pure/GraphLayer/data_loader/生成器，以及TC+GCN新版opnn与TC+GCN_original/opnn；未修改PPT、活跃模型源码或正式训练图。源码与用户PPT原样冻结在archive/方法研究/架构/session_001/{source,provided}/，CPU Slurm8766实际运行8.537s/EXIT0，graph_audit.json与continuation_artifact_audit.json为直接证据。
代码事实：真实输入cat(u[2],h_eff[64],Au[2],Au-u[2],x[2])共72维；PPT漏Au因此图中文字只列70。u和Au已在输入，差分为线性冗余特征，第一层Linear可重参数化合并，不增加信息；可能影响归纳偏置/优化但未有单因素性能证据。当前Au-u只作为网络输入，du/dt没有显式D(Au-u)相加，因此不能称物理扩散已硬编码。生成器求和差L_sumV=sumVj-7Vi；同图时为7(A-I)V，D_code .08意味着相对均值差系数.56/ms，非把.08直接乘均值差；只对V加扩散再clip，Ca仅随本地CRN反应更新。正的邻域差仅表示扩散贡献向上，不保证总dV/dt正。空间监督不是完整CRN残差。
当前GraphLayer确为LayerNorm后自身/邻居线性+MLP残差，和新版TC+GCN/opnn的图层同类；原版TC+GCN_original是不同的图归一化/图卷积与时间坐标卷积，不能笼统等同。TC、GNN/谱空间模块、固定图差分属于不同层级：TCN可以编码0–500观测，替代/补充GRU，为h500/H500提供状态；RK4只是积分，不能替代时间记忆。当前GRU前向用全251帧，但训练保留末history_steps=16的历史参数梯度，未来500–2000仍完整反传；TCN是否改善需同预算配对，不宣称能加速主耗时RHS。若在未来向量场依赖多帧，应明确状态扩充/延迟结构，保持因果与求解器中间状态一致。
实际构图核查：使用batch000/x_uni[0]真实43573节点，原样AST加载当前生成器两个建图函数，与当前loader.reference_graph分别重建305011条有向边。当前cKDTree默认leaf16与生成器KDTree默认leaf10使7405个节点邻居集合不同，7405条生成器有向边不在模型图；仅将核查进程的cKDTree leaf改10后差0。same_graph L_sum=7(A-I)恒等式最大残差4.2633e-14mV；当前两图算子在训练例500ms电压上的RMS差2.48118mV是空间算子输出差，绝不是预测NRMSE或全窗误差归因。生成器规范邻接SHA1cfeac01f76c80dfeb00d80a919d1db6105e6dc79d87ade7afdf53b6153405da，当前模型邻接SHA8def9b32dfd792447818c7fe3efd6b2c3511b2cffd0d227d2643894179b90ad9。仅认证当前源码+保存坐标的构图差异，未恢复历史生成器二进制或全部环境。旧AR-GRAPH-001已报告类似差异，但本轮是Pure实际loader重算。冻结“同图物理解释”的升级，不因此撤销既有固定图预测分数，不擅自给已训权重换图或影响旧队列。
方法判断（hypothesis，非已证性能）：保留便宜图差分先验并不妨碍更强GNN/FNO；局部微分方程不意味着有限时间解算子只有局部信息。FNO直接放43573节点每次RHS可能增加代价和孔洞几何处理，但不由此断言一定无效；当前500–1000需2000次fθ、500–2000需6000次fθ（不含历史编码与反向重算），PPT应写每1ms积分一步、4次f。Geo-FNO、masked或潜在规则网格是可行方法族，不能凭FBNO目录名或单一既往实验排除。优先候选为匹配图上显式V扩散+学习反应/记忆，Ca不强加扩散，保留h/H表示21维隐态影响；系数已知时先固定或小正修正。若反应GCN仍能任意重建邻域差，学习D不能自动解释为可辨识物理系数。将Au和Au-u同时置零只能测已训模型依赖且混杂两因素；删差分需保留Au、重参数化/同预算适配后再比，不能据零样本置零结果断言结构优劣。
同时完成前轮微调交付：8764已正常完成，continuation_report.status=completed，选中新增20/累计长窗60，SHA d17208abbbe89444788c2466926525c0c84a9a1f3b1daa9df1929ef2ae64ad81，未按test再选模。父40与候选完整60val分别10.9590087624/10.3486021380%、10.6044589785/9.9348730960%。固定候选全部90test V9.2967497589%、Ca8.4706118174%，RMSE13.9451246mV/101.647347nM；均值14.541169s/例RTX4090纯编码+自主预测，排除IO/评分/CPU转移，计时仅描述本次90次未作速度因果对照。激活F1 .1745586/下降F1 .1862864，首次漏检76.76887%、时间MAE25.07093ms（条件于匹配），1500–2000激活F1 .0013355比父40的.0048888更差，不宣称全部生理指标改善。V51/Ca50例仍≥10%，不是每例通过；原40的90均值9.610623/8.950470保留，外部检索4.907857/4.736534不与此混为同一模型。
8766对父60/候选60/新90的实际逐帧NRMSE重建整窗各例RMSE后等权平均，最大容差1e-12，通过60/60/90唯一病例与全集覆盖，校验实际权重、20/60累计数、源训练设置（loss_nodes4096等），未重训练或重跑另一组90预测。证据限于单种子/既有合成病例，partial-result，不升级为独立重训/人类认证或患者能力；训练监督/val选模允许2000，预测只0–500，评分1002–2000逐例500帧×43573节点RMSE除150mV/1200nM后均值。原8761的TIMEOUT及误导trap0仍保留，完成依据恢复作业报告与本次实际公式核验。
最终科学产物在archive/历史资料/长窗口/续调记录/session_001/，原源码、100步末权重、选择历史、全部60/90原始量化与recovery记录完整；公开新增continue100_summary.csv/json、continue100_per_case.csv及continue100_val60_comparison.png，已目视核查并按SHA一致复制到NeuralODE/results/long_horizon/free_window_methods_20261103，总52件（13PNG/27CSV/12量化JSON）。旧40正式release/权重/数据/队列均保留；本次没有新训练待跑，不自动因架构讨论启动大实验。

### 2026-11-04 指定数学Agent：扩散结构设计研究回合
研究者要求依据graph-geometry-research-workspace-main/进行数学设计调研。已读取其AGENTS/research-core/explore/geometry-scope/cross-field/literature-check/computation/proof-audit/counterexample-audit，在其中新建手动项目projects/cardiac-diffusion-design，中文沿用研究者偏好，未启动tmux队列、多Agent或付费Rethlas。数学项目保留problem/CURRENT_STATE/notes/references/proof-map/ledger/progress/code；完整推导和十项自查在notes/20261104_diffusion-design.md。
已知输入来自GRAND、van der Schaft物理网络平衡化、GDC热核、PhyMPGN及UDE，读相关原文段落并记录行列/强连通/几何/隐藏态差别。不将“学一个扩散系数”“正权图扩散”或“物理+神经”本身宣称新颖。本轮实际构造：qtheta_ij=q0_ij*(1+epsilon*tanh psi_ij)，epsilon<1，保证正率/原零边/有界出口/零门控恢复原率；3参数静态方向psi=beta0+beta1*cos2phi+beta2*sin2phi。闭合强类上进一步用固定pi、对称通量delta=epsilon*min(pi_i*q0ij,pi_j*q0ji)*tanh(psi)配对修正，保固定闭核均值与耗散；瞬态行用正率门控。Q0=.56(Agen-I)=.08未归一化7邻居差，仅V扩散，Ca仍反应，不改变观察/训练/评分时间协议。
8768原型在全图强连通假设处严格失败（EXIT1），原source/日志保留；8769修订算法用同真实43573参考坐标，发现5强分量、1闭核43049节点、524瞬态。无零入度节点；不能把瞬态解释成孤立节点或静息病例。全图pi在瞬态为0，D4证明正定对角全图能量需要正平稳权重，因此该强前提不可用；改为全图纯扩散最大值原理+闭核能量，不掩盖为全图正范数。遮挡半径7.5（含epsilon=.5缓冲）下3668参考边被判遮挡；未测物理7.0半径穿孔数，不由此断言原数据失效。
8769为1CPU/12GB/15min Slurm，实际8.546秒，24门控（epsilon .25/.75/.99）及8冻结热核检查通过。基准扩散tau1/2/4/8ms、Poisson尾<=5e-7时K8/10/14/19；尾项合到P^K保持行随机，解析界||T_K-exp(tauQ)||inf<=2*tail；真实训练例500ms归一化电压的核误差最大8.75e-10。只是纯扩散核与数学适用性检查，不是V/Ca预测NRMSE、GPU吞吐或整体训练提速；权重pi是图测度而非物理体积/电荷。
构造三个辅助反例：4节点有向图v^TQv=3/40>0而固定pi下=-23/4200；5节点环RK4在.56/ms、2ms步长产生精确负权-10976/390625，且用R^TR循环正系数证明二范数=1；两节点正非线性电导各自耗散而邻近两解距离可增大。没有把这些当作原预测任务失败，也不指责当前1ms RK4为误差根源。所有辅助推导至多proof-draft，真实图数值experimental，同会话自查不升级独立认证。
可落地优先卡：旧f_old保留原权重/原图，在V头外加[Qtheta-Q0]V，零门控残差为0；不能直接加Q0V重复旧头已学扩散。这只保证扩散模块的结构，不保证黑箱总RHS耗散。后续物理拆分卡用显式Qtheta V+局部反应/记忆，保留h/H应对21维隐态；或用热核子步分离扩散计算，需新训练和同预算GPU配对。尚未启动这些NN卡。正式模型、权重、数据与旧队列均未改。
直接证据根archive/方法研究/扩散/session_001（8768失败）、session_002（8769成功）/operator_probe.json、exact_counterexamples.json、source/、Slurm日志；数学代码与session002冻源SHAe543b22b53c03b61e8b81e182713d0637491a7fec186e16876bf821ac264544f一致。规范生成器邻接SHA仍1cfeac01...与前架构审计相同。当前进展enabling-result：排除不适用的全图正pi前提，形成可审查的模块设计及边界；不声称长窗精度、晚期事件、患者能力或2000ms外外推已因此改善。

### 2026-11-04 区域池化的数学设计：REGION-PROJECTION-001
研究者要求区域池化也采用数学方式设计，沿用指定graph-geometry-research-workspace-main Agent手动研究。新数学项目projects/cardiac-regional-reduction，完整推导/十项自查、文献及台账齐备。未启动队列/多Agent/Rethlas或新NN训练，正式模型/图/权重均未修改。
实际源码：pure.pool是均值，drive先mean(u/h)再MLP，context_to_local(H)在区域内广播；H本身已有三时间尺度/反馈/LR动态，不能说模型只有平均。已有boundary分支先节点编码后聚合及界面特征，不将它重新包装为新颖设计。细u/h保留，因此池化非单射不等同整个模型无法区分波前。
主设计为计数测度下均值+中心化一阶空间矩，用G=mean(xi xi^T)的伪逆或SVD得到匹配lift。证明保均值、区域仿射场精确、单帧L2重构不劣于零阶；并设计c_i=g0(H_r)+psi1(i)g1(H_r)+psi2(i)g2(H_r)零均值方向反馈。若先求和再tanh不保该均值性质，故需分项有界映射后组合，且监控模式幅度。只改write/read的卡保留H24/τ/LR，新drive输入68→200多4224权重，两个64×24读出多3072，总7296/96576；新输入权重和读出初始化0，可代数上保旧行为，尚未实现正式入口/新预测。
P2证明即时均值闭包对所有细状态要求RQ(I-PR)=0，不能把有向图上的QP=P Qc与其混淆。4节点路径两状态(1,0,0,1)/(0,1,0,1)区域均值相同，均值导数(0,0)/(-.5,.5)，是辅助反例而非整个模型不可能预测。真实132区一阶空间后仍有同模式系数差7.13e-15而均值导数差.0260/ms的构造，未称CRN可达。瞬时空间重构改善并未关闭动力学缺口。
通量/Galerkin：均值Q_c=RQP保行和/非负率，原H的LR是计数对称/最大度归一，不能直接当物理投影。原有向Q区域内部项不能一概抵消，应保留内部缺陷及各界面边率加权跳变；真实V场验证两者之和等于RQ V。Ca通道在probe里Q作用仅为一般表示算子诊断，不是实际Ca扩散或时间导数。未来通量输入从当前预测V计算，不增加未来真值输入。
记忆依据为已知线性消元公式z'=Az+B exp(Dt)eta0+int B exp(D(t-s))C z(s)ds，保留未解析初态项。4节点核查误差<=9.1e-16。MZ不直接降低成本、不推出H24充分、原τ20/80/250正确或正γ保证耦合稳定；当前完整模型没有删除细u/h，故只作区域辅助通道设计依据，不是现有H的精确推导，更不是非线性21维CRN闭包证明。
Slurm8781，1CPU/12GB/10min，probe .663s完成，原型与源权重冻结archive/方法研究/区域池化/session_001。实际132区域大小2–441，有2区域秩1，总394模式；SVD正交误差2.19e-14、仿射恢复2.49e-14，本轮6张观测训练场与小图/线性核核查全部通过。区域未闭合算子Frob从1.776909降1.717598仍非零。train b000/s00 500ms单帧空间重构，固定150mV/1200nM分母V6.763926→4.142822%、Ca9.428441→4.674380%；六张场均改善，不是90预测成绩，不替换现有9.296750/8.470612%结果。
文献读原始Loukas图粗化/伪逆与谱条件、DiffPool assignment、Gouasmi/Parish/Duraisamy MZ线性§2.1，MZ-VMS界面/残差只局部读；MinCutPool仅定位不使用定理。标记mixed，不主张经典均值+矩为新理论。推导proof-draft/实验experimental，未独立认证；当前进展enabling-result，未来预测/晚期事件/训练耗时收益仍GAP。下一步应单独做write/read配对，再独立比较通量/Galerkin/MZ，不一次混改全部。
实际权重SHA d17208abbbe89444788c2466926525c0c84a9a1f3b1daa9df1929ef2ae64ad81，probe与冻结副本SHA e6bc49120a09b526b853ecf9f149f20a982b279e7e82da435cf8705eeda287d8一致；数据只batch000/s00,s01在100/300/500ms，不从test未来拟合或调选。

## NODE-VCA-COUPLING-001 — 2026-11-04

范围：用户提出V/Ca耦合且优先效率。现有Pure共享编码/GRU/GNN/双输出，已有隐式耦合；候选在局部增加归一化phi=(v-.5)(c-.5)，区域写入增加kappa=mean(vc)-mean(v)*mean(c)。68→69驱动/72→73状态编码，共96参数、89280→89376；H24/两GCN/RK4和步数不增，新增列0保持旧函数。数学交叉矩恒等式、C3前提的Taylor混合项与两点反例说明其可补均值，但不提供一般CRN闭包、时延/因果或准确性保证。Ca仍无物理扩散，不硬加同相或V+Ca守恒。

Slurm8784独立15min/4090/4CPU/48GB内EXIT0；仅train batch000/sample0、0–500历史251帧、502–2000自主750帧、43573节点。同权重SHA d17208abbbe89444788c2466926525c0c84a9a1f3b1daa9df1929ef2ae64ad81、相同带噪历史/4096损失节点，基准/候选/候选/基准各2次8帧热身后，完整前后向+原field_loss+正则+clip+fresh AdamW，IO/模型构造/热身/诊断排除。训练70.1772/72.1854对71.9732/71.7735秒，均值71.18130834→71.87336903秒；增加0.9722506%=(候选均值/原均值-1)*100。训练峰值13.125970/13.129096对13.130427/13.130427GB（10^9字节）。推理完整编码+1500ms推进，原15.610611/14.534769、候选14.920644/14.860536秒，均值15.07269012→14.89059001秒；表观-1.208146%但重复波动更大，不称加速。不将参数0.1075%当耗时比例，也不承诺严格≤5%。

各次梯度有限；新增局部列约6.418e-4、区域列8.942e-7，非零仅说明可学习。零初始化RHS max1.9558e-8，完整候选相对第一原预测max≤6.3181e-6/RMS≤7.2801e-8，过原max1e-3/RMS1e-5；两次原模型间也有6.4671e-6/7.3374e-8的GPU非确定性。推理第一行不含后来保留的0.261GB GPU参考张量，不能拿第一/其余推理峰值直接比较，显存结论使用同条件训练峰值。当前仅一病例一GPU两重复，fresh优化器非续训状态；私有原型限multi-H、memory_write=None、无场/隐态边界或松弛的当前配置。测时更新全部丢弃，无正式新模型、无val/test精度评估，原90例指标/权重/源码与旧作业保留。

等级：源码与数学推导proof-draft、成本experimental，精度效益conjecture；同会话核查不升级独立验证。直接证据/冻结源archive/方法研究/电压钙耦合/session_001/{report.json,plan.md,source/,reference/,slurm-8784.out}；推导与文献获取GAP在graph-geometry-research-workspace-main/projects/cardiac-regional-reduction/notes/20261104_vca-coupling.md。后续如正式适配，要单独/联合消融、同预算train/val、锁权重后90例与晚期事件及前后向成本，不能用成本探针替代精度比较。

8785 CPU收尾自查EXIT0：从原始行重算均值/比值一致，81个两点有理数例交叉矩/条件界/反例检查通过，冻结源AST通过；project_state.py对实际CURRENT_STATE快照audit通过，原文件SHA4fb05421...与快照一致。report SHA33475930...。同会话自查不升级证据等级，原始audit.json/close-8785.out/cost_summary.csv保存在同archive。

## NODE-INFERENCE-SUBSECOND-001 — 2026-11-04

范围及等级：用户要求完整单病例推理<1s，保留L1固定90例整段场平均双NRMSE<10%。结果partial-result；code/numerics/data及本数据字段prediction有支持，patient/personalization/完整事件指标未评，非独立重训或新盲测。只输入0–500ms251帧，43573节点，预测502–2000ms750帧；评价1002–2000ms500帧，每例先全空间时间RMSE/150mV或1200nM，再90等权。

采用原Pure多区域模型89280参数、H64/H24/R132/两GCN，权重SHA d17208abbbe89444788c2466926525c0c84a9a1f3b1daa9df1929ef2ae64ad81（原best482/96600预训练更新+累计60长窗适配）。本采用版本0新训练、没有蒸馏学生/检索/降维；未来RK4改Heun1ms，全u/h/H1500步/3000RHS；四Triton融合核、tf32x3点积、float32状态/最高精度原GRU历史编码，全CUDA图，返回clone。原PyTorch训练与自由查询路径保持。

主结果：RTX5090/torch2.11+cu130，90/90唯一病例完整；V9.343180257645239%、Ca8.543983676494545%。均值.8188545550426676s，中位.8184571210294962，P95.8248253905214369，最大.8427084293216467，90/90<1s。纯模型同步热时延含251历史编码、750全网格帧及独立输出，排除IO/H2D/D2H、评分、首次加载/JIT/图捕获，不当作冷启动或磁盘全流程一秒。

精度取舍：原RK4同权重90为9.296749758919/8.470611817388%，新V/Ca约增加.0464305/.0733719个百分点；全60val新10.724907120822278/10.05907280019838%，原10.60445898/9.934873096%。8807自设相对1%近无损门未过，按计划0test；8808后另立固定候选的用户绝对L1/L2核查，明确放弃近无损声明，没有改写旧门。不能把相对1.14/1.25%变动说成增加这些百分点，也不隐去val>10。未重算这Heun版本完整90事件指标，旧NN晚期F1很低的限制保留，不拿场均值代替正确波传播。

数据/计时覆盖及恢复：8808限时终止，原report保留75例，Slurm明确TIME LIMIT，trap的EXIT_CODE=0不代表成功；8810按afterany只补15例，共90后统计JSON因numpy.bool失败，所有恢复数据已保存。8811只读取8808+8810数据（0新增预测），重建90例覆盖/唯一/同权重和每帧RMS→整窗RMS→病例均值，最大差1.4210854715202004e-14个百分点，通过；统计布尔转Python bool而非改阈值。原报告SHA e8bca42fdd10a98f04dea3df43112194a4751f216edefb132fd0e00ef16e9cd0，恢复原数据SHA c5b48eead2a52bc3d63f8cc72d1709bf9effc8f886c04620560bc47a5bf2d42c。已有90test开发暴露、单种子/二维v10 CRN合成数据/几何形变不入动力学的限制不变。

代码/实际入口：NeuralODE/models/fast_inference.py、scripts/forecast_fast.py、slurm/forecast_fast.sbatch。FastPureForecast深拷贝原模型、调用方RHS保持、单实例串行且输出独立clone；固定batch1/43573/132/64/24、memory_write=None无额外bounds/relaxation，仅推理无autograd，输出标准2ms网格至2000。任意小数时刻/更长跨度沿用原forecast_window；网络改结构需重新适配内核。8810既有Pure21项通过；8811 AST/Bash通过，2真实例与冻结同算法全轨迹max≤5.04e-6/RMS≤7.63e-8，2例×3实际调用均<1s，实际CLI导出1000–2000的501帧、mV/mM及真值仅评估后的NRMSE一致性通过，CLI均值.829433/max.830324秒，缓存状态下准备3.972948s另计。不存在本机/登录节点项目运行，无新增test文件。

直接证据/冻结源：archive/性能实验/推理/融合积分/session_010..012/；主audited_test90.json、delivery_check.json、export_check.json与quantitative/在session012；原partial与失败/恢复日志010/011保留，源/权重及frozen_sha256.txt各阶段独立。加速模块SHA68c7f760824faa1c84521a82bee1a639c49a957671d985c62770799ed333bb7e，CLI SHAff85bb70cb58c8f42e61f141f1292d7f8fd1f6e4414ff788ebef03750277be66，本机与已测冻结源一致。正式量化NeuralODE/results/inference_speed/subsecond_20261104/仅2件CSV/纯数值JSON。服务器未部署整个本机NeuralODE树，运行用session012/source/project的完整冻结入口，不能只复制三个新文件后混用未知旧源码。README已给Slurm命令。

负面/机制记录：8795历史编码.363s，原细图未来6000RHS；16ms/32ms零适配速度达.77/.62s但活动例误差约33/79%，不采用；8796长窗适配首步非有限有效更新0，8797短步64后12val27.30/23.56%仍不采用。8798原1ms RK4仅四核融合三val约14→2.49s且原数值容差通过；8803全图tf32x3约2.245s，tf32x1约1.664s但误差失真不采用；8804 Heun1ms4090约1.168s且三例略改善，2ms/RK3/PECE等更快但误差增加。8805 Heun4/3ms4090约.915s，12val相对V/Ca+1.081/+1.578%未过近无损门；8806完整离线事件评估限时中断，只保留60val与部分test，不能当作4090全90达标。8807在5090选择Heun1ms，60val后停保真门；8808+8810及8811完成绝对目标。所有失败源/日志在session001..012，不再沿失败大步/低精度增加预算。

进展归类：L1+L2在既有90/5090/热推理限定范围达成；非P0事件与通用个体化解决。未取消/修改原远程作业、未覆盖用户未提交修改或Git提交；只加必要可复用正式入口，实验脚本均在archive，无活跃一次性代码待清理。

8812进一步按README的正式forecast_fast.sbatch入口提交（5090），EXIT0/完整forecast_metadata/预测NPZ，1000–2000导出501帧。实际入口3次热均值.8379252721/max.8448963007秒，准备4.1119737392秒另计；冻结源与日志在archive/性能实验/推理/融合积分/official_entry_smoke。它是包装入口检查，不重跑90或用于选择方法。

## NODE-MILLISECOND-DISTILL-CVODE-001 — 速度可达，V1保精度失败（2026-11-04）

等级partial-result：单种子、固定v10合成600/60/90，旧test开发暴露，不涉及患者或一般闭包。原ODE教师d17208abbbe89444788c2466926525c0c84a9a1f3b1daa9df1929ef2ae64ad81保留。全部执行254 Slurm，未取消/修改旧作业。Goal active。

8820官方SUNDIALS7.9.0 CUDA/SINGLE独立uv源构建成功；8822/2val（batch020/s00,s15）原fθ+CUDA N_Vector+GPU四核RHS、全2884530状态、251历史/750未来：Adams rtol1e-3均1.776/1.842s、1e-4为3.249/3.537s，BDF+matrixfree GMRES rtol1e-4为8.696/9.172s；更紧更接近原RK4但不达毫秒目标，BDF实际RHS含Jv达13452/14359，不能只报主RHS6553/6949。不能泛化为所有CVODE无效。源包SHA01fe0742edac64f0d2976436be74ddd3ac6bcdde0e6638ba56b5942aefea42aa，早先PyPI无sdist/Git证书失败保留。

学生V1：251历史DCT32双通道+末16帧，蒸馏h0/H0、原细图两层骨干及132区域两层注意力、128锚定正交时间基直接全750帧。训练缓存计划128，实际渐增75→127例，教师/真值各0.5、h/H辅助；8000优化12val选模。8825仅凭学生checkpoint重建，实际全60val V10.029674819%/Ca9.685847729%；固定90test V8.868800797%/Ca8.575591788%，每病例1002–2000ms500帧×43573节点RMSE/150mV或1200nM后等权90均值。Ca比原8.470611817%相对增加约1.239%，自设1%保真门失败。RTX5090 GPU纯模型同步热mean1.893084ms/P951.974036/max2.014395ms，含251历史与全部未来及独立输出，不含加载、磁盘/传输/评分。原教师90为9.296749759%/8.470611817%，原网络与权重未改。学生可加载权重在archive/历史资料/快速预测/session_009/selected_student.pt。

决定性限制：011/012新进程对全部90重预测与逐帧MSE重合并，后段NRMSE公式差<0.001个百分点；近窗502–1000 V5.931242205%/Ca7.057934410%，明显退化。后段活动区V9.157722504/Ca10.743487596%，原8.422826865/9.996452368%。激活microF1学生.0012945253，原.1745585844；同4117033真事件，学生只匹配2679、原399085；首次漏检98.9907%对76.7689%。macro F1分母52/56有定义病例，None病例显式排除，不当作准确或0。因此场均值<10%+GPU毫秒不能作为保精度成功。012 all_checks=false原因是高TF32 CLI导出差，而不隐去此失败。

数值/传输修复：8888两真实test例证明最高FP32相对high可将不同输入缓冲路径max≤6.56e-7/RMS≤5.02e-8，high则约max6.9e-4/RMS4.7e-5。锁页CPU输入/独立锁页CPU全输出、热分配器预留4块，两例含CPU拷贝/H2D/750帧/D2H：mean12.257/14.168ms、max12.740/16.955ms；普通pageable旧141–148ms与固定缓冲后CPUclone约92ms保留。仅两例热路径，不推广90或冷启动。8889实际新CLI+8893独立导出/所有权核查通过，max5.96e-7/RMS5.04e-8、501时刻1000–2000ms与mV/mM正确；CPU路径约12.4–13.8ms，权重加载.496s、首次前向.293s、host准备.692s另计。

源/直接证据：archive/历史资料/快速预测/session_001..019及progress.md。003/007接口失败日志保留；008训练、009全60/90、010旧CLI、011失败统计、012恢复核查及量化、013/017传输、014历史直达、015仅600train标签缓存、016活动/BCE未来训练、018/019最高精度CLI。正式可见NeuralODE/results/inference_speed/distillation_pilot_20261104/仅CSV/纯量化JSON，明确pilot，未把失败NN替换默认ODE。新复用候选源码NeuralODE/models/trajectory_student.py、scripts/forecast_student.py、slurm/forecast_student.sbatch；仍在继续的候选与模型保留。8861/8862/8875须实时查，不能从该历史记录推测完成。

2026-11-05 NODE-MILLISECOND-DISTILL-CVODE-001续：020..041冻结源和逐作业直接证据见archive/历史资料/快速预测/progress.md。016/022/030/034直接长流各12000更新仍未保近窗/事件精度，034固定12val近窗6.007971/6.219426%、后段10.303733/10.096892%、microF1 .00120957，不追加90test；完整87.5ms只是033两次更新的运行/速度检查。028完整251帧原编码含H约75ms、max差1.192e-7，仅编码不含未来。038/6000单步短流训练自主150步失败，最优1000近窗11.24/13.63%、后段18.63/22.96%；040从该best改50/100ms自主BPTT待验。039仅16train的151状态/750场教师缓存，不用val/test未来训练。035/036共享内存超限未产生有效内核；041据实际Triton LICM接口修正待验。原教师d17208ab权重保留，等级不升级、Goal active；所有百分比仍病例RMSE/固定150mV或1200nM再等权平均，固定12val不能当90test。

11/5 NODE-MILLISECOND-DISTILL-CVODE-001再续：040自主多步4000新更新仍失败，最优12val近窗11.657/13.651%、后段20.276/18.576%。046原完整251帧编码含H两val×5约53.7–54.3ms、max差2.385e-6；049两例同f/RK4完整750帧max差≤7.625e-5/RMS≤2.941e-7，通过原数值门，非54ms全预测/90保证。041数值失败、043/044显存失败、047大block更慢均保留。048窄向量场学生自主漂移，050/8975改32宽+状态邻域教师导数监督，实时状态及适用范围、量程分母、冻结源和原始报告见archive/历史资料/快速预测/progress.md及040..050。原教师SHA再核未变，证据不升级，Goal active。

11/5 NODE-MILLISECOND-DISTILL-CVODE-001终态续：048/050各6000更新均漂移失败；051已完成12val，训练轨迹对照tau100为近窗2.259990/2.302462%、后段4.832856/4.688525%、microF1 .715296，预筛通过；tau0原对照也通过，故不把全部优势归因对齐。052/8977固定tau100做全60val，尚非全90或完整毫秒结果，600train长未来/大型参数代价保留。原d172权重未改，046/049只支持编码数值子目标；完整证据、归一化分母与冻源见archive/历史资料/快速预测/progress.md及048..052，证据不升级，Goal active。

11/5 NODE-MILLISECOND-DISTILL-CVODE-001续：052全60近Ca3.187700%相对原3.109674%增加2.509%，门失败；053相位、054局部核权重、055/056/058只用train留一增益拟合均未进入门内。057/059混合原ODE前缀虽约79ms，但b020/s00 Heun4对RK4前200ms Ca差6.9485%，数值失败；全60均不通过。060 K5/10/20更差，062/8986反向核查K1/2。全部直接报告/范围/固定分母/冻源在archive/历史资料/快速预测/progress.md及052..062；未新增90test、未生成巨型部署权重、原d172未变，Goal active，证据不升级。

11/5 NODE-MILLISECOND-DISTILL-CVODE-001续：063分片13.62GB CRC/全重载与本机SHA通过；064原历史K1完整90近Ca3.386981%、069加残差3.338482%（原2.865291%），GPU3.407/6.815ms而保精度失败。071原完整h/H混合距离全60选mix.5/K2，近窗2.287487/2.341344%、后段4.688435/4.661728%、晚段F1 .747853，四场相对门通过；缓存编码不作时延。073/8997固定此版本，实际完整251编码+600train真值轨迹参数，先60数值重验再90，速度未证明。范围/固定量程分母/大存储与600未来标签代价、完整源码/日志/report在archive/历史资料/快速预测/progress.md及062..073。原d172权重保留，目标active，最高partial-result，不因软件重载升级预测结论。
## NODE-ENCODED-KERNEL-MILLISECOND-001 — 固定90场均值与毫秒热路径工程验收（2026-11-05）

等级partial-result，范围固定v10/600train/60val/90test、43573节点/132区域、0–500ms观测、502–2000ms2ms网格、RTX5090/32GB预加载。071只按60val固定原h/H与原历史混合距离mix.5/K2，600train完整真值未来rank128/fp16驻留参数；不是NN蒸馏或同一ODE仅换积分器。073/8997全60逐例复现、固定90近窗V2.207493/Ca2.305726%、后段4.158226/3.974876%，原3.192680/2.865291%、9.296750/8.470612%。病例RMSE/固定150mV或1200nM后等权，四场均值门通过；不换分母。90 GPU5热重复均59.180ms、最大60.428ms；正常化CPU输入经H2D至独立CPU全750输出3次均69.141ms、最大70.568ms。实际完整251编码在每次计时内，加载约2.51s、IO/归一化/评分/捕获/导出另计；参数13.784GB、峰值GPU25.543GB。

074/8998分开进程检查24分片/073三参数SHA、3例完整重载0差、输出所有权和未来NaN忽略，全部90用NumPy物理单位重算四窗与persistence通过。075/8999 CLI501帧物理导出0差，076/9000 CPU量化通过；正式NeuralODE/slurm/forecast_kernel.sbatch经9001COMPLETED/Exit0，GPU58.776ms/CPU68.839ms，导出NPZ SHA与075相同。两处完整参数均已同步本机且SHA相同，原d172教师再次SHA未变。新展示目录NeuralODE/results/inference_speed/encoded_kernel_20261105仅五CSV/量化JSON，全部与冻结SHA一致。

范围限制：近窗F1 .894020对原.902346、活动加权V/Ca4.431388/4.767515%对原3.965968/4.576257%，首次漏检增加；后段F1 .742703优于原.174559但首次误激活更多，V14/Ca13例仍>=10%。所以只认定字段均值工程目标，不宣称所有事件/波前无损、逐例<10%、P0闭合或患者能力。单种子、有限合成初相位、600未来标签与旧test开发暴露均保留。十项自审第10项对广泛主张fail而降为partial-result；未申请独立Agent或研究者认证。

直接证据/命令/source：archive/历史资料/快速预测/session_071、073..076、official_entry_9001；适用范围/各SHA/预算/计时在encoded_kernel_release.md，十项在claim-audit-encoded-kernel.md，源包continuation_052_076_source.tar.gz SHA901394f2379845d07a69c6bf8efde0c52a8a1bee2b28aef506a9d83d394dde1f。原队列/权重与用户改动未覆盖，无Git提交或新test。工程验收已通过，研究P0及更广泛生理保真问题保留。

### NODE-ENCODED-KERNEL-MILLISECOND-001 — 2026-11-06 相同六例正式图

- 研究者指定NeuralODE/results/plots既有六例，全部照取b022_s00/s01/s02、b023_s00/s13、b024_s00；模型固定073原编码+600train轨迹库、mix=.5/K2/tau100，不训练/选新参数。0–500ms251帧观测，模型仍计算502–2000ms750帧，正式场图展示600/800/1000ms，三点曲线展示0–1000ms；500ms预测锚点取真实观测，评分排除锚点，为502–1000ms。
- Slurm9220：RTX5090/4CPU/64GB/15min上限，实际18s，COMPLETED/0:0；预测完成后才读取查询未来供评分和绘图。六例每病例全部250帧×43573节点RMSE/150mV或1200nM的V/Ca百分比分别4.166324/4.990110、.361340/.194604、.516682/.546910、4.510754/5.201221、1.678226/1.484677、1.200565/.959472；逐例与既有90报告差<.001个百分点。编码器/metric/policy/轨迹metadata执行前后SHA不变，无新增权重。
- Slurm9221：4CPU/32GB/20min上限，实际33s，COMPLETED/0:0。正式场图复用code/visualization/generate_visualizations.py冻结副本；完整观测三点曲线复用NeuralODE/visualizetions/generate_visualizations.py。原始节点、3×3布局、viridis/magma、单帧NRMSE独立物理公式核对通过；固定节点4610/16113/31927，评分分母与显示色标分开。新六例共享场色标扩展到V[−102.387184,78.032486]mV、Ca[56.054672,1380.174188]nM，包含旧范围和新输出极值；误差上限沿用94.5mV/900nM。不得把新旧不同场色标深浅当精度比较。
- 交付NeuralODE/results/plots/encoded_kernel：18PNG/16CSV，34件传输和发布SHA逐一一致，18图解码/接触表与选图目视通过；旧36PNG SHA全部不变。六例中的b022_s00/b023_s00可见再次激活附近相位偏移/振荡，只是既有模型的可视化观察，不证明由压缩或检索混合导致。partial-result等级及600未来标签/旧test暴露/合成数据范围不变，不作独立复核、90例新指标或提速结论。
- 直接证据与冻源：254服务器`/data1/mhl/PDE 心脏代码2/archive/评估结果/快速预测绘图/session_001/{source/,predictions/,export_manifest.json,plot_audit.json,export-9220.out,render-9221.out}`；本机同归档含发布核对、图和必要源码，无checkpoint或预测NPZ。交付包SHA8b740e34e8c8ae64d5d5474b2bfafcb88ead779071a6a43ec02478c73c0569d4，上传源包SHAfdeafc26bfb92c39a225fcb13f8943c2b3bea6bdaadb376a5c89e1720fe54c01。原训练/失败依赖均未更改，无新test或Git提交。

### 同日接续：入口去重、NRMSE复算与监督口径

当前本机上述archive绘图目录已清理，源/日志/预测仍在254；当前代码直接为NeuralODE/visualizetions和scripts/forecast_kernel.py及models。去重映射统一archive/整理记录/重复文件清理.csv；1070归档成员逐SHA及服务器ZIP整包SHA核对通过。9223改用现有入口重绘18PNG逐字节一致，9225迁入主目录的代理器实际导出仍同SHA50f3ee55...；075服务器原forecast.py已按原冻结SHAc81d8085...恢复，未以新入口覆写历史协议。没有新精度或速度结论。

研究者澄清0–500ms输入、训练病例500–1000ms可监督，验证/测试未来只评分。9226用物理单位独立重算pure_baseline与encoded_kernel六例的168项全场/单帧/单点NRMSE，最大差3.552714e−15个百分点，固定分母150mV/1200nM，均仅评分502–1000ms，0–500观测未混入。训练库600例全为batch000–019，val/test0例，输入特征最大帧250；既有3例未来NaN不影响输出证据及实际先预测后读truth代码相符。full trace前半段黑线为输入、后半段黑线为评分参考，不是未来输入。仍有额外至2000ms训练标签/长窗适配和旧test开发暴露，不是同监督预算的1000ms基线对比，也不是全新盲测。

直接证据NeuralODE/results/plots/encoded_kernel/nrmse_check.csv（SHA b033bf0adad150de34d9c3e15e1c949284446198f26f2b2b26202cc8a1712417）、254:/data1/mhl/plot-nrmse-audit-9226.out及原两组服务器NPZ。9227已将六张曲线的标题/图例改清输入和预测边界，数据与指标未改。code/data/metric在此检查范围supported；预测partial-result等级不变，同会话复算不称agent-verified。

### 2026-11-06 研究者完整确认两阶段目标（provided-source，任务定义更正）

权威定义见problem.md“研究者确认的两阶段目标”。目标一：pure_baseline/pure_multi各自以0–500ms输入训练，train病例500–1000ms可作监督，test仅0–500ms输入预测500–1000ms。目标二：两者各自从对应目标一权重微调，用各自微调后权重，仅凭test的0–500ms自主预测500–2000ms，重点评1000–2000ms；train长窗监督可至2000ms。蒸馏/快速替代器只是对应阶段/分支的预测器替换，长窗教师用相应微调后权重；输入边界、病例切分和评分任务不变。

此前关于“至2000ms监督与只监督至1000ms基线不同”的数值/预算说明仍是跨阶段差异，但不能外推为目标二不符合需求或泄漏。第二阶段使用train长窗标签合法；只有把目标一未微调基线和目标二结果不标阶段混比，才会误报架构/蒸馏因果收益。9226的数值复算、输入边界事实及旧test开发暴露限制不变；当前encoded_kernel是带H目标二的训练轨迹检索替代器，不是两个分支都完成的NN蒸馏证据。

目标一两分支已由NODE-PURE-MEMORY-TEST90-001记录；现有长窗40/60适配及替代器主要支持带H分支。无H长窗微调/验收当前记录未确认，登记GAP-G2-NOH先盘点，不能断言从未运行，也不能拿带H成绩关闭两分支整体目标。此条记录需求与解释修正，不是研究者逐项接受科学结论，不新增human-verified或其他证据等级，不改旧权重/数据/冻结结果或作业预算。

### NODE-NOH-LONG-20261106-001 — 无H目标二预检与有界正式微调

- 等级experimental；进展enabling-result。仅真实输入软件预检已完成，正式长窗精度/速度待验收，GAP-G2-NOH保持开放。
- 授权：研究者确认两阶段协议后要求继续运行。父模型pure_baseline best418，memory_mode=none（保留局部h），SHA ec50ab9767cb110f96776cb4b209b88bbd05937aee077ff80b2b8940b96baa09；与H分支d172分别记录，后者SHA未变。
- Slurm9228 EXIT_CODE=0：600train切分中的batch012/s07，0–500ms输入、训练监督至2000ms，一次完整反向38.0074s，loss .14646569、梯度范数19.7134、峰显存12.1868GB。固定2val只检查软件路径；自由查询/流式预测与完整750帧轨迹差0，保存重载/重复预测差0、状态张量逐位一致。预检val目标最优仍为0新增更新，不能记为模型精度改善，预检权重不作正式父模型。
- 正式作业9229→9230：各1张RTX5090/4CPU/64GB，2h/3h上限，最多40+20更新，固定12val选择；9230最终选定权重评全部60val、全部90test，不按10%阈值筛掉测试。切分600/60/90，观测0–500ms，train监督可至2000，test未来仅评分；NRMSE每例时空RMSE/150mV或1200nM后病例等权。两场后段<10%及完整热时延/事件均待实测，无既成改善结论。
- 直接证据：254:/data1/mhl/PDE 心脏代码2/archive/预测模型/长窗口/无H/{preflight-9228.out,preflight/checks.json,preflight/plain_reload_checks.json,preflight/report.json,jobs.txt}；正式phase40/phase20报告依实际生成状态读取。当前入口NeuralODE/scripts/finetune_horizon.py SHA86a33acda3d82292fee049d6706d7d03c9bf0aa98f9a7c950ae858f405a4f671，slurm/finetune_horizon.sbatch SHA956de010790ffd65cf60b0af84b8d9e649d0a583102085e45b5d7a8243fc5b07；依赖源码SHA在报告。普通运行只引用当前入口/哈希，不复制project/source，不下载权重或轨迹。
- 研究者接续把自由窗口与蒸馏毫秒级推理作为联合目标，已记录problem.md。微调教师与快速学生职责可组合；时间条件学生属于待验证方向，既有约69ms检索结果不证明NN蒸馏速度，未提交新的学生训练或提高证据等级。

### NODE-OPEN-HORIZON-9231 — 教师超过2000ms可执行性与幅值漂移信号

- 等级experimental，enabling-result与experimental-signal；不是完整开放终点目标、长期准确性或临床能力验收。来源internal真实Slurm运行，另有同模型只读源码核查，无独立重算升级。
- 用户需求provided-source：自由窗口须仅0–500ms初始化，保持完整状态持续推进，2000ms后可继续；每500ms一窗怎样接续/是否监督的设计已记problem.md。离线训练多窗自由滚动后按各窗训练真值反向；部署固定θ、不用测试未来微调。新输入测量下状态校正另立任务，不能混入本任务。
- Slurm9231，5min/RTX4090/1CPU/12GB上限，正常EXIT_CODE=0；当前H教师d17208abbbe89444788c2466926525c0c84a9a1f3b1daa9df1929ef2ae64ad81，val=batch020/s00，43573节点，只读0–500ms观测，查询500/1000/2000/2500/3000ms，未来truth未读、0梯度更新。5点双场输出均有限；纯模型编码+2500ms自主推进24.408307s，无预热，排除IO/评分/D2H，非毫秒级学生速度。
- 3000ms V最大118.410828mV，Ca范围1670.235535–7693.890948nM；2000ms Ca最小−182.912394nM，2500ms Ca最大3232.777817nM。这里只报告原输出空间极值（单位mV/nM），不是NRMSE或患者正常范围；负Ca及幅值增长为长程行为漂移信号。无>2000ms真实标签，不计算或声称远期精度；五点有限也不证明整轨迹/无限时间稳定，不按输出裁剪掩盖现象。
- 实际代码：PureGraphODE.forecast/initial_state/advance无2000ms硬上限，当前CLI每次从观测重算且仅导出V/Ca；持久状态续推服务尚未完成。KernelForecast.forward与TrajectoryStudent.decode固定750帧，当前快速代理器不能直接延续。后续学生应学习可复用状态推进/动力学，现2s监督教师不能自证更远蒸馏标签正确。
- 直接证据仅254:/data1/mhl/PDE 心脏代码2/archive/预测模型/长窗口/预测输出/9231/{forecast_metadata.json,forecast_selected.npz,command.sh,source.sha256,slurm_start.txt,slurm_exit.txt}及/data1/mhl/node-window-9231.out。metadata SHA f576b52423d11581904c0b57604a27b64039a6b372f65aa18cf9d4b3c1016a22，NPZ SHA3e9c21fe01b327c186dd0441117e109ab9237db2e000a2ef6a70e61f23c53100。源forecast_window.py SHA63f86fab725e77b51792037d3d8796e37e2cc3b6c3889fdf44fda9fc01517bea、wrapper SHA70ddebed19e8c614364183ab4d46f8c6c96f3f208fcd5002900aa3d55481e35d；wrapper直接调用现有源码，无source/project副本、无本机预测/权重下载。GAP-OPEN-HORIZON保持开放。

### NODE-NOH-LONG-20261106-001 补充 — 累计60更新与完整覆盖核查

- 9230于11/6正常退出0，承接9229无H40更新后再20更新；最终权重仅254的archive/预测模型/长窗口/无H/phase20/plain_target_best.pt，SHA56bbf1831e77220847581cfd24bf0fee0713c5e96cd463becec3741ea98134f4。父链ec50→0392→56bb；长窗train标签合法至2000ms，不能作为下面≤1000标签物理试验的父模型。
- 全60val后段V10.9884524594%/Ca10.0904554565%，全90test后段9.9904951443%/9.0686351644%，激活F1 .1493020084、首次漏检77.342%；test近窗3.3197467273%/2.8731296554%。每例对43573节点×各窗口帧算RMSE/固定150mV或1200nM，再病例等权；后段1002–2000ms排除500ms锚点。V只低于10%约.0095个百分点，不称稳健、逐例/事件或开放终点达标。
- 9240从保存的逐帧误差独立聚合，60val/90test唯一病例覆盖及5窗口一致，最大差2.1333e-13比例；9238仅JSON的numpy.bool序列化失败，修正后9240退出0，无重训。核查不是重新独立运行预测，等级仍partial-result，GAP-G2-NOH只关闭分支覆盖。
- 直接证据254:archive/预测模型/长窗口/无H/{metric_audit.json,quantitative/noH_continue60_summary.csv,quantitative/noH_continue60_cases.csv}及phase20/report.json；本机只量化CSV在NeuralODE/results/long_horizon/free_window_methods_20261103/，SHA分别1f4a46576b8100ee24bb91d230371339ba9e930e7280384ddd08bddb065a9fcb、34032b631d5b2ef07b3a2b4a845a03ec77c2e13d3047f4a76ea7baa175a4b1c4。无权重/NPZ下载。

### NODE-MEMORY-PHYSICS-TRIAL-001 — 可微CRN通过预检，首轮精度失败与校准后继

- 来源internal授权试验，goal仍active。H短窗父5dad5b13d04ebe1caa75695e343e86795c3022cb4ca7dd840de3ab71e910880d，4train/4val见ideas实验卡；保留V/Ca/h/H，新增19离子读出，严格物理单位链式J_G fθ−F_CRN(G)，仅V使用原D=.08图扩散。标签/选模≤1000ms，1000–2000ms只有模型态残差训练；两组固定后才解封4val后段评分，不使用query full_init。额外train初态52键及CRN观测段辅助信息明确计入。
- 9234 GPU与9235 CPU32参考通过：65物理态RHS最大缩放差9.8419e-8，RHS方向导数相对差5.28e-11/1.67e-10；固定初态推进2ms的ODE/读出参数FD相对差2.91e-11/5.21e-11。这是局部参数方向检查，未查完整编码长轨迹FD。真实43573节点至1500ms反传有限，物理loss到ODE/头梯度非零，峰显存12.641GB，物理头张量与读出重载完全一致。内部C1浓度/指数延拓仅用于RHS并报告域统计，不裁剪预测。
- 9237原CRN只在train0–500ms生成4例物理参考，均有限、500ms两场误差<1%（分母150mV/1200nM），供辅助头校准；是已知物理导出的额外train信息，不是未来轨迹标签。未证明一般患者完整状态可识别。
- 9239首轮32步MSE头校准＋固定8+8更新完成退出0。4val后段parent V34.7052536234%/Ca67.4948308940%、data_last34.2624477726%/66.9394780728%、physics_last33.6251489710%/65.9342803366%；physics近窗2.8842970747%/2.3903958455%，相对父近窗护栏未过，late<10%也未过；近窗选模均update0。只能说未校准配置未达标，不能说完整CRN方法被排除、两组差异均源于正确物理或校准问题是唯一原因。后段physics事件F1 .0913313，未改善全面生理保真。
- 9243从保存逐帧NRMSE重聚合5模型×4val×5窗，病例覆盖完整、最大差1.2563e-13比例；支持公式/覆盖一致，不是新预测复现。原首轮源码入口SHA947721b23eee176b6d45dae11a925df3904f0468c9dcc73cc0284c90a45b4078、物理后端SHAe5b379d2cb6d098bd1d5625e16d46d167aacfdab271eedb1459f2ce04576c476，唯一版本在254的archive/方法研究/无标签物理约束/源码版本/<SHA>.py。
- 9241仅train000/s00观测段诊断：500ms物理门控u/v RMSE .65242/.88437；不能把学习h/H直接等同离子态，也不能认为方程/梯度正确就代表读出正确。基于此、尚未读取首轮后段汇总前，在ideas登记BCEWithLogits校准后继及门槛。
- 9242经raw-logits BCE路径再预检，真实反向56.613s、峰显存12.641GB，ODE重载max2.9802e-6/RMS8.4267e-8、物理头完全一致，退出0。后端SHA72a03cf75994716e4517d7276f48bb26f3c47a79e5dc85dfdb5fe2be0309f03f、入口SHAc22040d66f4400cb212f99a551c56b5f15f881da0d0f29e34d1ccb2a42005126，同样内容去重保存在服务器；没有整套project副本。
- 9244冻结θ、raw-logits BCE、warm_lr=.01、最多512步，在224步通过全4train×0/500ms全节点19分量平均RMSE .0188429189/最大 .0910935774；进入原定8+8。入口通过只控制观测段读出值，不证明后段状态/Jacobian或整段sup残差正确；联合更新后还需复查。当前后继精度待出。
- 直接证据统一254:/data1/mhl/PDE 心脏代码2/archive/方法研究/无标签物理约束/记忆物理读出/{preflight,rhs_reference,observed_state,pair8,preflight_bce,pair8_calibrated}及相应9234/9235/9237/9239/9241/9242/9243/9244日志；首轮summary.csv及metric_audit.json在pair8。数值等级experimental，code/numerics有限supported、prediction目标failed，personalization/uncertainty not-assessed；GAP-OPEN-HORIZON及主goal未完成。

### NODE-MEMORY-PHYSICS-PREFLIGHT-001 — 保留h/H的物理读出候选与原CRN接口

研究者授权试做并指定图几何工作台调研，方案构造/条件/反例/文献正文唯一为graph-geometry-research-workspace-main/projects/cardiac-regional-reduction/notes/20261106_memory_physics_long_horizon.md。保留z=(V/Ca,h,H)，新增完整CRN物理读出及链式残差是优先候选，尚无NN训练/精度收益，预测等级conjecture；条件数学估计最高proof-draft，不升级为独立认证。

Slurm9232仅原CRN2ms接口与成本预检，32CPU/16GB/5min，0退出，全部43573×21状态有限；只用0ms训练观测查train-only52键字典，1000ms后标签未读、query full_init未读。100×.02ms耗时.715978136s，对2ms帧节点RMSE/150mV或1200nM的NRMSE .018062343%/.002231448%，不是长期或未来留出指标。数值experimental/enabling-result。证据254:/data1/mhl/PDE 心脏代码2/archive/方法研究/无标签物理约束/物理接口预检/9232/report.json，SHAeb9343c0cb71c89acfcca4b534796dbcf49c5af381704f8b7d9160925b205a9a；原源/字典/命令/边界见唯一note §6。未实现可微CRN loss，不能据此称无监督微调完成。

### NODE-MEMORY-PHYSICS-COMPANION-001 — 动态物理伴随态的采样初始化

- 来源internal；备选构造正文和完整结果唯一见数学工作台notes/20261106_memory_physics_long_horizon.md §8–9，主工作台只留恢复索引。9249退出0，CPU32/16GB/10min上限；4train×512固定节点，仅0–500ms V/Ca驱动物理19隐态、原Numba CRN/RK4 .02ms及同train-only初态字典，没有query full_init、>500ms观测、NN更新或未来预测。
- 500ms对9237已生成的物理参考，15门控尺度1、Na_i15mM、K_i150mM、Ca_up/Ca_rel各2mM，节点内RMSE后对4例×19分量等权，综合.007095609725、最大.052764884135；全部有限，采样门通过。参考本身来自受限模板物理模型，非真实患者测量；512节点不能替代全网格门，也不与静态头全节点结果直接排名。
- CPU纯推进21.2318–21.5070s/例，编译热身另5.4417s；不是毫秒代理速度或全网格未来成本。仅支持初始化可行，prediction未来not-assessed、personalization/uncertainty not-assessed，等级experimental/enabling-result。没有运行q+h/H后段联合训练，不关闭GAP或goal。
- 直接证据254:/data1/mhl/PDE 心脏代码2/archive/方法研究/无标签物理约束/记忆物理读出/companion_observed/{report.json,submitted.sbatch}及同父companion_observed-9249.out。report SHA8ea487b783f289a04fcb41848c81d0f885eb1c424530b458d24913cdfffe73b4，脚本SHAd10c07069d3da198ba37cf2e83354d04a26990586f159e719373299748cfa62a；无本机源码/权重副本。9248因Numba线程初始化顺序失败，统一NUMBA_NUM_THREADS=32后同科学配置重跑，原失败日志保留。

### NODE-MEMORY-PHYSICS-TRIAL-001 本轮补充：9244/9246/9251

9244完成预登记BCE校准224步及8+8，EXIT_CODE=0；固定4val的1002–2000ms，physics_last V34.1969647907%/Ca66.5673598906%、data_last34.2624620977%/66.9395832409%，固定分母150mV/1200nM、病例内节点帧RMSE后病例等权。physics近窗3.1477482571%/2.6475200699%，late<10%和近窗相对5%护栏均false，near_best两组均update0。不是原监督至2000ms的d172结果，本实验父为只见≤1000标签的5dad。

9246对联合更新后全4train×0/500ms全节点重新读出，shared平均/最大分量缩放RMSE .0188429190/.0910935774，data_last .0193170446/.0910456404，physics_last .0193070420/.0903465599，均过门。校准通过而预测失败，说明入口校准不足以解决后段外推；不能据两个短预算配置推整个lift方法族不可能，也不能说已定位唯一失败原因。训练日志有压缩物理loss与原始残差RMS不匹配的现象（单锚点最高约184728.6，压缩平均loss仍小），低辅助loss不能替代真实残差覆盖/预测验收。遵照两次失败后换机制的偏好，当前停止重复该静态头配置，转入动态q的前置核查；不自动追加正式训练。

9251核查两试验10模型×4val×5窗覆盖/保存逐帧NRMSE聚合，最大差1.2878587086e-13比例，passed=true；这不是重新独立预测认证。9245审计脚本错误导入，9250错误假设frame_nrmse字段结构，修正为实际源码/NPZ/JSON字段后9246/9251退出0；失败日志保留，没有改模型、指标定义或训练。直接证据254的记忆物理读出/pair8_calibrated/{report.json,final_calibration_audit.json,metric_audit.json,comparison_summary.csv,physics_last.pt}；physics_last SHAb5d1ff42cad8c6c425b29554d4e06cf4bd932b75b2b562df4b7fc3ee4b972f6a，最终校准报告SHA54416863d181046167f05b43bd2bd268dbb458b312d142a3aabc92aac3d9e297，合并量化CSV SHA0642f4098a8c860a314abeb1cc06e11ec40833e590dd2be98462841ed04dd1d7。方法状态experimental，prediction目标failed，goal与GAP仍未完成。

### NODE-MEMORY-PHYSICS-COMPANION-002 — 可微动态q的数值/反向门与首个配对

本回合为progress：新增可复用指数中点物理步、完整因果rollout/Huber可见物理项及companion-train入口，主源码仍NeuralODE/models/crn_physics.py、scripts/finetune_physics.py；仅服务器按内容SHA保存独有版本，未新增活跃test/project副本。当前driver SHA6a38e64b04c53fda1866b575db839e8738b921862362093b901c7cfb6e6b60a0、port SHAd53c17f599b7c68b0fada484ddc71d04e0f4fed02ad1d6900c6d51f6134aba1b。原readout旧版72a/c220及中间bc144/b719均服务器冻结，不覆盖科学产物。

9253 CPU32、1train×64节点、只0–500ms，在原Numba受迫RK4 .01参考上指数中点.2ms最大分量RMSE .005810870失败，.1ms均值/最大 .000166633/.002204872，.05为.000055675/.000736097，通过预设均值.001/最大.005门；原RK4 .02/.01最大差6.8359e-5。q0及可见驱动10步方向FD相对差2.53e-8/2.46e-8。所有缩放按19隐藏物理分量固定尺度，不是V/Ca场NRMSE；范围仅该许可观测段。

9254 compiled/eager单步已通过，但局部FD在eval下保留全251帧GRU图而OOM；9255改为no_grad固定500态的局部2ms推进，FD通过后预检二次反向retain_graph与AOT donated buffer冲突。两者均为实现核查失败，原日志保留，未作为物理精度结论。9256改为正式训练同样单次backward、q0.retain_grad；完整43573节点到2000ms前反向+一次AdamW186.518s、peak12.562473GB，初始19隐量约束梯度范数5.97057e-7（该预检λ=.001），总θ梯度.862498。compiled/eager单步缩放值差1.11e-16、梯度差≤4.83e-16；局部耦合θ FD相对4.27e-8。重载近窗场max3.5763e-7/RMS3.5030e-8，1000/1500/2000 q锚点max3.3252e-5/RMS8.0009e-7，门通过。梯度口径为总θ及physics/domain产生的q0梯度，不冒称完整物理θ单独梯度；局部FD不覆盖全轨迹方向导数。

9257在同父模型的500–2000ms驱动下，原固定RK4 .02/.01参考溢出，故该门false；CPU/GPU指数步自身仍有限、相互最大分量缩放RMSE1.4280e-5，不能以此代替正确参考。9258改用原Numba连续RHS、稀疏Radau5、rtol1e-7/1e-8、max_step.5ms（无C1替换），两解都成功，参考均值/最大差3.9957e-9/8.0320e-8，GPU .1ms对细参考均值/最大分量RMSE3.65098e-5/.000625536通过。128节点×5锚点500/1250/1500/1750/2000，仅train000/s00自滚动驱动、未读未来truth。驱动V−111.9909..137.2161mV、Ca .00013595...00414974mM，Ca正；m最大松弛率2111.755/ms，.02ms刚性数42.235支持显式参考失稳诊断。比较的是连续物理方程的数值一致性，不是生成器clip/分裂步精确复现、全病例/全时间或预测精度证明。

9259仅同train000/s00≤1000、noise0、零更新、分开fresh graph取得监督field_loss梯度范数40.464626与750/1000物理项6.684126，cos−.654288。按事先登记λ=min(.1,.1||gd||/||gp||)固定.1，上限生效后实际起始比例.0165184，校准60.9614s。不能由loss数值比或此初始梯度约定推后续Adam/未来精度，也没用val未来定λ。

9260首个动态q两臂各8更新已提交（companion_pair8）：near_physics与future_physics同短H5dad父/4train/4val/seed/lr1e-6/noise0/.1ms128节点，λ=.1共同近项不稀释、future另加4锚点物理+域项。q仅用于训练约束，部署Pure不要求额外q或test物理隐态，不能称部署硬满足CRN。≤1000标签与近窗选模，主对照固定last，全部权重固定才后段评分；主GPU58min与校准合计低于1h，不自动扩预算。仍要求1002–2000双场病例均值<10%与近窗5%护栏，固定V150mV/Ca1200nM；精度结果未出，不替代现有监督至2000ms的d172/56bb结果。

直接证据统一254:/data1/mhl/PDE 心脏代码2/archive/方法研究/无标签物理约束/记忆物理读出/{companion_numerics,companion_preflight,companion_preflight_r2,companion_preflight_r3,companion_future_checks,companion_radau_reference,companion_gradient_scale,companion_pair8}及对应9253–9260日志。唯一数学正文note §8–10；formalized/agent-verified未升级，code/numerics有限supported、prediction未评、personalization/uncertainty未评，goal/GAP仍开放。

#### 9260/9263完成：动态q首个8+8未达标

9260正常EXIT0，固定last 4val的1002–2000ms NRMSE：parent V34.70525349%/Ca67.49483058%；near_physics34.35041575%/67.09225214%；future_physics32.62085572%/64.35964519%。病例内43573节点×500帧RMSE/150mV或1200nM后等权。新增后段残差＋domain/额外计算的联合配置相对近物理对照降低1.72956/2.73261个百分点，仍远高于10%。future last近窗2.97034028%/2.49241535%，近窗5%护栏也失败；late事件micro-F1 .09124890，低于parent .09253800。均值改善不支持电活动保真或自由窗口成功。

近窗规则预先选future update4，近窗2.74201044%/2.06057677%确实过门；后段33.75662760%/67.02854748%仍失败，不能用它替换固定last主对照包装为成功。near组near_best=0。9263三试验15个保存模型版本×同4val×5窗病例覆盖完整，逐帧误差重聚合最大差1.2878587e-13比例；不是独立预测/事件重算。下一步不重复这套四病例两遍配置，也不由未来评分改λ。

9264只train000的s00/05/10/15、≤1000标签检查tanh输出变化率必要约束：父模型V上限52.5mV/ms、Ca150nM/ms；250个训练预测帧的真实2ms斜率全部未超界，非重叠帧对可证明的必要NRMSE下界均0。此未发现观测帧上的该硬冲突，不证明完整连续CRN容量无瓶颈或它与本次失败无关；不据此改架构。

直接证据服务器记忆物理读出/companion_pair8/{report.json,metric_audit.json,*_holdout.json}和companion_rate_cap/{report.json,summary.csv}。末权重仅254，future last SHAe19c1209f0b5bc05027d917e32e3592331a9d4e97b8dd57e0cf1c3d746048d3b，near-selected4 SHA5582163fa1dba6f68c575099e147d963e5ccc02fc7905d19a1c315740a838de9。9267只整理量化表为75行并补val切分、43573节点、首帧/末帧/250或500或750帧数；覆盖原NeuralODE/results/long_horizon/memory_physics/comparison_summary.csv，SHAa324f76504c883a72d26196abf1c31c9f3e4d4a04bdf16e322a6add33380e024，两端一致，无本机权重/预测NPZ/重复项目。等级experimental，prediction本配置failed，goal与GAP仍开放。

### NODE-MEMORY-PHYSICS-COMPANION-003 — 观测初始化与12病例各一遍的联合对照

依据9260四例重复两遍且near val4优于val8的有限现象，检验覆盖/初态假设，不声称唯一根因。新driver SHA2acac08935c2be817ea870c29973f80ecd9e3bf0c85b07bc6f447479c2cf180c，CRN port仍d53c17f599b7c68b0fada484ddc71d04e0f4fed02ad1d6900c6d51f6134aba1b；只在原入口增加observed初始化/selected选点标记、metadata-only cohort，默认reference与4例兼容。q500只由history0–500 V/Ca及原train-only0ms52模板、.1ms指数中点推得；初态科学门为键归一化距离≤1e-5、q有限、4隐浓度≥1e-12、15门控[−1e-8,1+1e-8]。门检查的是模板/域适用性，不是19态真值误差或患者识别能力；失败即记录并停止更新/后段评分。

train/val各12例，以独立固定seed20261107/2026110701只按批文件名和样本数量无放回选择，未读未来标签或活动分层；全部case列表在report。每臂显式12更新覆盖12train各一次。新初始化、cohort及步数共同变化，不能对旧4病例试验作单因素归因。父仍5dad短窗H、lr1e-6/λ=.1/noise0/128节点/.1ms与共同近物理＋future另加后物理结构；≤1000标签与近窗选模，全部权重固定后评同12val后段；q不作部署额外输入。

9270首例batch015/s13初始化keymax3.47694e-8、域/有限门通过；局部FD相对4.1228e-8，真实2k反向125.7346s/12.559GB，场重载max2.3842e-7/RMS2.9768e-8，q重载max3.0877e-5/RMS7.3031e-7，数值门过但最后进程退出139。最终completed报告在cache.close之后写入，显式关闭/保存已返回；只读代码未发现可确认悬空mmap引用，不能猜定根因。PYTHONFAULTHANDLER=1同源同参诊断重跑9271 EXIT0，数值门再次通过；前次退出崩溃未复现且仍未定位，不写作已修复。实际训练路径不导入原Numba生成器，保留诊断栈。

9273已启动12+12/12val，GPU5090单张/4CPU/64GB/58min上限；12个train q500只缓存一次且适用门均过后才进入参数训练。按旧实际每步约40/120s和本次初态单例约5.9s预计可装入原1h预算，未自动扩正式大训练；预检更新不作父模型，无权重/预测下载。当前尚无新后段精度，goal及GAP仍开放，证据等级experimental（code/numerics有限supported、prediction待评）。原4val未来开发暴露保留，不称新盲测。

直接证据统一254:/data1/mhl/PDE 心脏代码2/archive/方法研究/无标签物理约束/记忆物理读出/{observed_cohort_preflight,observed_cohort_preflight_trace,observed_cohort_pair12}及9270/9271/9273日志。源码独有版本只在同父源码版本/<SHA>.py去重保存；主/数学工作台只索引，数学正文note §11，无整套project/test副本。

#### 9273/9275完成：观测初始化12+12仍未达到后段精度

9273 COMPLETED/ExitCode0:0，52m28s；9275 COMPLETED/0:0，1s。主比较固定last、同12val/43573节点/1002–2000ms 500帧，每病例全节点×帧RMSE除固定150mV或1200nM后等权：parent V32.49272394%/Ca66.62888719%，near_physics32.98268176%/67.22597634%，future_physics28.32539918%/58.27637337%。后段仍远未过10%；不得跨旧4val比较归因新cohort或初始化。两臂同12train各一遍、同原短H5dad/≤1000标签和选模，差别为新增后段约束/滚动/domain及成本的联合配置。

future last近窗502–1000ms V2.63622746%/Ca2.15731902%，parent2.58577777%/2.16430546%，5%相对护栏通过。后段activation micro-F1 future .14117677、near .13623961、parent .13688218，但首次漏检率future .04022976、near .01093176，故非事件全面改善；百分比分母为对应窗口真实首次激活节点总数。近窗规则为near选12、future选0；future near_best后段32.49272626%/66.62888941%基本原父，不用后段评分反挑权重。全部模型固定后才读取后段标签，旧开发暴露与52模板额外物理先验不变。

9275核对四试验20个保存版本的病例集合、逐帧空间RMSE的整窗重聚合与加权事件时间MAE；100条方法×窗口记录，max差1.2878587085651816e-13比例，全部有限、软件退出正确；不是独立重跑预测/事件。future last SHA62e1e1984b2ff436fce072f8bddef7fae95a959a44128bc6da2595edd6d56750，near last f71fccd59a9bf732ec7f348c34c37ec377621496bdc7e949c0bd5af6ba37b9fd，future near_best4868f7527ec5a217fc8b66edcb4d3b82c15e62b251a3fc05ba33ba6c354cfd77，均仅254保管。唯一comparison_summary.csv已覆盖原NeuralODE/results/long_horizon/memory_physics/，两端SHAc82ac9149a10b991b02963bae52de0e00df00a4483ac586d6ed604d02ab96254；无本机权重/NPZ或重复项目。

直接证据254的记忆物理读出/observed_cohort_pair12/{report.json,metric_audit.json,comparison_summary.csv,*_holdout.json}及主9273/审计9275日志。driver2acac089…与port d53c17f5…未改；实际纯ODE/训练/评估/数据依赖版本亦按内容SHA去重保存在同父源码版本/<SHA>.py，完整SHA列于后继flow审计report.source_sha256。等级experimental，本配置prediction failed，近窗guard supported，goal与开放终点GAP未完成；停止相同动态q小配置加更新，先查机制。

### NODE-MEMORY-PHYSICS-COMPANION-004 — 冻结模型的局部流缺陷诊断

A6预登记后9277 COMPLETED/ExitCode0:0，Slurm52s（含observer/编译的审计45.8607s，GPU峰.297815GB）；无optimizer/更新/新权重。单train batch015/s13、128固定点、parent/near_last/future_last三冻结SHA与9273一致；仅0–500观测/52模板初始化q，原完整V/Ca/h/H自500连续推进，q=.1ms至1270；750/1250起2/10/20ms窗，共72个分通道/步长指标。所有完整2ms状态有限、覆盖/积分恒等式/权重不变通过；.1/.05同粗起点局部q与求积门通过，不能升级成0–1270全段收敛。局部浓度正域通过、浓度延拓比例0，但指数项延拓最高.054164；结论针对实现RHS，不认证原连续CRN全程。

1250起20ms、.05ms局部细化：future V锚点/密集实际ODE残差RMS .001058777/.001068076（按150mV缩放，每ms），Ca .000309816/.000325449（按.0012mM缩放，每ms）；与稀疏点同量级。净积分缺陷RMS future V.021360804/Ca.006505330，相当于3.20412mV/7.80640nM的自身轨迹物理缺陷，不是预测NRMSE；对应绝对残差积分RMS .021360805/.006505330，局部时间抵消很少。near为.018727827/.006934383、parent .020362075/.006470970，future未在两场一致优于两者。切线-割线差小、局部步长差远小于缺陷；在这两窗未见隐藏巨大窗内峰或抵消的证据，不支持把换积分loss当作已定位修复。不能外推全图/全时间、归因h/H容量不足或证明闭包不存在。独立子代理只读复核上述解释，未升级预测/数学认证。

直接证据254:/data1/mhl/PDE 心脏代码2/archive/方法研究/无标签物理约束/记忆物理读出/companion_flow_defect/{report.json,flow_defects.csv,slurm-9277.out,cardiac_flow_defect_20261106.py,cardiac_flow_defect_20261106.sbatch}。源SHA6ce2adae11e51120ed54f5cba525a41677fbea935bd19fbd4fa466bd5290f35f、sbatch a87465ac0b52c1b290a849cf08d4b0e5e9438a5b1acbd61135f50a51fb209388；直接导入canonical原文件，未复制项目。量化CSV SHA93e0824c7cf8ff51f1ce156e242d1ab15be94f9a88950c4cd51898c234a4c4d1。等级experimental，局部机制诊断不等于精度成功。下一缺口是本新病例q500实际19态误差及其对同观测下可见RHS的影响；现有适用域门不证明它，原生成器重放参考也不是患者隐态真值。

### NODE-MEMORY-PHYSICS-COMPANION-005 — 新病例q500的原生成器参考核查

A7预登记后9279已提交并实时确认RUNNING，CPU32/16GB/10min；首float32分支已推进100ms。直接引用9271 trace/predicted_forcing.npz的initial_physical/nodes及其初始化JSON/source报告，origin/case/模式/0–500范围/.1步长/parent/dictionary/节点/共同500ms可见场科学门均通过后才进入原生成器重放；不重算或复制观察器，不读NPZ预测未来成员、query full_init或>500ms标签，无optimizer/权重更新。主float32与对照float64各原.02ms/25000步、全43573节点/21态，沿原D=.08全图V扩散→clip[-100,50]→ionic RK4顺序，Laplacian两分支都按原float32；起点沿用字典full_state，不用观测强制参考。各25001完整步端点全21有限性（不含内部RK4 stage）与全251帧/单500ms观测NRMSE≤1%为参考门；有限/域不等于隐藏变量准确。

通过参考门后报告128点19分量固定尺度RMSE、均值/最大及ref32/ref64精度差；探索门mean≤.05/max≤.10独立于执行完成。三组q都换共同真实500ms V/Ca，用原Numba ionic RHS算hidden导致的可见导数差，空间V项相同因而差中抵消；不是500ms误差对1250ms预测的充分因果证明。参考是给定有限train模板和已知生成器的机械模型重放，不是患者或NPZ已存hidden真值，精度差大须保留reference不确定性。

直接入口仅254:/data1/mhl/PDE 心脏代码2/archive/方法研究/无标签物理约束/记忆物理读出/observed_cohort_initialization_check/cardiac_q500_reference_20261106.{py,sbatch}，同处report.json与slurm-9279.out。py SHA463027cd27123c599080e835ecd424af1393b5acd6151551c703e560bc2a0900，sbatch SHA0dae945381f190580edcdeb528e4ffa7dd7a112ad6ecb6773f47c438341f922b；两端已核一致，另一代理静态审查无剩余阻断项，但不升级运行或科学认证。当前数值结论待运行，goal仍active。

#### 9279完成：参考与本病例q500探索门通过，未排除后段误差放大

9279 COMPLETED/ExitCode0:0，6m21；两分支各25001完整步端点有限、全251帧与单500ms参考门通过，63行覆盖/原RHS正域/缓存来源核查通过。原float32重放全观测V/Ca NRMSE9.31227218e-5/7.52047919e-5比例（.00931227%/.00752048%），500ms4.86576112e-5/9.44404532e-5；float64全观测.000511681/.000231407、500ms.000805060/.000293437，均低于1%。这是一例给定模板的原生成器机械重放与float16可见观测一致性，不是已存hidden真值。

qobs对主ref32的19分量缩放RMSE均值.00392375475、最大.05371041898，预设mean≤.05/max≤.10探索门通过；对ref64为.00451057121/.05368727358；ref32/ref64为.00095380240/.00460665264，数值精度差不能忽略。共同真实500ms V/Ca下，qobs/ref32的原Numba可见RHS差RMS按150mV/.0012mM缩放为V2.12253317e-5/Ca4.62205511e-6每ms；ref32/ref64为3.25467889e-5/3.43531466e-6。同量级精度差限制了瞬时RHS归因；小的500ms差不控制500→1250及更远误差放大，单例/采样门不代表一般识别、h/H充分闭合或未来准确。初始化不是本例已经定位的明显失败点，不能据此彻底排除其长程影响。

精确分量及RHS见服务器observed_cohort_initialization_check/{report.json,q500_comparison.csv,slurm-9279.out}，source SHA同本条开头。只把量化CSV下载原memory_physics/train015_s13_q500_comparison.csv，两端SHAcaa28f0b7956d24ea8a6a93e64a2f46f19b1d973301106926f99e2b12f28e2fc；参考/权重/NPZ未下载，系统temp两脚本在服务器哈希/执行核对后已清理。等级experimental，goal与后段双场<10%及开放窗/毫秒学生仍未完成。后继先验证单病例物理方程教师开环到2000ms的质量，再考虑用方程生成目标微调原Pure；不是把物理模拟器当已达标神经代理器，也不称teacher监督为完全无监督。

### NODE-MEMORY-PHYSICS-COMPANION-006 — 条件物理teacher开环质量基线（运行中）

9280已通过Slurm提交并实时确认RUNNING，CPU32/16GB/15min；stage-forced observer已推进至400ms。仅同固定train batch015/s13，不更新原Pure/NN权重，不训练学生。原Numba RHS的薄RK4 wrapper每stage强制真实0–500 V/Ca的2ms线性插值、.02ms隐19态，float32全21步端点；原q0仍train-only52模板，引用9279固定报告/来源与原自主参考门，不重复自主past或把forced fields当重构准确。selected128对既有9271缓存q500桥接max分量缩放RMSE≤.005、visible≤1e-6为前置门，失败就保存并退出，不做后段/不读future truth。

桥接后500ms两场用真实末观测，隐藏19保留新observer，关闭观测强制后按原图V扩散.08→clip[-100,50]→ionic RK4 .02自主至2000；所有100001完整步端点全21有限。先将502–2000全部750帧两场及500/1000/1500/2000完整状态写服务器未压缩NPZ、固定SHA和报告，才读取>500真值，用canonical五窗场/front/事件/首次漏检评分；前后NPZ哈希复查。单例teacher质量门近/后双场<1%且后段activation microF1≥.95，与执行完成/桥接门分开。没有以慢物理模拟器替代Pure/两分支90例/300ms或2000后精度目标；若后续训练用生成轨迹，应明记物理标签的蒸馏/合成监督及计算与先验成本，不把它称原残差无标签留出试验。

唯一服务器入口254:/data1/mhl/PDE 心脏代码2/archive/方法研究/无标签物理约束/记忆物理读出/physics_teacher_reference/cardiac_physics_teacher_20261106.{py,sbatch}；py SHAcf6744ff66556fecf48cdf7976a0c64fcf1b609d490059e632041fb79a7798c6，sbatch SHA5e1919efaf9e7c08494659288182d4da0d66dfbfa6ec49166933b57193cf98bd，均两端核对。另一代理静态复核无剩余阻断项；共享Numba缓存保持原module alias，并未声称曾复现库bug。原generator SHA7aadd8180689a12029937f5630ae5de981c14bbc8d1ead149faf4b6258f84999、metrics SHA9d502d6302fda87d1ae7705b8bf528fa3fcbec20126d4eb543de973b483b1419已按内容SHA去重冻结，cmp一致。当前还无teacher后段精度结果，source/report/slurm-9280.out/NPZ仅服务器，goal继续active。

#### 9280/9282完成：静息后段场准确，但激活覆盖不足，完整teacher门未过

9280 report completed、日志EXIT_CODE=0，观测驱动98.4504s、未来开环546.6184s、总659.0652s；750帧与四个完整物理状态NPZ在读取未来GT前固定，SHA321c85c05dd4479eb1e1ce026b41d978939d26642e32f08d3ac70da9c78de696，评分后未变。单train batch015/s13，近窗502–1000 V.0490546%/Ca.0745658%，后段1002–2000 V.0329941%/Ca.1733764%，固定分母150mV/1200nM，43573节点×250或500帧RMSE；不与12val神经模型均值作因果比较。近窗8468个真实/预测激活全部匹配，F1=1；但后段真实与预测激活均0，F1=None，注册的late F1≥.95无法通过，teacher_quality_gate.passed=false。记录为后段正事件覆盖不足，不是事件预测已成功，也不据此判物理方程预测失败；不把None改成1，不直接启动NN训练。

9282以冻结NPZ原始物理mV/mM独立重算五窗NRMSE及−20mV上穿/20ms容差事件匹配，最大NRMSE比例差4.44938625e-9（归一化float32往返的量级），五窗事件计数/F1与原报告一致、750时刻/finite/NPZ SHA一致；未重跑预测器。checked CSV近/后百分数为.0490546224/.0745658609与.0329937663/.1733764452；差异不影响门。直接证据同服务器physics_teacher_reference/{report.json,teacher_trajectory.npz,teacher_metrics.csv,metric_audit.json,teacher_metrics_checked.csv,slurm-9280.out,metric_audit-9282.out}。原CF冻结源码保留，正式H/无H/Pure/毫秒学生未被替换，goal仍active。

### NODE-MEMORY-PHYSICS-COMPANION-007 — 有后段激活的train病例资格核查（预登记）

唯一固定补测case为train batch_012.npz/sample7。来源254:/data1/mhl/PDE 心脏代码2/archive/long_horizon_20261103/train_10pct_002/training/plain_steps.json，SHAbc4936ae590cc087b8246e426ac9c86248f4c873fb3c7d26f2b8a62fa3c5a7d6；按该固定文件原顺序第一条positive（update1/batch_index12/sample7/end_ms2000/late_activation=true）。原生成作业8651报告completed，冻结生产源码同运行目录source/project/scripts/finetune_horizon.py SHA0879f359acd7b8d492d466b2b07ab209bd146d707c345baa5a247c56a920054c，第211–213行由训练target1500ms后上穿生成标记。旧服务器路径实际存在，仅引用，不重建本机旧顶层目录。选择利用既有train未来GT活动元数据，属于方法开发暴露，不能称时间盲测/无偏抽样；不是test未来输入泄漏，不扫描新future数组选赢家。

新增可复用正式CPU数据生成入口NeuralODE/scripts/generate_physics_teacher.py，仅7核心参数，复用原Numba RHS/图/字典/归一化及canonical 128点observed_companion_initial；不复制每例脚本或project。新病例没有9271缓存/9279专例证明，CPU直接用0–500观测生成.1ms/double point observer，全图原.02ms/float32 stage-forced RK4与之桥接max分量RMSE≤.005且visible≤1e-6，失败退出。全物理state500由该病例观测条件化，关闭校正后自主至2k，先固定完整预测NPZ/SHA才读未来评分；不读query full_init。仍CPU32/16GB/15min硬限，不放宽原near/late双场<1%及late F1≥.95；true-event覆盖必须存在，None仍N/A。当前仅源码完成、待静态审查/实际提交，不能称运行或精度通过。

若该positive案例完整通过，才能另评两病例teacher池：原quiet案例仅作为字段<1%且late真实/预测激活0的负例，不改其原gate=false；positive需原完整门，逐例场门保留并检查正负活动覆盖，再讨论物理生成标签微调原Pure。此为预先登记的覆盖补充，不是把静息无事件视为F1=1；teacher标签监督及接纳已使用这些train后段评分，必须披露额外物理先验/生成成本与开发暴露。原近窗GT≤1000＋未来残差实验单列，开放终点/两分支90例/300ms目标不缩小。

COMPANION-007运行补充：正式入口SHAae9b4b8f91c199fc4d9b6e93f2ae8ae57b65fe9c467176c16ea716c63d74b3b3，两端核对；另一代理静态审查无阻断，9283现CPU32/15min RUNNING。CPU point observer/.02全图RK4桥接max分量RMSE .00186828449≤.005，visible2.94e-8过门，已进入无观测校正future；尚无后段精度/teacher资格结论。所有case直接调同一正式源码及原CPU wrapper，输出只服务器physics_teacher_reference/batch012_s07/，不复制每case脚本。原9280独立量化已下载至原memory_physics/physics_teacher_quality.csv，SHA8dc85e3515cee10dc2655000261ec6766419d0d15ccdc35131b52a6c30a7077b，两端一致；NPZ/状态/权重未下载。

#### 9283/9284完成：活动病例确有后段漂移，teacher池未资格

9283 report completed、日志EXIT_CODE=0，总680.7891s，预测先固定NPZ SHAe093559fca45062465b0ca5031b45a7ae92a43e33a769929d2eaffcd1d818941，再读未来GT。train012/s07：近窗502–1000 V.74208379%/Ca2.32361906%、activation F1 .99053133；后段1002–2000 V5.34884583%/Ca4.94028997%、F1 .77888964，70800真事件/68506预测/54252匹配/16548漏检/14254误检。1502–2000 F1 .48888287、首次时间误差26.2751ms，说明本例后程相位/事件差扩大。两场虽低于研究者10%均值线，但未过本次teacher的<1%及F1≥.95门；不能据一例物理结果称原Pure/90例/开放窗完成，也不能只看均值启动蒸馏。静息例9280仍保留无事件覆盖不足结论，整体teacher池当前不合格，NN未运行。

9284对冻结原物理NPZ独立重算五窗NRMSE与−20mV/20ms事件匹配，最大NRMSE比例差3.04376246e-9、全部事件计数/F1一致，NPZ SHA/finite/时轴一致；支持分数实际存在，不是重新跑预测器。正例checked结果后段V5.3488458337%/Ca4.9402902075%，与归一化float32往返差异不影响门。唯一合并量化physics_teacher_quality.csv将沿原路径更新，不下载NPZ/权重。直接证据服务器physics_teacher_reference/batch012_s07/{report.json,teacher_trajectory.npz,teacher_metrics.csv,metric_audit.json,teacher_metrics_checked.csv,slurm-9283.out,metric_audit-9284.out}。

本机finetune_physics.py已准备teacher-preflight/train候选SHA8d478b12bd36493055465354cca1577557e9e748436142274054244049f4a86e，独立静态审查修过teacher_dirs Path列表JSON阻断；旧mode默认保留。但教师池不合格，代码未上传/未预检/未训练；服务器driver仍2acac089…，不把候选代码当运行结果。该NN池当前也不支持replay初始化schema，未擅自绕过入场门。下一先做同初态past处理消融，不反挑teacher阈值或堆NN更新。

### NODE-MEMORY-PHYSICS-COMPANION-008 — 过去窗处理的同初态消融（预登记）

固定train012/s07与9283的全21初态构造：相同52模板隐藏q0、相同真实0ms V/Ca（不额外取未量化可见初值）、原float32/.02ms/图D=.08/参数。只改变0–500由stage-forced观测驱动为原完整PDE自主replay。B先对同病例全43573节点×251帧与单500ms V/Ca的固定量程NRMSE各<1%、25001完整端点全21finite；失败保存raw500并停止，不看B未来。raw500完整状态在可见场重置前保存服务器/hash；对A已固定state500计算19分量固定尺度mean/max/RMSE，双方均换同真实500ms V/Ca后用原Numba算可见RHS差，空间V项在差中抵消。A源/case/dict/graph/normalizer/原RHS/hash保持一致且A failed gate保留。

B past门过后，仅将500两场设相同actual500，隐藏19来自replay；后500–2000完全同原PDE/.02积分、完整步finite、NPZ先固定后GT评分。原未来near/late双场<1%和late F1≥.95不放宽；A .005跨数值方法桥接仅对A适用，不能伪装为B证明。该单例消融若改善只支持past处理影响，不能单独区分线插/强制/误差放大，也不能确认谁是真hidden或归因h/H容量（A/B均非学习h/H）。预算CPU32/16GB/15min，预计180past+540future+30–60诊断/IO，不自动扩资源。

正式生成入口仅加past-mode observed|replay（default observed）与observer-run；旧ae9版本已按内容SHA冻结，原9283日志/NPZ不重写。新本机gen候选SHAaba7c09a32b976bd4812a07466de30e518570f517597f99d48dcb93eb73b8c77已静态复核，无阻断；尚未上传/提交。拟输出同服务器physics_teacher_reference/batch012_s07_replay/，复用同CPU wrapper，无新case源码副本。goal仍active。

COMPANION-008运行补充：新gen aba7c09a…两端核对后9285已CPU32/15min提交并实时RUNNING；原ae9完整源在服务器源码版本/ae9…py逐字哈希保留。B过去窗已完成：251帧V/Ca NRMSE .0006695097/.0005322024比例，500ms .0002564605/.0005529594，均<1%；25001完整端点finite过门。重置前full raw state500已保存，仅服务器replay_state500.npz，SHAf612138507820906cdf20fb2676a7ea660e71694ba357786810e7d63e5c74b74；随后重置同actual500、进入未来开环。此门不证明完整hidden真值或后段teacher质量，仍等固定后评分。

任务边界核对（待用候选，非本次B改门）：如后续训练期物理teacher使用已允许train 0–1000标签估q1000，再生成1002–2000 target，这与学生0–500输入并不矛盾。必须分列学生输入0–500、真实监督502–1000、teacher状态估计观察0–1000、额外合成监督1002–2000；teacher q1000/真实1000场不进入学生推进/重编码，val/test学生仍0–500。其有效训练监督到2000，不能笼统只标label_end1000或称完全无监督/0–500 teacher预测；质量接纳若用train未来分数保留开发暴露，teacher准确也不证明学生准确。该C仅后备任务界定，本次先按已注册B执行。

#### 9285/9286完成：同初态replay positive过聚合teacher门，证据局限保留

9285 report completed/日志EXIT_CODE=0，总728.1716s；先固定预测NPZ SHA f2ac23efa2c0b76ca52460f560b8e2bb929dcdc9b8847fde3ea25d1f56e97ffc，再读取未来GT。相同train012/s07、相同q0（含actual0ms V/Ca）、原图/参数/float32/.02与共同actual500可见场，只改变0–500的处理。B near V.49882379%/Ca.55560657%，late V.48107109%/Ca.99310086%，late激活真70800/预测70820/匹配70385/漏415/误435，F1 .99399802，原1%/.95聚合门全部通过。A对应late5.34884583%/4.94028997%、F1 .77888964，原失败保留。B只距Ca1%线.006899个百分点，1002–1500 Ca1.35816632%仍>1，不能宣称所有子窗/逐例稳健。

9286原物理mV/mM独立重算五窗NRMSE与−20mV/20ms事件匹配，max比例差6.14856e-10、全部事件/NPZ SHA/finite/时轴一致，未重跑模型。此同例消融支持past处理影响hidden500及未来轨迹，不能单独分离插值/量化/强制/误差放大，也不能确认hidden真值或推h/H/患者/90例/开放窗成功。A/B均无学习h/H，教师候选通过不是原Pure准确。所有精确数据/完整19态差/RHS差见服务器physics_teacher_reference/batch012_s07_replay/{report.json,teacher_metrics.csv,metric_audit.json,teacher_metrics_checked.csv,replay_state500.npz,teacher_trajectory.npz,slurm-9285.out,metric_audit-9286.out}。

按A9事先登记，原quiet observer teacher可作为负例，其gate=false保留；B replay positive按独立past门和原未来门可作正例。两case池须分别检查源/时间/数据、不能伪造replay .005桥接；NN pool候选已适配，source SHA3e478982b3bd14434eaef4c1fee80b6fd89af5139dda89ce1a11fdf8b5a2e207，仅load_teacher_pool改动，observed门保持，graph/dictionary/normalizer来源一致，mid/margin只记录不替换原聚合门。代码静态审查过、尚无实际NN反传/预测证据，服务器driver在上传前仍2ac…；后继按ideas A11 GPU10min预检，未过不训练。goal继续active。

### NODE-MEMORY-PHYSICS-COMPANION-009 — 物理轨迹监督原Pure的同父配对（A11）

2026-11-07，experimental待实际预检/训练；不将物理teacher精度转写为NN精度。依据COMPANION-008及ideas A9/A11，quiet train015/s13作为负例，原单例gate=false保留；positive train012/s07使用9285 replay教师，完整原聚合门通过。所有源、图、字典、归一化、NPZ哈希与时轴按各自初始化门检查；两例池须全部准入且至少一个positive。活动例B后段Ca仅比1%线低.006899个百分点、1002–1500子窗1.358166%，只支持已登记聚合门。train未来metadata用于病例选择、train未来评分用于准入，开发暴露保留；teacher label是额外物理生成监督，不称纯无监督。

唯一代码NeuralODE/scripts/finetune_physics.py，SHA3e478982b3bd14434eaef4c1fee80b6fd89af5139dda89ce1a11fdf8b5a2e207；保留旧mode与默认lr，新增teacher-preflight/train使用显式lr1e-5。原H短窗父5dad5b13d04ebe1caa75695e343e86795c3022cb4ca7dd840de3ab71e910880d，shadow不得作后继父；两臂fresh同父、同seed20261107、quiet/positive交替各8次，共16更新。C真实near only；T真实near系数1加物理teacher late系数1，继承regularization、noise0/loss_nodes1024。完整V/Ca/h/H从0–500初始化连续rollout；teacher1000仅late loss target_anchor，history是模型pred1000，不进入动力学、重编码或隐藏状态。真值监督/选模截止1000；额外合成监督1002–2000。12val固定元数据种子2026110701，update0/4/8/12/16只near选模，主比较last16，parent/两臂last及near_best五权重SHA固定、teacher源不变后才读val真实后段，test不跑。

9287已254 Slurm提交，GPU5090/4CPU/64GB/10min，通过既有NeuralODE/slurm/finetune_horizon.sbatch直接调用canonical driver，FINETUNE_ENTRY=finetune_physics.py、PYTHONFAULTHANDLER=1。真实active例750步完整前反向/一次shadow AdamW/权重保存重载；当前实时RUNNING、两例pool全部门true，尚无预检通过或NN准确声明。后继预检通过才运行teacher_target_pair16，GPU45min，总两作业时间上限55min。指标固定每例全节点/帧RMSE除V150mV或Ca1200nM再病例等权，近502–1000、后1002–2000排除观测锚点；late双场<10%、near≤1.05父及事件/front另核，不据均值称全面成功。

直接证据254:/data1/mhl/PDE 心脏代码2/archive/方法研究/无标签物理约束/记忆物理读出/teacher_target_preflight/{report.json,slurm-9287.out,teacher_preflight.json,teacher_shadow_preflight.pt}（后两项待实际生成）；源唯一内容版本在同项目archive/方法研究/无标签物理约束/源码版本/3e478982b3bd14434eaef4c1fee80b6fd89af5139dda89ce1a11fdf8b5a2e207.py，旧2ac源逐字保留；同实际integrators.py SHA6303337ddd8efbff1822d1ab011f498995ded791afd1f7d3f9611d48298ea964已按内容冻结，未复制整套project。权重/NPZ/日志仅服务器，合并15行teacher量化已覆盖原NeuralODE/results/long_horizon/memory_physics/physics_teacher_quality.csv，SHAad8c1540e55f187d02c69ebadcd7c5f5bea03f649dff5eb25e077a108e4a2884。goal/两分支/开放终点/可延续毫秒学生均未完成。

COMPANION-009实际预检完成：9287最终report completed、slurm EXIT_CODE=0，两case池所有准入门true。active012/s07完整750步、一次shadow AdamW更新52.8952s，峰值12.9091GB；预测/全部参数/梯度finite，clip前梯度范数448.7463。权重tensor逐位和config相同，重复/重载max归一化差1.0252e-5/1.1444e-5（容差.001），RMSE1.2003e-7/1.1940e-7（容差1e-5），全套含重载74.9783s。shadow SHA582183c6e4a1987029a74c61ce8b64dc6ebd1905631301db631d75e8dd36d4c3仅预检，未读真实>1000标签；软件可执行不是精度证据。

9288已通过原wrapper提交主teacher-train，254 GPU5090/4CPU/64GB/45min，2026-11-07T01:45后实时RUNNING；原父5dad和driver3e上传/运行前SHA核对，输出独立teacher_target_pair16/。显式--updates 16 --lr 1e-5 --seed 20261107 --val-case-count 12，teacher_dirs按quiet根目录→replay positive排列，未复用shadow。两臂都fresh父、训练时只near选模、所有模型固定后才后段评分；尚无此NN精度结果。独立聚合核查会复用已有服务器metric_audit入口参数化，保留原版本，不新增本机test或每trial源副本。

数学状态核查9289已通过：254 Slurm CPU1/2GB/2min调用现有tools/project_state.py audit --project cardiac-regional-reduction，输出OK、checked=1/pending=0/failed=False；实际保存并同步的CURRENT_STATE SHA68530078b861dc337892544021c2f4212b5267e97ac7b5a6ba31d15f438aaa21。原状态audit wrapper逐项cmp当前七源与唯一内容版本输出SOURCE_FREEZE_MATCHED；包括本轮driver3e，未复制整套project。日志仅254记忆物理读出/companion_flow_defect/state-audit-9289.out。该核查只证状态schema/当前源保留，不提升预测证据等级。

9290已通过afterok:9288依赖提交，CPU1/2GB/3min，复用服务器observed_cohort_pair12/metric_audit.sbatch首参teacher_target_pair16。旧384fd7a51f78c77b5ef5929dc0592aee6f52985b37d04a4738ee20a87cae6c49与新d3ba1ef259d9fe8e19a44df3a1947a10c85e0b28f6983d6039e86ce46d291989均按内容唯一冻结在源码版本/*.sbatch并cmp；默认原4trial/100行不变，新调用追加本trial5模型/5窗共125行，只写新trial/metric_audit.json与comparison_summary.csv。核每例frame平方平均开方再病例等权、event计数micro F1（0/0保None）、front/firstmiss聚合、五checkpoint与holdout/parent/teacher/源码SHA；不重预测、不重检原事件、不把一致性当准确。只要主作业未completed不读后段或生成假成功，当前依赖待主作业；原100行本机summary待实际核查通过后才覆盖。主9288本轮最后查询RUNNING/6m27s，near-only13/16，尚未有teacher臂与固定后val精度。

下一动作：实时查9288/9290与原report/log；不重提、不改运行依赖。主completed且EXIT0后读取五模型五窗/12val及近窗选择，必须同时报告场误差、front、激活micro F1、首次漏检；保留预设last和near_best不同对象、不后验按late选模。核查通过后只覆盖原memory_physics/comparison_summary.csv为125行量化并核对SHA；权重/预测NPZ/日志保留254，修正主/数学短状态并以Slurm复用state audit。若未过原门不报成功、不继续同配置盲追加更新；下一机制候选才考虑显式CRN推进+h/H有限闭合修正（数学note§5/§8已有UDE原文及限制），不得以物理teacher通过代替Pure目标完成。goal仍active。

A11指标释义补充（独立只读复核，非新增预测结果）：五模型贯穿同12val、五窗左端锚点排除。activation micro-F1=2Σmatched/(Σtrue+Σpred)，−20mV同节点一对一20ms匹配、0/0保持None。first_miss_rate是Σ“窗内有真激活但预测无任何激活的节点”/Σ真激活节点，是首次激活节点覆盖漏检；不等于带20ms容差的事件漏检。first_time_mae_ms亦只比较双方有激活节点的首次时差、没有20ms门，不冒充matched事件MAE。波前权a=min(1,max(|ΔVnorm|/.05,|ΔCanorm|/.02))（2ms邻帧）；每病例sqrt(Σa*归一化误差²/(Σa+1e-12))后病例等权，须连active_fraction解释（全静止权重0给0）。最终须并列后段F1/真预测匹配漏误计数、首次节点漏检/误激活、匹配数加权事件时间MAE、近窗F1、V/Ca front与活动比例。A11没预设数值事件容许退化线，不能事后补造过门线；代码accuracy_checks仅场门。实现NeuralODE/models/long_horizon.py window_metrics/aggregate约106–157行，独立agent仅核源码/元数据，未读未生成future分数。

### NODE-MEMORY-PHYSICS-COMPANION-010 — 同病例完整初态参考的0–10ms复现预检

对应ideas A12，experimental/enabling-result，不提高预测证据。9291通过既有CPU teacher wrapper，Slurm CPU32/16GB/3min、固定val batch020/s00（9231同病例），实际reference_preflight_completed/EXIT_CODE=0。新唯一gen793097f8b7bbfdf80f5d88e36a94ef676ac6813c915003df1bb484472825836a已本机/254核SHA并内容冻结；旧aba7c09a…也逐字保留，仅扩显式--reference-preflight，默认teacher流程不变。9288 driver3e/9290各依赖不含该gen，未改其运行源码。新增helper已由独立agent静审，真实运行不是独立重算，最高experimental。

实际full_init成员dtype=float32、shape[30,915033]，case state[43573,21]，sample原始bytes SHA13ce6fc0dfd41a729d6e3f853fab62ee3271bf3dfcfdd33bfdf24c1042da34ad；原参数float32 SHA0d21d85e27e12a643f8c3eb9a8648232af25566b4aae93f3a85298a29384bac2，graph f0076846…与x_uni逐值相同。原generator7aadd818… .02ms/D.08/V扩散→clip[-100,50]→ionic RK4，全21态500步/含初始501完整端点finite；只读full_init与图，无teacher checkpoint/dictionary加载、无模型更新、无完整初态送预测器。生成6帧0,2,…10ms及full state10先保存/hash，再读原0:6可见两场评分。

量化后两场整窗/逐帧NRMSE均0、最大归一化绝对差0、逐值相同比率V/Ca均1，初始量化逐位一致；分母仍150mV/.0012mM(1200nM)。原float32对已存float16的舍入NRMSE为.0001504654411/.00003789750466比例，即.01504654%/.00378975%；不把此舍入差当动力学误差，也不把量化后零差当无限精度。原<1e-4 RMS/max≤.001/有限/坐标/初始/文件不变门全部true。总14.3791s，输出NPZ SHA20c309e422c11ce3b56a9f2cb200c3928c56fc47934603d1786a3b9afdeacddd、5752442字节，仅254保留。

直接证据254:/data1/mhl/PDE 心脏代码2/archive/方法研究/无标签物理约束/记忆物理读出/reference_preflight/batch020_s00/{report.json,reference_preflight.npz,slurm-9291.out}；唯一源版本archive/方法研究/无标签物理约束/源码版本/793097f8b7bbfdf80f5d88e36a94ef676ac6813c915003df1bb484472825836a.py。只支持该单例0–10ms初态/图/生成器重放，尚未覆盖0–2000、>2000、全部病例或患者；不存在本轮生成的>2k真值或远期NRMSE。下一正式主线应从各自H d172/无H56bb长窗父保留≤2000真实监督，0–500一次初始化、完整状态接续，再研究>2000物理；A11继续按原注册完成，不把更严格短父机制诊断替代研究者目标二。目标整体/开放终点学生仍未完成。

COMPANION-010状态复核9292已OK：saved数学CURRENT_STATE SHA c9e67e5a04c52bde2b5df48ada362b625af234f67461df1e79eec5b8d406b458，project_state checked1/pending0/failedFalse，七当前源SOURCE_FREEZE_MATCHED；真实gen793另按内容冻结。直接日志254记忆物理读出/companion_flow_defect/state-audit-9292.out。A11当前五权重先已固定再unseal，teacher near_best=0、near_only near_best=8；teacher_last近窗V3.536617%/Ca2.788364%已超过父5%相对护栏，后段完整评分仍运行，不能据训练loss下降称精度提升。

### 2026-11-07 开放终点与速度依赖复核（只读，不新增性能结果）

两正式长窗权重由独立agent在254实时stat/sha核对，与索引123/124一致：H /data1/mhl/PDE 心脏代码2/archive/free_window_finetune_20261104/session_001/selected_candidate.pt，1555941字节，SHAd17208abbbe89444788c2466926525c0c84a9a1f3b1daa9df1929ef2ae64ad81；无H（保局部h）/data1/mhl/PDE 心脏代码2/archive/预测模型/长窗口/无H/phase20/plain_target_best.pt，1068717字节，SHA56bbf1831e77220847581cfd24bf0fee0713c5e96cd463becec3741ea98134f4。均合法监督至2000，不能冒称≤1000血缘留出。

现canonical fast_inference.py:246–260虽然内部逐步保留完整state，_forecast每次initial_state(history)、硬编码750帧、每帧两次Heun1ms，只返回场；__call__重新复制history并replay整图。forecast_fast.py:51–52只裁剪固定502–2000输出，不提供>2k或状态续接。故.819s不是现接口已实现开放终点；原普通Pure forecast/advance无终点上限，与此封装分开记录。

已有大步/密集输出失败不重跑：254 archive/性能实验/推理/融合积分/session_001/report.json（SHA c1a6175f1590ca840c023b06d7eb84b18f10a0891dea5aee582fd042288278f5）记录8795 RK4 8/16/32ms+2ms dense；session_006/report.json（SHA a12320e5008c800af801e2a36898ae401854a1774b673a98432858ef8e899cdc）记录8804三val RK4/Heun/RK3/PECE2ms相对原模型场分数恶化约8.13/10.25%、12.53/13.08%、5.07/6.34%、29.62/27.23%，均未过1%相对门；session_007/report.json（SHA2225036b65e65c49320c9060bde2f3af5647d01f2b14b3a9cd6fd942f02664e8）记录8805 Heun4/3ms+2ms二阶dense，12val相对V+1.0811%/Ca+1.5779%也未过1%。session009 Heun1ms全60val亦相对+1.136/+1.250%未过1%，与session012/audited_test90.json的90例后段9.34318%/8.54398%及.819s绝对目标不是同一声明。具体配置失败不证明1ms理论/刚性上限；未来先有新机制或局部误差诊断，不重复大步网格把速度优先于精度。原方法源/日志和90test结果不重写，未新增GPU/模型修改。

### COMPANION-009 完成补充：9288/9290联合验收失败，配置结束

实际scontrol已核9288 COMPLETED/ExitCode0:0，2026-11-07T01:45:59→02:25:51、39m52s；9290 COMPLETED/0:0、2s。全部5个holdout落盘，report completed，两臂各16更新。严格按A11 shortH5dad同父、2个train quiet/positive各8次、12val（固定metadata）、lr1e-5/noise0/1024nodes；真实训练标签/near选模≤1000，额外物理teacher监督1002–2000，输入只0–500且完整h/H连续。所有5权重SHA和teacher不变门在真实val后段评分前固定；未按后段重挑或跑test。原正式H d172/无H56bb及数据不改。

同12val，场NRMSE为每病例全节点×窗口帧RMSE/150mV或1200nM，再病例等权；近502–1000共250帧、后1002–2000共500帧，均排除左锚点。固定last主对照如下，单位百分比：

| 模型 | 近V | 近Ca | 后V | 后Ca | 后激活micro-F1 |
|---|---:|---:|---:|---:|---:|
| parent | 2.585778 | 2.164306 | 32.492726 | 66.628889 | .136882 |
| near-only16 | 2.554930 | 2.281593 | 33.409122 | 65.722161 | .130933 |
| teacher16 | 3.536617 | 2.788364 | 16.092600 | 19.458178 | .168888 |

T last两场仍>10%、近窗两场均超父1.05相对线，联合失败；C last近Ca亦略超5%线且后段失败。近窗预设规则选T update0、C update8；T0后段32.492722/66.628886%（同parent参数、重复数值微差），C8为34.556252/69.553511%，不能据暴露的后段改选last。T last SHA1954d965ecab18261305dc1167f8c08697c57cf7f21c2742e4f7f0c564647081；C last43bd615f41dc75f4ee1cbda7a1768f599269b3fd13d850ad0f08972ad79d9f42，C best8 b2ec2382cd84b5d9a041ec36c105ee5943558e6ec8a354b3bb0761a96364cdd4，T best0 9de24bf57d23b9f2d183c45e8275d5f9eb2f35e4ea49996d5583fd913b1d9210；文件metadata/优化器不同使T0文件SHA不同于原parent，不代表参数训练过。

事件不能反向解释为成功：真事件同为627947，C matched79954/missed547993/false513400/pred593354；T matched65379（更少）/missed562568（更多）/false80904/pred146283。整体F1上升伴随误报大降与召回下降；late首次节点漏检T186893/275070=67.943796%，C1.245501%，分母是病例×真实激活节点，不是事件数。T末500ms真330836事件仅配434、漏330402、误39126，节点漏检97.340557%/F1 .00234344；真实事件及activity仍存在，不是无事件N/A或完整活动恢复。12val中5例late无真激活、7例有；不能按这些分层反换主集合或推普遍失败。late false_activation_rate T.138608/C.993818；T首次时间MAE51.1075ms对C368.7492ms只在双方有激活节点计，不含漏节点，不当matched20ms事件时间MAE。真正匹配数加权late事件MAE P4.658978/C6.399530/T6.681259ms，近窗P2.526738/C2.751601/T2.882069ms。

late活动加权front V/Ca：T14.308403/16.347043%、C23.184832/38.668348%，近窗T4.362186/4.440008%较P3.971574/3.786176%坏；T末窗18.455121/23.255887%。真实activity>0比例late.8066397、末窗.6812108；该权还含Ca/亚阈值V差，不能叫纯电波传播速度指标。近窗F1 T.889357<C.900866/P.901384；所有已存输出field nonfinite_fraction=0，有限不等于稳定/准确。模型forward均约7.2s（未合IO/全部后处理），不作300ms学生或开放终点成绩。

9290核查passed=true，125行=5trial×5模型×5窗；max NRMSE比例差1.3239409568654992e-13，病例覆盖、finite、event计数micro-F1/firstmiss/front、5checkpoint/holdout/parent/source/teacherSHA全通过。仅从已存frame错误/事件摘要独立重聚合，未重跑原预测或原始事件检测，故结论保持experimental，不升级agent-verified；独立agent只读确认上述失败解释、无逆向达标声明。当前字段code/runtime与指标一致性supported，prediction联合failed，患者/不确定性/无限时长未评。

唯一量化交付NeuralODE/results/long_horizon/memory_physics/comparison_summary.csv已由原100行覆盖125行，SHA46eaef3e399157e6b285455e7830ae39e38b51182e99753565dfd253193a1c9f（本机/254一致）；前4trial覆盖保留，无另建结果目录、无NPZ/权重下载。直接证据254记忆物理读出/teacher_target_pair16/{report.json,*_holdout.json,metric_audit.json,comparison_summary.csv,slurm-9288.out,metric-audit-9290.out,*_last.pt,*_near_best.pt}；audit JSON SHA9bcc6d295df21ba73a50914a826d6bfa9a599309e530976be95ade6e3097e181。driver3e、gen793和旧aba等独有源码继续按内容SHA仅254保存；无活跃一次性test/runner需清理。

判读：此2train/12val/16更新配置的额外物理target显著减小场漂移，却同时损害近窗并大量漏激活，未达到目标。结束该配置，不按暴露late续加更新/改门/扩90，原模型保留；不能归因h/H容量或认定所有物理教师方案失败。下一正式工作应对齐已微调H d172/无H56bb、保留≤2000真实监督，在>2000施加物理；任何真物理反馈先过有限耦合步数值/梯度门，受迫q .1ms核查不转移到全21自主积分。完整0–2000重叠与更长独立参考仍GAP，9291只10ms enabling；快版/学生可续推与300ms仍GAP，goal保持active。

本轮收尾：9293已scontrol COMPLETED/0:0，真实保存的数学CURRENT_STATE SHA b8e5392677841112e6d4bccdcdc1ac9a22654c4b052dd2c42c0b0a0b08634b19，project_state OK/checked1/pending0/failedFalse及SOURCE_FREEZE_MATCHED。主CURRENT_STATE11533字节、数学7502字节均在12KiB/300行上限内，原结果区仍仅5份量化CSV，无新test/本机权重/NPZ/重复图片。原未提交tracked改动与本轮开始一致，本轮只动正式gen参考模式、相关工作台记忆与原量化表，未提交Git/取消或修改任何既有作业。进展分类为已完成消融/定位联合验收失败＋参考短重放使能；未完成目标或陷入外部阻塞，goal保持active。

### NODE-MEMORY-PHYSICS-COMPANION-011 — 正式长窗H/无H到3000ms的独立参考诊断（A13运行）

2026-11-07，前一轮进展为A11完成消融/联合失败及A12参考使能，本轮不重复失败配置、直接补开放终点真实评分。ideas A13已事先登记：固定val020/s00，同9231不按未来重选；正式H d17208abbbe89444788c2466926525c0c84a9a1f3b1daa9df1929ef2ae64ad81与无H56bbf1831e77220847581cfd24bf0fee0713c5e96cd463becec3741ea98134f4独立固定预测、0–500输入、502:2:3000共1250帧、无truth导出、完整h/H单次连续推进，不在2000重编码。不把≤1000 short父诊断限制转给目标二；该二正式父合法train监督至2000。

唯一gen已扩参数--reference-end-ms（default10）/--reference-predictions；当前SHA69c57734a8dc4fd3116a7e55fb28b5b6622aff82e9f4f7ad12b386da74ab09bf，本机/254逐SHA一致并内容冻结，旧793/aba等唯一区别源亦保留服务器。forecast_window.py原源63f86fab725e77b51792037d3d8796e37e2cc3b6c3889fdf44fda9fc01517bea亦按内容冻结，源码实际调用不复制。模型/主训练/原metrics源码未改；评分进程配置canonical long_horizon.WINDOWS原五窗+4新窗，不改变文件/其他运行进程。Path列表显式序列化、reference full_init与模型输入分开；两个现有Codex代理只读静审无阻断，score helper由独立代理实现于同一正式gen文件末，不新增test/runner。

9294实际default10软件预检EXIT0，13.6386s、六帧量化逐值相同/501完整端点finite；9295 H、9296无H经原forecast_window.sbatch覆盖5090/4CPU/24G/5min，各EXIT0/finite、1250帧无真值，模型时间25.5459/17.7096s（含初次编码/积分，不含IO/评分/D2H，非300ms指标）。原weights未动。两预测在独立参考/比较前已生成并记录SHA：H NPZ0971d9950453eaad3ac4b0aa8df149239127a92537df49ee4059e7c60c25f5d0、metadata a1dd988158fa31fb1d4056cb336f3836c0e1c755476be83889df4918abc5aa06；无H NPZ0ad07bf5ca310c19fe0fd06d2e2618645e6f2d4745836ac8d8b2bcba606bb8e1、metadata1947f26b4ddbc181c8e3610b95bf1f3fb7c532770b06f029cb512996ae6402db。CPU过程在读full_init之前再次freeze两NPZ/metadata/manifest/权重和边界，参考only角色，不给模型oracle。

9297已CPU32/16G/25min通过原teacher wrapper提交，单case有限独立评分工作；实时状态待下一查询核实。先原float32/.02/D.08/扩散→clip→ionicRK4至2000，prefix hash和报告固定后读原0–2000，原量化后整窗+逐帧两场<1e-4/max≤.001、初始bitwise/图/完整端点finite门保持；失败不续3k。过门沿同一未量化fullstate继续，最终1501帧/150001完整端点，再存单reference_trajectory.npz、prefix与artifact前后hash核对。明确原0–2000 comparison在final3k文件之前发生，只有两模型预测先于其固定；不写从未见真值。

然后canonical9窗评分2模型18量化行，统一ref float16量化、pred原float32不clip；分母150mV/1200nM，field/front/active_fraction/nonfinite、event计数/F1、节点漏检/falseactivation、first time和matched event time分别报告，原500/2000/2500锚只评分不重置。单例不作90test、远期普遍或无限保证；有限与准确分开。原helper independent_metrics.py正在单一入口参数化供后继独立raw物理NRMSE/事件复核（不导入canonical指标）；当前没有远期准确率结论，不扩病例/改父/训练。

直接服务器根：/data1/mhl/PDE 心脏代码2/archive/方法研究/无标签物理约束/记忆物理读出/open_horizon_reference3000/{software_preflight,pure_multi,pure_baseline,reference}/；各自slurm-9294/95/96/97.out、source.sha256/command.sh/预测NPZ/metadata/reference report按原wrapper留254。最终只拟将18行量化和必要PNG沿原memory_physics目录交付；checkpoint/NPZ/full_init不下载、不造第二套绘图副本。唯一src见NeuralODE/scripts/generate_physics_teacher.py及forecast_window.py，所有完成/失败以实时report/log/Slurm为准。

A13独立数值核查事先约定（9297尚在1500ms、无新3k分数）：raw物理NRMSE精确分母150/.0012与canonical FP32 scale=.0012000000569969416往返有舍入差，新open-horizon容差abs(raw−canonical)≤1e-7+5e-7*max(|raw|,|canonical|)，front≤1e-6+5e-7relative；旧teacher固定1e-7不变。event count/节点分母精确，F1 1e-12、time1e-9ms；实际差和tol均输出。此仅数值一致性，绝不放宽10%或其他科学验收；若失败保留原分歧，不按看到分数改门。旧独立greedy给最大匹配计数，新独立DP求最大匹配下最小时间差（不导入canonical），用于正确比较matched时间；工具旧版已按内容SHA冻结，gen69/原指标不动。

9297实时9m16s RUNNING、REFERENCE_STEP1500ms，sample原始SHA13ce6fc0…与A12一致，forecast_sources_admitted_before_reference=true；尚未到2000门。9294的5.75MB短预检NPZ与旧9291逐SHA完全同20c309e4…，后续可在两者terminal后按既有去重规则转成指向唯一原件的服务器引用，保持冻结数据/报告内容哈希，不新增本机副本。

COMPANION-011实际中止补充：9297到2000ms重叠门失败，日志EXIT_CODE=1、report.reference_failed_overlap，738.3509s；尚未生成2002–3000或调用scorer，绝无本轮可信3k参考/真实远期NRMSE。已固定H/无H1250帧模型预测仍完整/finite、未改重跑。原source gate保持：量化整窗V/Ca NRMSE比例3.651169358058398e-5/2.1244013485987627e-4（.003651169%/.021244013%），末帧2.7664255121691223e-5/.00018262410345336428；量化逐值相同比率.9808460192/.9576691410。最大归一化绝对差V.00796875、Ca.19162893295（约1.1953mV/229.9547nM），因此不能简单叫全为舍入噪声。整窗raw32对数据差9.102912665e-5/.0002191952223另列。

失败prefix已唯一保存0–2000的1001帧+2000完整state，artifact实际end_ms=2000（文件名reference_trajectory不代表已3k），352601486字节、SHAa2ded0f6c5a1746d2306b32c8ab9e206bf82db0388b515391253201cf3c8aafc；原生成prefix字节SHA72c52a6486b9898289853273f6b83f81aa6824efb7d86d7b338152a7ea572ef5先于读取对照真值。初始量化/图/模型来源三门真、整窗/逐帧/max三数值门假。按注册停止，不把此artifact作已接纳长真值，不开3k图/独立18行审计，不改阈值。

只读源码排查：原simulate先copy init，step_cells仅按节点写sv不改params/外部状态，gen同split/clip/RK4；端点state与params float32，但原RHS rDY及RK4中间量float64，lap double累加后f32写回，两路径复用同内核，未发现源码级dtype差异。原build_neighbor_map立即将centers/grid统一float64，原main与preflight同k7/k_search24；Python list与float32整数centers差异候选已排除。full_init/params/当前graph哈希与A12一致仅证明当前重建材料；AR-GRAPH001已有KDTree/cKDTree叶大小/环境导致7405节点集差、历史二进制未恢复的证据，不能据当前SHA排除历史图不同。既往仅10ms精确/其他case粗门，没有同本case完整2k精确重放证据。

下一已授权小probe只扫描现失败prefix并重建一次当前原main图，CPU32/16G/3min，无新0–2k积分：定位首差/原门首超界/峰值节点与true/ref值，比较ordered/set邻边、历史直接证据。复用服务器independent_metrics.py新显式replay-diagnose模式（旧e6内容先冻），不新建test/runner或改失败证据；无source/环境根因定论，更不放松原门。默认teacher/open-horizon审计模式保留但目前不运行后者。Renderer新reference/times/trace参数仅本地候选5f8ba406…已静审，未上传/执行，不能据此称图已交付。

A13后继probe真实状态：9298因新独立utility的旧e6 open-horizon分支rows.append漏一个外层}在语法阶段失败，未进入数据/构图；root已承认漏语法核查。只补一字符得utility229003298795b4fa15712d2751ac9a7be3c57fa033bdef30e2fdfbb4158e66ec，旧6c内容冻结不重写。9299 Slurm CPU1/1G/1min ast.parse实际SYNTAX_OK、COMPLETED/0:0（1s，无pyc/新test）；随后9300 CPU32/16G/3min实际诊断completed/passed，13.7801s。A13 gen69/原失败report/NPZ/模型预测均未改。

9300核完整源/报告/partialNPZ/graph/初态SHA前后不变；当前原main重建图耗7.364s、有序行和集合均完全同f007（0变化边，raw neighbor bytes SHA5feab0b3275ed7d493057b90b730ee9c148778fbfdc72777c0a184125d83e356），不另存重复图。原KDTree候选第7/8等距19354节点只标历史排序风险，不能由此认定历史图实际不同。新实测V首量化差14ms/node23656，true−17.421875mV、raw ref−17.4296875、quant ref−17.4375；Ca首差72ms/node22953、true.0008430481mM/quant ref.0008425713。max旧门首失V456ms、Ca736ms；逐帧RMS旧门首失V1570ms、Ca1364ms。当前图未变，因此这些点与当前重建图差无关联。

最大V差1598ms/node22177（90.6,60.45486），true−12.6796875/quant ref−13.875mV；最大Ca差1716ms/node16882（63.2,53.18025），true.00024330616/quant ref.00047326088mM。Ca绝对归一化差>.001涉及1343节点/6265节点帧，max某节点267帧；不能将最大230nM偏差笼统当舍入。量化数据/参考全域min/max完全同：V−80.25..31.421875mV、Ca.0001332759857...001190185546875mM，仅凭范围相同不能断言局部clip或因果。所有已存fields/endstate finite。完整逐帧CSV/重点节点/JSON仅服务器原failed目录replay_diagnosis*，旧reference门仍失败、无3k真值或评分。

历史只读定位：254 archive/architecture_review_20261104/session_001/{graph_audit.json,source/audit.py,source/generator.py}有摘要/原7aad源码、无保存邻边数组；graph report实SHA1ad404468fc78d81d41557088110838dcd1ea210524bf38453d540cec5fe9a3b。diffusion_design_20261104/session_002/source/generator.py也同7aad，不是另一个已证历史生产源。code/DATASET/total_generator_normalize_v9.py实SHA1a66e81cf2b9d4ef9b54565d91c7b8e1749a61180b57f0baf55096c1c64540a2，传导/模板dt.01→.02、线程16→32是已证source差异，原RHS/neighbor未变；没有manifest证明dataset实际用谁。下一按A14已修订0–100ms单短候选/3min，不换门或据拟合反写历史，不直接再跑2k/3k。

### NODE-MEMORY-PHYSICS-COMPANION-012 — 历史步长短候选被拒绝（A14）

2026-11-07。9300终态后，按事先修订的0–100ms/CPU32/16GB/3min执行，不改变任何旧数值门。唯一gen新增reference-only --reference-step-ms，默认.02，teacher从saved=torch.load起逻辑及score helper与gen69保持，原RHS/图/参数不换；当前本机/254 SHA143f8cded72dd584d1655f6541d6d9c5043c3f60b624a7f8eecef85ca73c1e80，旧69内容版本独立留254。9301 Slurm CPU1/1GB/1min AST实际SYNTAX_OK/EXIT0后提交9302。

9302实际数值运行83.426s/EXIT1，0–100ms 51帧、dt.01：量化整窗V/Ca RMSE除150mV/.0012mM为.0016699355191002302/.00047706956928325633（.166993552%/.047706957%），逐值相同比率.9378896717/.9559297154，max归一化差.1787109375/.02622604370117。不满足预设所有量化值相同/原严格门，拒绝本候选，不续2k/3k、不反写dataset历史、不重新选H/无H预测父。不能把本100ms均值与A13整2k均值作同窗因果比较。

直接证据254：记忆物理读出/open_horizon_reference3000/step001_100ms/{report.json,reference_trajectory.npz,slurm-9302.out}；仅0–100ms artifact 21439086字节、SHA2d34465d7aebf491e3febd22d8e8107fa15619059feba47e5a49fca98761df87。A13失败0–2000 artifact及source/旧模型预测完全保留；current generator default源变化须按既有内容版本解释旧manifest，不伪称旧记录遭改写。

独立只读历史调查限定code/DATASET、数据说明与已知归档：本机v7/v9/v10的cpython-314.pyc当前mtime为2026-09-03 18:13:06（服务器对应文件时间不同，非生产时间证据）；v10头为timestamp型，源mtime2026-08-04 02:47:48 UTC、长度36509，与当前源元数据同，pyc SHA585878e00a8b640b4f19c80bd08474c4cee842a9ebce0fa9889dab8c0eac9801。头不含源码content hash，未反序列化或执行。数据README仅配置、旧remote_generator_sha256指7aad，无可用Git生产历史；有限已查目录内未找到生产命令/环境manifest，不宣称全盘不存在。已异步向研究者询问原记录路径，非权限审批；历史source/environment GAP保持，不继续盲参数网格。

### NODE-MEMORY-PHYSICS-COMPANION-013 — 完整h/H窗口状态持久化（A15）

2026-11-07。此为独立接口组件，未替代目标二精度/物理机制。ideas A15已先登记：两个正式父H d172/无H56bb、val020/s00，首次只0–500，以RK4 step1整数毫秒网格连续/500ms分段至3000，固定权重，不输入未来/full_init。只改NeuralODE/scripts/forecast_window.py，旧63f86fab725e77b51792037d3d8796e37e2cc3b6c3889fdf44fda9fc01517bea按内容保留，当前b625942c6b1e32d25ce60e40a016aaf6a66d22c1e57b2645f052bedeb22cfd0f。原predict_at_times逐字不改，默认无state参数走原路径；新state-in/out保存完整packed V/Ca/h/H、绝对时间/父SHA/病例/归一化，恢复不再读或编码历史。独立静审无本范围阻断，不承诺PECE多步导数历史或非整步查询等价。

9303 Slurm AST实际SYNTAX_OK。9304/9305因--wrap默认sh不支持pipefail、9306/9307因sh不能解释printf %q生成的Bash $'...'命令而在进入模型前失败；保留全部日志，非模型/数据失败。改为--wrap直接bash执行已记录的submitted_command.sh，不改模型、查询、资源或source；9309 H/9310无H各5090/4CPU/24GB/5min。每个分配只顺序调用既有forecast_window.sbatch六次：continuous五端点/最终state与五次独立进程500ms状态接续；不同模型分进程、首段编码、后四段不编码、0updates。调度命令记录在archive运行目录，不复制renderer/整套project或活跃源码runner。

9308独立CPU审计命令先Slurm AST实际通过；9311 CPU4/8GB/3min afterok:9309:9310。独立审计不读dataset真值，核父/输入输出state SHA链、来源/time/scaler/观察边界、NPZ无truth、所有已存完整端点finite、末状态对应输出场，逐块V/Ca/h/H与continuous及A13 dense精确端点。物理场分母150/.0012，隐藏态原编码，固定RMS≤1e-5/max≤1e-3，另报逐值相同比率；H只取实际memory_dim，不以padding或细节点平均稀释。manifest改变只接受实际匹配事先服务器内容版本，不为补历史而新造快照。当前待实际结果；代码能接续不等于远期准确/内部每个RK4 stage finite/可持续300ms学生。

直接证据根254 /data1/mhl/PDE 心脏代码2/archive/方法研究/无标签物理约束/记忆物理读出/stateful_windows3000/；{pure_multi,pure_baseline}/{continuous,step1000,step1500,step2000,step2500,step3000}/，各预测/state/metadata/manifest/command/slurm状态均只254，独立audit_python_command.txt与hash、原AST/失败/成功日志留archive。最终量化核过才沿原memory_physics目录增加一份CSV，无本机权重/NPZ/图片副本。

COMPANION-013实际完成：9309 H COMPLETED/0:0、71s，9310无H COMPLETED/0:0、55s，9311独立CPU COMPLETED/0:0、4s。审计582个来源/边界/已存端点/时轴/完整状态门全真，67行比较全过预设门：2分支×5端点×2场×3对照=60，最终H分支V/Ca/h/H四块及无H V/Ca/h三块共7。H实际132×24=3168值、h实际43573×64=2788672值，不以padding平均；无H H为N/A。只核5端点而非1250帧全轨迹，完整h/H只在3000末态与continuous末态对比，中间state文件核finite/来源/时间/输出场一致，不声称每个内部RK4 stage有限。

最大跨行RMS3.2849827145728734e-6、max4.673004150390625e-5均来自H分支末态h原编码，不是场NRMSE。H的3000端点segmented/continuous物理场RMS比例V1.1049357163e-6/Ca1.2089257879e-6，max5.7220458984e-6/6.9849193096e-6；末H原编码RMS4.4845314681e-8/max4.1723251343e-7。H明显非逐值相等（末h相等比例.04788946、H .52683081），不得叫bitwise通过。无H本次所有比较行数值差0/相等比例1；脚本比较float64转换后数值，不是字节级检查。独立代理SSH只读实际命令/CSV/report核sha、分块/计数/容差和scope，未发现阻断、不升级证据等级。

RTX5090纯模型计时（同步，0 warmup，含首次编码/积分，不含IO、重载、评分、D2H）：H continuous25.118019s；5窗口5.516993/5.106576/5.125714/5.180725/5.214706s，后四次不编码。无H continuous17.264703s；3.734892/3.634563/3.814209/3.704211/3.615932s。均远于约300ms，不能把进程接续计时称毫秒学生。只证明固定两父/本case/网格保存恢复可续，A13/A14无可信>2k参考的失败仍保持，目标和GAP-OPEN-HORIZON未完成。

独立命令SHA9af095225b38bf3809cf58950bcc185931454f84c3f2e6328d5a8aa0a0420472；CSV9ae66e59f50766cc6ab74f434283f238d30a9f066c6ca60a0cfa2cbdbd1c0550；全报告8161c6b62d618f94eeebcbce30d0a5aa0ea07f7c64852cbd3dbba7f46c486afc。唯一量化CSV已下载到原NeuralODE/results/long_horizon/memory_physics/stateful_window_consistency.csv并核同SHA，结果目录只6份CSV。state/预测NPZ/manifest/report/日志保留254，不下载或复制project/renderer。正式模型父和训练源码未改，forecast b625唯一版本在254内容冻结。

源码整洁收尾：未执行的3k reference renderer候选5f8ba406f0049c8799445fa7d623c7a59560251048cbde51215a206146f33c8f，仅按独有内容保留254源码版本并核SHA。因3k真值门失败没有实际绘图，已将本机canonical generate_visualizations.py精确恢复为本轮修改前867562a4e55b5fb4dd5da237ccae302b46ad21e4e7a03574a1e044bff042b9b5（服务器既有同版，包含原用户未提交改动，非git checkout），两者核同SHA；未动正式图片/原数据/权重。以后真有接纳长参考再从唯一内容版继续验证，不把未执行候选留为活跃功能或宣称已交付。

已结束9291/9294短预检的reference_preflight.npz在254逐SHA及cmp全同20c309e422c11ce3b56a9f2cb200c3928c56fc47934603d1786a3b9afdeacddd（5752442字节），按既有去重授权将open_horizon_reference3000/software_preflight/同名重复文件替换为指向reference_preflight/batch020_s00唯一原件的symlink，前后SHA不变、历史路径可读、报告不重写。映射追加archive/整理记录/重复文件清理.csv。此为存储整理，不提高任何科学结论。

最终9312数学工作台真实保存状态audit已COMPLETED/0:0：project_state OK、checked1/pending0/failedFalse、SOURCE_FREEZE_MATCHED，实际CURRENT_STATE SHA fdf29a45545091f5f4be719f8ac6b4a30160e1b1fa07667448b0973b95f73e9b。主短状态12021字节、数学7724字节，均在12KiB/300行内；forecast b625/gen143/renderer867本机与254同SHA，七个原模型/训练/metrics源与服务器唯一内容版一致。结果区仅6CSV，state/权重/NPZ未下载；所有本轮新作业已terminal，旧7186_2仍RUNNING且未改。进展是历史候选拒绝与可延续接口partial-result，非远期精度/物理改进/毫秒学生达标；goal保持active。

### NODE-MEMORY-PHYSICS-COMPANION-014 — 全21态物理反馈与h/H闭包的20ms机制预检（A16）

2026-11-07，本轮前一goal turn是已验证接口修复/新证据：A15两分支接续通过，而远期精度及可持续300ms学生未完成。本轮不重复短H残差/A11，先检验新混合物理教师的反馈数值机制，既有正式长窗H d172/无H56bb及≤2k真实监督保留。新物理可见RHS替代原Pure场RHS，零闭包对应CRN，不能称原Pure无损扩展或仍是同一教师；尚无学习收益。

事先ideas A16登记全部方程/数据/预算/停止门。固定train012/s07（此前A9/A11已有train未来活动/准入开发暴露），q500来自原已冻结replay_state500、train-only52模板q0+actual0自主重放过去，再用actual500两场；不读query full_init/teacher未来字段。h/H由各自正式长窗父仅0–500编码。新CoupledCRNStep每步先D=.08扩散和原Vclip，再从物理场+旧h/H算隐藏Euler率与1+.1tanh(linear[V,Ca,h,H])，同一gCaL系数固定于ionic RK4四stage且不detach，联动V/Ca/Fn及相关门控。q中间double/端点float32，末可见场来自q，NN两场导数弃用；这是联合分裂近似，不是全21态+h/H共同RK4。g是受限现象学闭包，不是识别到临床离子参数；物理一致性只对应声明的修改方程，不自证原固定g的CRN或长期准确。

唯一源码NeuralODE/models/crn_physics.py由d53改为dcb1913613bac53e474b795666550aec2f51500eed0446852bcf5281e5f9b216，旧None路径/companion/readout逐字保留；NeuralODE/scripts/finetune_physics.py只加coupled-preflight、参数及main早返回，旧模式函数/移除新增分支后的legacy main逐字不变。最终当前9ff3ae0ca61b6ce26d4aed38ab2d707fe1413961efb51c09103f5bdb34e64b0b，独立静审当前两父无阻断，补了510ms模型/闭包逐张量核对及两份参考时轴/哈希。旧3e/d53与新9ff/dcb仅254源码版本按内容冻结，不复制project/test/renderer，不改变7186依赖的pure/trainer源码。

9313/9315/9321 CPU Slurm语法实际过；9323 canonical新driver+port AST实际SYNTAX_OK。9314 CPU32/3min已TIMEOUT/0:15、3m17s，来源/坐标/初态及128点old/new默认RHS/受迫companion数值相同、g=1=default门全真，但未留下参考。9316 CPU4/5min同源同初态也TIMEOUT/0:15、5m17s：粗.02完整20ms125.731s/1001端点finite/clip0、浓度正；细.01至12ms，原合并命令末尾才保存，故不能把日志进展当参考artifact成功。原wrapper在信号收尾打印EXIT_CODE=0，终态以实际scontrol TIMEOUT为准。两次完整参考已分配126.2 CPU分钟（含收尾），不能用新上限抵消旧消耗。

有限性能定位：9317通用wrapper未预置NUMBA线程上限，reload配置出错，未进预测；改用既有物理wrapper的9318完成，原q500实际10步线程1/4各.337304/.245688秒每步，末态数值差0。9319/9320两独立进程0.4ms同初态35208个subnormal值，flush false/true耗5.1363/5.0340s，仅约2%差，不支持大幅瓶颈解释，未采用该环境改变。该候选API仅据PyTorch官方set_flush_denormal文档核实（https://docs.pytorch.org/docs/stable/generated/torch.set_flush_denormal.html）；实际性能判断来自本机作业，不把论坛经验当项目结论。所有profile只执行代价，不是精度证明。

原合并执行按停止规则结束后，经独立代理评审做一次有依据的执行结构修复，非新数学方法：每dt单独4CPU/16GB/5min串行即时落盘，新增上限40 CPU分钟（与已花126.2、其他profile/AST分开记），不缩20ms/21态或改任何误差门。stage coarse只保存initial一次及10帧state_dt002，fine只读同一initial并独立raw/actual500字节核对，再保存10帧state_dt001；不从coarse末态重启。统一report先numerically_completed_pending_slurm，实际Slurm状态及输入/两artifact/source/coords/timeaxis全核后另CPU准入才completed。若这轮stage再超时/数值失败，保留partial停止，不再自动延时或更细拆分。

9322 coarse已scontrol COMPLETED/0:0、2m22s，原20ms127.202s、1001完整端点finite/clip0，NPZ SHA486cb3ffbeba0e1e2b87826867edd0f44b559a2c12ac982b5f2b1d32e341aa0e，已保留真实controller快照；只作参考生成的train502–520描述性差V6.6929812393e-5/Ca.0001501196930比例（固定150mV/.0012mM），非Pure误差或long精度。9324细步正在运行，9325准入命令AST已过；尚无完整reference/GPU/new模型精度结果。

待参考真实准入才H先GPU5090/4CPU/64G/15min，H数值链过才无H独立同预算：zero单步同port及h/H独立性，.02/.01全20ms对原Numba21分量、隐藏步细化，固定active反馈、510完整state/q恢复、三预测freeze后train251:261评分、local2ms FD、full20ms leaf h/H梯度/一次shadow+重载。完整门/归一化/全预算以ideas A16为准；梯度未穿观察器，shadow不作训练父。只证明机制使能，不是无标签收益、两分支/90test精度或毫秒速度。新增离线物理成本必须单列。

直接服务器根：/data1/mhl/PDE 心脏代码2/archive/方法研究/无标签物理约束/记忆物理读出/coupled_physics_preflight20ms/；reference/{reference_stage_command.txt,reference_dt002.npz,reference_dt001.npz,report_dt002.json,report_dt001.json,report.json,admission_command.txt}及各真实日志/源hash/controller记录。未成功的原prepared/命令仍在同目录，不重写旧失败记录。所有NPZ/全状态/影子权重只254，当前尚不下载或新增结果图片。

COMPANION-014实际完成/失败定位：9324 fine已COMPLETED/0:0、4m28s，.01全20ms253.5985s/2001完整端点finite/clip0，NPZ SHA52546f04cd15c63ef9ab578a1a0dd4dcb4f7084b30f6273a3daad2eeb0f52c8c。9326独立准入CPU1s COMPLETED0，源码/输入/两时轴/初态字节及coarse/fine完成快照门全真；统一参考report SHA9c674d121ac17721972a026c6fd96f403d48d0805b29b79d225005301dd32640。两成功stage实际27.3333 CPU分钟，加此前两个timeout合计153.5333（不含profile/AST）；不把新增预算当总耗费。源/旧failed/prepared及唯一两NPZ留254，无完整project复制。

新的原Numba粗细比较不满足A16原局部数值门：V peak t520/node32728（88.4,76.04332），.02值−24.6680393219mV/.01值−28.1525497437mV，max/150=.02323006947835；CRN物理Na失活h门peak t518/node32732（90,76.04332），.3737170100/.4278527498，max差.05413573980331。该CRN_h与学习的local h/region H完全不同。两point的initial500可见reset V移动仅约.0035/.0040mV；这些观测不能将差异直接归因初始化或容量。

9327 Slurm独立raw证书已COMPLETED0/1s：两dt在同保存时刻/同节点/同分母、全部hash一致。若port各自距其对应Numba max≤.001，则反三角不等式给port coarse−fine max至少V.02123006948、CRN_h .05213573980，均>.01，故原A16三门不能同时通过。全场RMS很小（V.0001414110，最大分量CRN_m .0003163986）不消除该局部max矛盾；超过参考可兼容gap .012的V节点帧18/435730、CRN_h 56/435730，不能说全场均值失败。旧A16据此停止，不启动必败GPU链，不调整阈值/缩窗。等级partial-result/proof-draft的受限失效定位，不是10%预测指标失败、Pure代码错、学习h/H容量反例、连续CRN无解或所有积分器不可用。

证书SHAff00b9b299a6737a4e339e0eda5e57c582680644271f9de44d6d4fdea881506e，21行CSV SHA f024fd8ffcfa0e77a1cba509a0fbfbc72dacb0f20e02a2c9c03da985296e609d，已沿原memory_physics交付coupled_physics_resolution.csv并核同SHA。原.01参考/9ff原合同源码/全部失败证据保留。后继A17是估计对象明确变弱后的独立固定map对照，不冒认A16通过或历史dataset由该源精确产生；两代理均核推理并强调此区分。

### NODE-MEMORY-PHYSICS-COMPANION-015 — 固定当前Numba .02映射的两分支耦合软件链（A17）

2026-11-07。唯一改driver新增generator-map-preflight，当前0ffe6c0808e9234910bcbe6249f12d5e59dad9358d1734f553fb4cd78285566c，port仍dcb19136…；旧A16默认False两dt/原resolution门保留。新mode声明weaker_estimand/A16_failed_retained/not_historical/not_accuracy，核FF00证书、refSHA及两source artifact一致且结束后复核。只跑固定.02，与对应原Numba逐21分量原RMS≤1e-4/max≤.001不变；fine数组只在证书/时轴/源上下文，不伪造fine预测或分辨率通过。原3e/d53/9ff/0ffe/dcb科学内容版只254各唯一份；原formal Pure两父/forecast CLI/renderer未改变，旧模式全文不动。

先9328 Slurm AST实际SYNTAX_OK，再H9329/无H9330各5090/4CPU/64GB/15min上限，顺序按H链过才无H；两者最终controller均COMPLETED/0:0。固定train012/s07、各自d172/56bb长窗父、同0–500观察和train-only52初态prior，真实标签仅预测冻结后读取502–520十帧；训练父本已合法监督≤2000，不能称短标签时间留出。新混合物理教师替换场RHS、保留学得h/H供闭包；不是原Pure微调结果或已部署预测服务。新物理q21必须随state共同保存，A15普通forecast_window只导出原Pure packed state，不可直接当新组件接口。

实际全链：原Numba同dt全21态门、零头同port单步及对h/H独立性、初始/每.1ms块域门、非零active反馈、510ms完整model/head/state/q来源和保存恢复、冻结后真实GT短程评分、2ms FD、完整20ms叶初态h/H反向、一次shadow AdamW和model/head/state/q重载小步、父/reference/cert/源码/预测前后hash全部通过。只核.1ms块完整端点及2ms域采样，非每RK4内部stage；输入观察器未在梯度图中。source环境同/opt/miniconda3 Python3.13、已记录Torch2.11.0+cu130，GPU类型由实际Slurm rt5090资源确认，非物理/临床认证。

H/noH本软件预检总时间241.6438/237.8435s（不含入口前数据准备，含多次前向/核查/backward，绝非单次推理时延）。完整20ms前反向156.3760/154.9459s、峰显存9.3103/8.7508GB。head bias FD eps.01，H analytic.0006956070428714/numerical.0006955789782909、差2.80646e-8；无H .0006956121651456/.0006955803430825、差3.18221e-8，过原abs+5%门。动态参数/head/初始h/H梯度有限且非零，无H H=N/A；真实训练标签20ms仅作软件loss，非无标签收益。影子一步model1e-6/head1e-3，更新后权重与旧轨迹state只验重载，绝不作正式训练父。

独立9333 CPU4/4GB/2min实际COMPLETED0、3s：原始mV/mM NumPy重算两分支×pure/zero/active六场行，分母150mV/.0012mM，43573节点×10帧，最高与报告差5.39932681898e-17 fraction；zero21态对原Numba逐分量RMS/max的42行最高差1.66825785940e-20，过预设1e-12数值一致性。两分支zero两场和完整21态值完全相同，是共同物理骨架而非两次独立精度成功。active−zero归一化RMS H2.61632344431e-5/无H2.61151490582e-5，与报告一致。审核源/父/manifest/旧SHA唯一版/ref/cert/前后hash及弱合同均过；未独立重跑梯度或恢复，证据不升级agent-verified。

单train病例502–520描述性NRMSE百分数：H Pure V.44962037/Ca.41314686，zero .00669468/.01501203，active .00750842/.01499360；无H Pure .47650002/.39239409，共同zero同上，active .00753457/.01500025。均先整块物理RMSE/固定分母；不当90例/500–2000结论。相对zero，active V略差而Ca微降，不证明h/H闭包带来一致精度收益；主要精度差来自已知物理及额外0ms全态训练先验，不能与原Pure不同信息预算作单因素归因。20ms内更准不等于长期稳定或准确，尚无teacher池近/late<1%+活动F1≥.95或300ms学生验收。

实际证据254 coupled_physics_preflight20ms/generator_map/{pure_multi,pure_baseline}/内报告/预测/全状态/梯度摘要/影子/命令/manifest/controller及logs。H report SHA102d0ce8f0b25bbfb3c65d410f16e8bfc24fa2c2569f4e5871cf964e413d7700；无H a4cd60d2779997d223e88a221f2607123052f6a2e3aefa47775272ed28b91e67。独立命令SHAcd0999a0c94d92b2a9e989a190c7af8175c5b61d121f462afdd4227bdb90da0c，audit_report f80fd267ebd36642127f337c7e89e67f7d439cb8b4b1511eb6848349d9432261，6行CSV098ff51d564340eedcef4df1a7fb1f0d16c1e03a96a2cfa359bd3e4292e50b7d，42行CSV a2ddbbfdf4d12d83b3fad8c13c87d265085dad9afde8659e7282d0844b1c79b9。只将这两量化表沿原memory_physics交付并核同SHA，没有下载weights/state/NPZ或造图副本。两shadow实文件SHA/大小已核并追加服务器文件索引，status=server_only_shadow_not_training_parent，物理预测源仍正式父，未自动替换或追加训练。

### NODE-MEMORY-PHYSICS-COMPANION-016 — 已有训练先验原始精度与FP16中心覆盖（A18）

2026-11-07。本轮不改A17输入/模型或生成器默认，所有新增计算通过254 Slurm。来源静审定位旧producer /data1/mhl/PDE 心脏代码2/archive/free_window_methods_20261103/session_019/source/initial_state_audit.py，SHA e9a7b8efdf8eebbaec4c1bb319f02ab2746e838b2ff72a942575b6b7fb1cdd84：从train000/s00原float32 full_init提取52个unique全21态，observed_keys取对应实际FP16观测反量化值；raw full_state包括V0/Ca0及19隐量，无均值/再量化。旧8695在另30train019、1307190节点全21精确匹配，只能支持有限初始模板族，不证500ms/general/临床可识别性。字典8b32cc4a…始终未改。

9331只读过去审计report.completed，固定train012/s07，43573节点，52个可见key唯一、全精确命中、key距离max0。模板raw0重新量化两场均全等observed0；中心硬覆盖会移动全部43573个本已量化相容的值，V RMS.0280808899mV/max.0292129517mV，Ca RMS.0608859020nM/max.1185981091nM，分别除150mV/1200nM后RMS比例.000187205933/.000050738252。当前gen143的actual0中心覆盖主动丢弃了训练先验已有的可见精度，但仅此不能推断长期改善。

复用原B replay_state500、未重放或读>500：raw500两场重新量化能等于观测的比例V27416/43573=.62919698、Ca29353/43573=.67365111；中心覆盖分别移动27415/29348个已经相容量化值。全场移动RMS V.0384690743mV、Ca.6635513342nM，max2.4701538086mV/127.5520481nM。不能把其余不相容值保留或全部raw500当真值；0ms有限字典也不能直接用于500ms。原始replay artifactSHA f612138507820906cdf20fb2676a7ea660e71694ba357786810e7d63e5c74b74，旧B report28adee32…未改变。

按事先卡片再做9332 CPU4/8GB/3min 0→2ms配对，各100个原.02步/101完整端点，source/coords/key/同19态/finite门均真，两个输出各先落盘freeze后才读实际2ms作评分。输入仅0ms可见场查train-only模板，不读query full_init，标签2ms位于全任务已可用的0–500历史内，因此是初始化诊断，绝非500ms后forecast测试。唯一因素为raw模板V0/Ca0对FP16代表值中心，未同时改500ms校正；两臂每个完整端点finite、源码和artifact前后SHA不变。

结果单帧原43573节点：template_raw物理V RMSE .02764528469mV、Ca .02196048147nM（NRMSE比例.0001843018979/.00001830040123）；center V.05383889578mV、Ca .05692175281nM（.0003589259719/.00004743479401）。分母固定150mV/1200nM，物理输出不裁剪。按原FP16格式重新量化后，raw两场重现率均100%/量化NRMSE0；center V重现.07929222225、Ca.98331535584，量化NRMSE比例.0003980424186/.00002550423729。物理分数和保存格式重现分开，不能将重新量化0误当无量化物理误差0；更不能由2ms结果称500/2000以后已改善或修复A13原始full_init重放缺口。

直接证据254 coupled_physics_preflight20ms/quantization_initialization/{quantization_command.txt,paired2ms_command.txt,report.json,paired2ms_report.json,template_raw_2ms.npz,observed_center_2ms.npz,slurm-9331.out,paired-9332.out}。9331/9332最终report.completed及程序成功退出可读，当前controller历史已过期，不补造COMPLETED/0快照。报告SHA分别36fbd6ef0e70d9b61e9837c503e28c2cf1d53554c46f9dd8e51c4e7d5acca648、199c41127367dc20f88aca91fc60451173b22d2fa3a0e898ee74c473f6af1302；raw2 NPZ3cf566d5256976e368b381104b4e5d783bdf951e2add1af821eee451477de789、center2 NPZ50e8b7d61f6a70cd4c6b8553cb367f524dcb9ceea8384ee0ae88e89bdb2c947b均只服务器。4行quantization CSV SHA4e60e610933ed9e0cdddc77f85d98df5c12c74d5b8c1a7578e8b9570b64619e8，4行paired CSV fccb79199cc3c0d7bb7c490ad54295a87d5da15d3a6c12f3143625269455b0ff，已核同SHA沿原memory_physics交付。当前canonical gen143默认仍point0/point500，未将未验的长传播策略直接上线。

后继真正可证伪工作：先核计算成本/优化并保持同dt数值门，再比较raw0与center0在同500ms策略下对过去重放及≤2k实际场/事件的影响，不同时改变初始化、500校正、gCA cap或标签覆盖。若将phys轨迹给Pure作target，标额外训练先验/合成监督；正式Pure仍各自long父与≤2k实标签，快学生/远期真实参考独立验收。此处证据等级experimental/受限失效定位，不因两微实验或存储整理提升到长期精度认证。

本轮收尾9334已实际scontrol COMPLETED/0:0、1s：数学CURRENT_STATE audit OK/checked1/pending0/failedFalse，SHA6b41bb7be8a18549fc69ae4c78c32fc2ea7bb80799ad76ba3c3777b33b05188f，SOURCE_FREEZE_MATCHED。主/数学短状态12076/8021字节均在12KiB/300行内；五个当前源portdcb/driver0ffe/gen143/forecastb625/renderer867本机与254逐SHA相同，七个基础源有服务器唯一内容版。新产物只将五份量化CSV放入原memory_physics目录（总11CSV），正式图/数据/父权重未改，没有新test/本机checkpoint/NPZ或project副本，两个影子权重索引明确server-only/不可训练父。所有本轮作业已终态或句柄过期且计算产物完成；旧7186_2仍RUNNING、既有pending未改，未Git提交。

进展归类为A16受限数值门失效定位＋A17两分支固定map可训练组件和独立复算＋A18初始化精度因果小对照。没有长窗精度/物理闭包收益/300ms学生完整结论，goal保持active，不将历史source缺口改写为已解决。下轮先评估计算成本/必要的同map实现优化，再考虑raw0在同500ms策略下的过去及≤2k场/事件验证；不重做本轮已通过短检查或追逐已失败阈值。

### NODE-MEMORY-PHYSICS-COMPANION-017 — 同离散map编译与初始化长窗准入（A19）

2026-11-07预登记见ideas A19。A17单次20ms eager约25s，直接两臂0→2k预计约80min，超过15min上限，故先核同map实现成本再开长配对。CRN当前68976e3ea1b39295d265106128ac268d928b99fd723e10c2a3b74ee761d12473，仅提取原Coupled四stage至CRNPhysics.ionic_step；gen3b343a14ce787edc609ecc9921be795315c29ca1f2a8aa8f0948206b33a062e1新增compiled-map-preflight/map-reference早退，原Numba/default逻辑保留。旧dcb/gen143均服务器唯一内容版，不能因候选当前hash不同改写旧参考report。

独立静审确认实际D/lap/clip/float32端点、double离子stage/单位系数，以及原同dt21分量RMS/norm≤1e-4、max/norm≤.001门；不声明bitwise NumBa或连续CRN收敛。9335/9336两个CPU1/1GB/1min辅助AST核查因root审计表达式分别错认next_q名称、ionic元组赋值而StopIteration，均FAILED/1（各约1s），不是候选源运行失败；原命令/日志/controller快照保留，不隐去或据此评价模型。改正核查表达式后9337实际COMPLETED/0、语法过，删除新helper并回填旧step后的其它AST逐字结构相同；该检查不单独证明新helper数值，实际旧dcb单步门由GPU承担。

9338已提交并RUNNING：5090/4CPU/64GB/15min，同train012/s07与A16原q500/NumBa.02参考，完整1000步至520ms、10帧全21态，逐完整端点finite/浓度/gate及原clip记录；exp-tail仅2ms采样。计时包括D/clip/ionic/监测/样本堆叠，cold另计；两臂200000步+cold+60s预留严格<900才eligible。源与命令/环境/输出均在254记忆物理读出/compiled_map_initialization/preflight/；尚待数值/编译/预算实测，未开2k配对。仅纯物理baseline，不含h/H/NN/可学习闭包，不能当混合教师/学生速度。后续两臂公平界与原1%/.95门不变；A16分辨率失败、A13历史源缺口以及正式两Pure/开放窗口快学生目标仍保留。

A19预检9338已实测COMPLETED/0:0、Slurm74s（程序68.272123s），controller快照已及时保存。冻结source3b34/689及实际旧dcb refactor三门全真；1001完整端点finite/浓度/门控域过，10帧21分量eager↔NumBa、compiled↔NumBa、compiled↔eager共63行全部过原1e-4/.001门。实际Torch2.11.0+cu130/NumPy2.4.2/RTX5090，未用autocast，fullgraph/dynamicFalse/default mode，compile_threads2。eager完整loop23.618006384s、compiled1.864836492s，1000步同监测/采样范围的一次计时，speedup12.664920753；冷编译含首次trace/codegen/ionic41.532540973s另列。不得把1.86s当最终NN推理或省略cold的端到端时延；本轮没有计量h/H/闭包成本。

预测两臂共200000步372.967298s+cold41.532541s+60s IO/评分预留=474.499839302s<900，eligible=true；仅20ms外推，不是长跑已完成，后续仍受15min实际硬上限。A16分辨率失败与指数尾扩展保留：2ms域样本exp>60约.019–.021、max约276，物理port非原表达式处处逐值相同；同dt数值门未因此放宽。新source将保留这次完整证据后才加同引擎raw0/center0长配对模式，不改变原1%/.95 teacher门。

直接证据254 compiled_map_initialization/preflight/report.json SHA cf9cd3985e482cf42c512f61aeb95d97761fed8443a1e4894d7d6ac2a7c6c8ba；63行compiled_map_checks.csv a16403ca4019a2aacd81bc651330f511c4d8b50519598eb35ff6658c78809382；实际20ms NPZ0ed579299a70b9991d0f46c18af8faf7171ef35e7fd1975f2903912ded6fe7e9只254；submission_command.txt f1307dd277c33d1403bc18200262dd835ac2a9e2eb3aaffd2d417a7384f93423；slurm_completed.txt 78c71072afe5295eb88d4f4373e2d2bca1e9019636ef888c442f89fcf14a923d。独立原始NumPy重算另在审，不能将静审或程序自报升级独立数值认证。此结果是受限计算使能，无新长期准确性/学习收益结论。

A19独立原始量化9341实际COMPLETED/0、2s，审计status=passed：显式固定21尺度[150]+[1]*15+[15,150,.0012,2,2]，NumPy从NPZ重算63行RMS/max，与原CSV最大差1.6682578593969462e-20≤1e-12；保存的eager/compiled全21态逐值完全相同（physical max0）。核旧dcb单步三门的冻结metadata、源/manifest/版本3b34归属、参考/输入/产物SHA、预算474.499839s与eligible一致；未独立重跑GPU refactor/domain/计时，不据此提高整体物理认证等级。9339由于np.bool_ JSON序列化、9340由于Slurm ExitCode字段后空格/换行假设导致报告/状态解析失败；两次原命令/日志/终态及9340failed report在服务器按SHA保留，未改任何数值门/producer，三次CSV相同，不当模型或数值失败。

最终audit_command.txt SHA a71b8f05f17a56e394b153a1dbde25dfcc3dd78444461e79d350632e74e65058，audit_report.json 8f05adb0cc21cc9cc0af3bb42f8533a278b389950017edd8255f5e9b50221ce0，independent_numerics.csv bf01fc46465420f58bdff6db19fdbaacd33702f190f38fca7fb78142e3f9b93c，audit_slurm_completed.txt 0b2db9ff3f982272a08648d1f8b1839070bb6a988ed2fbc582555db99fcf2208。仅该CSV下载至原NeuralODE/results/long_horizon/memory_physics/compiled_map_numerics.csv并核SHA相同；本机未下载报告、NPZ、权重或编译cache。下一同引擎pair源在准备，尚无2k初始化对照结果。

A19长窗配对9343实际COMPLETED/0:0、Slurm6m49，程序402.961593s，物理四phase loops合374.134939s、转移/写盘/哈希2.104334s、评分及旧B比较18.531389s。FX graph cache hit1、first call5.555241s；async编译cache另有命中/未命中，不能称全层cache无编译。单病例train batch012/s07、43573节点；同次52prior查找、同19初态、同图/D/.02参数/端点float32与离子float64，同actual500两场重置后保留各自19态。两past各完整25001端点/251帧；raw window V.0102048568%/Ca.0425191865%、500单帧.0194823287%/.0519683641%；point window.0672864226%/.0531288273%、500单帧.0261358058%/.0551995450%，均过原<1%门。500后的q全部连续开环，双方NPZ及SHA冻结后才读未来GT，未读query full_init/未训练NN。

独立9345 CPU4/4GB/3min实际COMPLETED/0、28s，按f32 min[-100,0]/scale[150,.0012]先编码，再f64差，10行两场NRMSE与canonical最大差0；原物理f64差除数学150mV/.0012mM旁路最大差5.99099610199e-10 fraction，仅舍入不改门。独立重算激活/复极counts/F1/匹配时差、front/activity/firstmiss；past251/500误差差≤7.67e-16，直接从past-before-reset与future-state500确认共同actual V/Ca与各自19态逐值保留。初始19未单独存两份，按共同dict重建及冻结source/prod same19门核，不误称直接双q0实文件比较。源/版本、时轴、输入/产物前后hash及旧B750帧外部差皆过；全内部端点domain仍为producer记录，未独立重积分或升级物理认证。

本次同编译引擎单train控制结果（NRMSE百分数=病例内节点×预测帧RMSE/150mV或1200nM，case=1，无跨例聚合）：near502–1000 raw V.111889314/Ca.309347280，point.492875107/.552303654；late1002–2000 raw.164734914/.239570763、激活F1.998001229，对point.482953332/.993035932、F1.994110669。raw1002–1500 .172489026/.312386356、1502–2000 .156597318/.131160457；point对应.642310338/1.357980664、.232218155/.357951454。原teacher near/late两场<1%+活动F1≥.95两臂各自通过；point中窗Ca仍>1%，不能由聚合过线宣称每子窗过。仅支持当前同引擎初始化调整影响及改善该例，不能当h/H/Pure微调收益、一般隐态识别/临床能力或>2000准确。该例过去可见量重置相同，因此影响通过各自演化后的隐物理态延续；不将19态数量归给学习h/H。

新point0与旧原NumBa B全750帧RMS/norm V.000266809729/Ca.000355595528，但max/norm .0974487877/.2333649415（约14.62mV/280nM）。20ms数值过门不能推出2k处处等价；只把旧B作外部对照，raw初始化因果比较仅本次两臂。A16分辨率失败、历史source/环境GAP均保留，未因新平均分数好而改为已修复。

直接证据254 compiled_map_initialization/pair/：report62345137c453ce511ef50dc5c1f07dd39e89bf3b1e6122a4f9ea04931a181300；teacher_metrics3351d4a9024b4ec6131bdbce502070808597059cfd8d98146bd422f4d3711be5；raw0_teacher caed2ff2d77f5541977e4bd23167462134c0199fb9220aae8055aa898e9ca0e8；point0_teacher aefceb9c41db15c1aaf75148cbebeb6610cf6279458ddd386472df9b9a9fbd4b；past raw e21bf61cb988bd06b2444b403a93ebaad6db74e13345809ffaf157d44bb2f8fa、point2c8398f7a0d044b2ab994e865bf5f4395a4aad3ce42bd1bdf736b4283f1aaf1e；slurm_completed b3cd18900f3f836037e297aaf9e2ac23bd61928edf977494e36b67a0709f9419。9345 audit命令a165f237f8b604b79244e43515b5d003184d646664998b10430bc5c35a7e179e，报告57a84bbaacadb0482b3e2099f689d65160aa4bedf9c8dc833e5405a5647e5ae2，独立10行4a39ed9b28cfb0479e32499120f3cc7c10a421cca99ed9621af3d9bb68dd8740，独立旧B750行d87ddd18d592af128221e77989b6b369f15f25a88b57e1ba21d59f26f97f5246，controller55fdcd7a7e90afaefd1b91ffd0421c60ba2d8343601b81abdc5b6521b122f2ea。源224fe/689及数学调用源唯一SHA版本只服务器，无本机预测/权重下载。

图像引出的额外必要核查9346 CPU4/4GB/3min实际COMPLETED/0、8s：12行原物理绝对误差分位/最大值揭示平均门掩盖局部大误差。raw late V P99.9=3.09926mV、max50.73954mV（1424ms/node35988）；Ca P99.9=12.50903nM、max647.96815nM（1002ms/node36121）。超过量程10%（15mV/120nM）分别413/21786500=.00189567%与2740/21786500=.0125766%节点帧；分母500预测帧×43573节点，阈值严格大于，节点索引0-based。raw全窗Ca最大748.942nM（904ms/node38100）；point全窗最大V81.50999mV（962ms/node36578）、Ca1066.51580nM（1020ms/node37025）。既定teacher均值门不改，但不得据此宣称每点每时刻准确/可放心临床部署或直接大池蒸馏，局部错误根因未定。原始tail命令ac8e32a2ffd4fc5fda08e9a7853847367239867d6ff1ba290f09def8dec3cf12，报告2c2de24181aeb3c75b227118af78bffb232fff47d235b7ad94ba12b692a3a97b，12行CSV a02bd6842ee421e5c04fd808c64133fe26ca6cd30980be4dcea63957cd66b68f、controller aecd1588b4721f05ebf33dae60b269ff69ee561e035c4c8bd14050f15c43d7ea。已将原teacher10行及tail12行沿memory_physics交付核SHA；不用independent副表再复制一套。

9344实际COMPLETED/0、16s，直接调用已有renderer867函数绘4空间图和2曲线，不造plot NPZ/renderer副本；六空间帧NRMSE均由独立物理f64差核至1e-10个百分点，V/Ca分图、600/800/1000三列、真值/预测viridis与误差magma且两臂共享全部存储帧色标。raw1000帧V.0963786%/Ca.5555978%；point1.0566706%/2.0507625%，不能把窗均值当单帧。核图发现原plot_time_series横轴/标题硬编码1000ms而点NRMSE已算全部750帧，误藏后半；已仅在原renderer修动态终点/标题/刻度/Observed与Forecast文本位置，以及三点全曲线可见的y范围，当前f293aebf9b2706ad4569750df93a6d4889bdb354895fb386df33218c97391d55；原867按SHA只服务器保存，空间图与任何预测/评分未改。9347只重画两条曲线并核真实axes/title/point metrics，在审；旧误标曲线只服务器压缩归档，后续覆盖原交付PNG，不重画4张已过空间图。

A19显示修正9347现实际COMPLETED/0、6s：在真实两臂2k输入上捕获两张6-axis Figure，所有xlim=[0,2000]、全部真值/预测/历史曲线处于y范围、标题Prediction502–2000、六点NRMSE标题与全750预测帧物理量化相符，源/预测前后SHA保持。只重画两traces，4空间图未重画；本机已目视raw V/Ca场图及修正后完整2k曲线，无截断或时窗误标。trace_range_report74f3d272033842e40ea21afcbe18a1d0371bbef50375adb5243459d4c788c0b7，命令02e3f587f58de72f5f56bae926757fbae141f80a0b02f0a9c99b11616232c755，controller8e537b71fb18423e407c342eedebc9f745c6f485c76c2a6506ff04041e5049bb。旧两误标trace仅server tar fb1f93b8cd705713b0c620a1e936c6c38298e9ce3f86bda0574f6e1c0cb0202a保留，不作为正式图。

6PNG已沿NeuralODE/results/long_horizon/memory_physics/交付，两server临时figures目录移空删除，未留第二套PNG；真实路径迁移及每图SHA见server pair/figure_delivery_mapping.csv（51b29b4c06d4095eb0910bf8bdcb3aa904b43b176a5a7756184dbc6639e3db94）。new raw trace f7e06a0b88095b5fa423d10e7d75a97646a063b31ea59cbdee80a9d57eab9492、point13e05a29015586f99d5084479e18c7425d286330ee7eface7dc43431a0f7ba7c；snapshot6行CSV afde85481cf691ce56174561a86c04434898dedaf386679519b3ece70200476e、trace6行b5526d1cc5bc18bd84be682b79e7f22490f082c6f028da145ab096b3afef7c19，teacher10行3351d4a9…、tail12行a02bd684…本机均核与server同SHA。server展示CSV只是归档原表的符号链接，未复制完整项目/renderer或预测；本机结果区仅PNG/CSV，无日志、manifest、NPZ或权重。

当前source本机=254：CRN68976e3e…、gen224fe241…、driver0ffe6c08…、forecastb625942c…、rendererf293aebf…，唯一内容版均server。正式两Pure父、原CLI/数据保留；本轮只新生成物理teacher与量化/图，未更新h/H或NN权重，未Git提交/取消/修改旧作业。下一优先从已冻结的worst-node曲线与原B/实际数据定位局部大误差、独立核初态与生成源，而后预登记更多病例；原teacher均值合格不等于可靠teacher池。两正式Pure、>2000真值/精度与可续毫秒学生仍未完成，goal保持active。

本轮最终9348实际COMPLETED/0:0、1s：数学CURRENT_STATE audit OK/checked1/pending0/failedFalse，SHA c6672c95d379a2d7323500ce98b53179aaeea659f0a58f5c5a627b86b939faae；七当前基础源SOURCE_FREEZE_MATCHED。主/数学短状态11945/7848字节，均≤12KiB/300行，数学低于8KiB告警线。五当前源本机/server SHA逐个相同；正式长H d17208…/无H56bbf1…实文件SHA核仍原值。交付区当前16CSV+6PNG，其余日志/源码/预测/权重/旧误标图压缩均server；6PNG与4新增初始化量化及compiled数值表逐SHA核对。所有本轮作业均终态，旧7186_2仍RUNNING及既有pending未改。无新增test文件/本机NPZ/checkpoint/项目副本，未Git提交。有效科学进展为单例初值精度对照改善＋局部大误差明确化；不能按低均值宣称h/H/Pure/开放终点或毫秒学生完成。

### NODE-MEMORY-PHYSICS-COMPANION-018 — 极端节点、真实初态与500ms物理态差异（A20）

2026-11-07。上一goal turn分类为progress：A19真实配对/独立量化/尾部风险已改变下一动作，而非只计划或状态重述。本轮按ideas A20/服务器registration f0628f42bd1f736aec7e8507e31aedab749a7d13603a5f3556aa73bb120835bc，只读诊断同train012/s07。固定5节点35988/36121/38100/36578/37025来自A19事后尾部极值，不能估总体发生率/选模型，原全场tail率不改。9349 CPU4/4GB/3min实际COMPLETED/0、4s；NpzBatch mmap只取所读5节点/单sample full_init/必要500完整态，不整载batch，不积分、不训练/encoder/写回预测，未改source/既有门。全部source/artifact前后SHA及500 reset边界核真，完整曲线13775行、threshold/peak70行，区分500^-与500^+，不补造旧B的过去曲线。

独立在A19预测冻结/评分后读取query full_init，仅诊断比较：字典raw0重建的43573×21 float32与该例所存full_init逐值且C bytes全部相同，21逐分量RMS/max均0，C字节SHA均9fbb2a6e593b096c0ad28e7b2fc26dbccea1db8c92c7e04474433266e37fbff7。该full_init不进入预测流程，不能据诊断改为测试输入；结论只排除本病例raw prior与保存初态不匹配，不解决其后历史生产源/map匹配或一般21态识别。

三方500^+ V/Ca都逐值等actual500，19物理隐态已不同。raw-point hidden19 RMS/norm.002829469、max.825694822（物理CRN_v门）；point-oldB RMS3.75478e-5/max.006857574（物理CRN_u门），均使用固定norm21=[150]+[1]*15+[15,150,.0012,2,2]。这些是物理态差而非学习h/H，不当hidden真值误差。故point对旧B的未来差异是过去后端/映射已形成的不同500隐态加未来后端等联合差，不能单归future backend；raw对point仍同引擎仅0ms可见精度的受限因果对照。

极端节点显示误差重分布：35988 raw V在1424ms峰50.74mV，而point该节点全窗峰仅2.39mV；38100 raw Ca在888ms首>5%量程/890ms首>10%，904ms峰748.94nM，>10%共213个保存点，而point峰24.94nM。36121 raw Ca970/972ms首>5/10%，986ms全窗峰719.37nM（A19 late首1002峰647.97nM），>10%共196个保存点；不能笼统称单帧尖点，点数也不声称连续。反向36578 point V962ms峰81.51mV、raw50.24mV；37025 point Ca1020ms峰1066.52nM、raw12.95nM。旧B在若干节点的大峰与point时刻/幅值相近；只是曲线相关性，不证明相位漂移/重置/浮点或源差根因。阈值严格>7.5/15mV与60/120nM，时间是首个已保存2ms点，不是激活事件或连续精确起点。

直接证据254 compiled_map_initialization/local_error_origin/：command5b4c8499378a434f009bc362be7e207c8bfb5f6d9db7c1725b6f17e4f5e7eec3，report604d9fcc51f616e43bf72c3da9ba24f9b3d9b31d598768de981b2c1b31733dfb，node_curves e4f7aa825d5cdc78ecfbcff2bc3d122205021b929ec0dfb7508470253a4818f4，threshold_peak3c54214e76eec25b30909396acf907bcb9ba4e3a128d6752e6caa460a64b77dc，state500_components2ed0791959393136040afb055b3d5fdc23e0302db04e7f5b0f5caa12f06e6b4f，terminal9637a5f3d0280453647363a66d6df51d1c1b9770edde892e30d777170274bd90。原始曲线/初态明细全部仅server，不下载预测/权重。证据experimental，未升级长期准确或一般识别。

独立源码静读另排除当前代码的未来刺激漏加/1000重置：v10刺激仅phase模板283–313行，step_cells563–570默认stim0，612–617扩散→clip→ionic；float32 pdata489–492/587复制，u/ca取0/18转FP16，full_init=pdata.ravel()另存f32（843–861）。图扩散的乘D/累加次序、fastmath及Torch exp>60延拓确有实现差；A19 clip计数0、指数最高约308，约5.55%exp-tail含不生效分支，不能直接定因。A21已预登记CPU32/8GB/3min只算60存态RHS，不积分，用cap/uncap/原NumBa分开检验局部瞬时公式差，结果待实际作业；A16/A13和正式两Pure/可续毫秒学生目标继续。

A20坏点图9350已实际COMPLETED/0、4s：直接调用既有renderer f293，固定A19 raw极值节点35988/36121/38100，NpzBatch仅取3列，显示真实0–500历史与502–2000预测，当前轴/标题/源/预测hash核过，未画原先仅3个好看固定点。各节点整个502–2000 V/Ca NRMSE分别1.24167%/.17252%、.42674%/15.06611%、.91160%/16.06885%，分母150mV/1200nM、750帧；图上两Ca节点额外较大瞬变与V近似吻合并存，只是可见形态，不认定纯时移/幅度/隐藏门为根因。三个点事后选自全场极值不代表总体率；原全场均值/tail统计不改。图/3行简明指标下载到memory_physics/initialization_error_nodes_traces.png与initialization_error_node_metrics.csv，分别SHA658fd1b761475b591b6f5ffb4cd6aca7bc014f59afd13c3adf03492ccfe86256、59107ed0cfe22190d97d60598d4d44b6a47476fd897302d9c367da5a2f8946bd；plot_report02a9283a1df02cbd258326f48a65224ffad94e0ddfd38f9e38fbd6809b924597、command6be0c8e834cf5e4ac03c71ce6bb560751455489131955e298b735d89ce843407只server。完整节点曲线/初态明细仍server，不复制renderer或造NPZ。

### NODE-MEMORY-PHYSICS-COMPANION-019 — 60个长轨迹存态的瞬时ionic RHS（A21）

2026-11-07。ideas A21及server frozen_state_rhs/registration a26eaec1218c4adc3c04863be083980b3c5220b85a0daa68327abd260707e0dd先登记。三来源raw0/point0/旧B×500/1000/1500/2000四重置后存态×固定5节点=60×21，保存float32升f64；原NumBa compute_rhs_numba(stim0)、原f32参数；Torch CRN689参数等同升double，CPU eager，仅比较capped60/仅进程临时EXP_LIMIT=inf/原NumBa，不compile、不积分、无GT、无模型权重更新或预测改写。域/exp统计先cap60计算，临时测试后恢复60；固定norm21差单位/ms，非预测NRMSE。

原9351 CPU32/8GB/3min实际FAILED/1、6s：诊断新增逐态exp统计把[60]数组与Na_o/67.3处scalar直接stack，shape不一，未到uncapped；非物理/数据失败。原command42aa669fb5aebb66a6a5a5c989778e566715e3fed56a15881f2dad97d6dca9fa、原report/终态与cost单独保留。仅一行将各指数broadcast_to60态后stack，diff其余逐字相同；既有授权同预算一次执行修复9352实际COMPLETED/0、5s（程序3.63457s），1260分量行全部finite/source/参数/时轴/恢复EXP门真。两次实际11s×32=352分配CPU秒=5.8667CPUmin，不把失败抹去或加资源/改数值门。

实际60态max指数272.2856、exp-tail3.8889%、浓度延拓0；capped↔uncapped V/Ca RHS逐值相同，全21最大归一化差9.51988e-30/ms（CRN物理u门）。两者对NumBa最大1.79618e-7/ms（CRN物理v门），V/Ca分别6.19204e-10/2.44980e-10每ms，低于既有RHS 1e-6参照。结果仅排除这60存态的显著瞬时指数延拓可见差，不能排除RK4内部stage/峰值/存态间、累计/扩散顺序、500重置或历史生产源；A16/A13继续开放。inf测试的expm1表达式若指数>709.78可能含inf*0→NaN，本批最大272未触发；不能由潜在这种诊断表达式极端域失败推原物理坏。源码未改，不以采样相近宣称2k map处处等同。

直接证据254 compiled_map_initialization/frozen_state_rhs/：report9ab1acd24babfa21c0f4e159d305983673de62a60f82e03356bf5bff154620da，rhs_components.csv5de5c96eb1aa6d6795250c4f86454b3b40038a255d97c22f3976fc2ce976daee，command653628a69417390ddb3d03d0224e90615565a3b2a6fe6d955c1eb6b32c54af69；真实终态与cost记录同目录。只server无下载/active源码/test/预测/权重修改，证据experimental/受限公式核查，不是h/H/Pure/学生精度证据。

后继A22已预登记一次同q500的reset500/carry500干预，GPU5090/4CPU/64GB/15min：两臂实际新运行，双方冻结后才GT；明确carry predicted500与actual500不同，近窗事件正确用独立pred锚点，不能用共享actual500误评。source不改、sourcehelper复用，代码在准备待独立审，不把未运行计划算结果；正式两Pure各自long父、允许≤2k真实监督和开放学生目标保持。

### NODE-MEMORY-PHYSICS-COMPANION-020 — 500ms观测校正与完整态续推的干预（A22）

2026-11-07，预登记ideas A22/服务器reset500_ablation/registration dd7d59e230ec2a314ad1d3b884006fad725dbca289005242b069e48fb52946dd。固定train012/s07、同A19 raw0_past的完整500^- q，两臂hidden19逐值同；reset500只换actual500 V/Ca，carry500保留整个q。复用CRN689.ionic_step/driver0ffe图，.02ms/float64离子与float32端点，两个实际新跑各75000步至2k，双NPZ/SHA冻结后才读GT，不读full_init、无h/H/NN训练，carry使用0ms prior及过去适用门不冒充完整Pure encoder。

9353首次GPU5090/4CPU/64GB/15min实际FAILED/1、4s，-c入口sys.path只含NeuralODE不含scripts，import finetune_physics缺失；0物理步。原command37bc7cc…/report/日志/controller按SHA与failure_9353.sha256保存，cost16CPU-s。只新增一行scripts sys.path，diff其余逐字同，新command26b3e23d90c28eb75956b7415862cfed1ade5c727a769c375ae9b6169a08448a，沿同配置授权修复重提9354实际COMPLETED/0:0、Slurm5m22（wall319.391854s、loops281.092014s、firstcall3.713513s且FXcache命中）。源/旧输出前后SHA全真，全部完整端点finite/domain门真；reset新运行的750两场及500全21 Cbytes与A19 raw逐字相同，重复控制通过，不是直接复用旧预测当本臂。

carry近窗502–1000 V.665708963%/Ca1.260274439%，原near<1%教师门false保留；后段1002–2000 .802569714%/.854344429%、激活F1.988594713，对reset .164734914%/.239570763%、F1.998001229。fixed分母150mV/1200nM，canonical先f32编码再f64误差，与原A19一致；raw物理数学分母旁路另列。NRMSE排除500，near激活/复极/first/timing使用carry自己的预测500作前帧、GT仍actual500，不用共享actual锚伪造事件起点；later窗canonical取各自左端预测。500属于许可输入段，使用它不构成测试未来泄漏。

后段P99.9绝对误差reset V3.09926mV/Ca12.50903nM，carry17.48997mV/152.77761nM；>10%量程节点帧（>15mV/120nM，分母500×43573=21786500）reset413/2740，carry35827/28655，密度明显更差。carry后段Ca绝对max602.971nM反略低于reset647.968nM，不能称每个局部/所有tail指标都更差。此固定q500同hidden19干预否定该例“简单取消500硬重置能解决误差”，支持保留许可500观测校正；不证明一般最优策略/全部根因/历史源匹配，不据单例或局部max挑方案。完整teacher_gate carry=false、reset=true，执行一致性与质量分开。

9355独立CPU4/4GB/3min实际COMPLETED/0、28s，重算10整体+8tail+40坏点全部一致，canonical NRMS差0、raw旁路最大舍入差5.79105591605e-10 fraction。独立carry own500事件/first/time、源/coords/分母/500边界/GTbytes/前后hash与reset逐Cbytes旧A19皆核过；未独立重积分，不升物理/临床认证。

直接证据254 compiled_map_initialization/reset500_ablation/：report9a2cd598a67863a732f9908dcd02d0164293ffc6a0c88fc7d7be0cbe0c80ef90、metrics cd6b355e20b8246697377c7af5d0405f80cbe96526f7a29e6a245b2ebe1d8403、tail461f8d01dca421aa9a3f2db8a881a9ae3d684e896cb0767a98894b5061f1a5cb、bad_nodes1fb73748f3a4f96ed5cbaa55cb398f165532c5c4b5cc8af03f5dc382217ccb57、controller bd8a6f4b2505bfd9885f753f9a09e7bf9e7516a19b9ed6feadcda15c8d91de96。独立command dd9960483b76d5e4d4853ba361ff5e610b15e2b9e4855ad542c272b1e6f1f6e4、audit_report7570fe8d17b84205c553672ee235e23c0bfbba7867bef67d5cbc3c650623cd6a，10/8/40独立CSV分别5b21aa73b98755df18c08b356069844f0369a86dea20af68649b63f24d649ac2、364ae0f1892a9b375bca88491c56c7f0b4d0db53a09f2953178003b0a486c178、383391943d9a1b397e80d24c481876d3733ca3c1feb0442789a8a7ce2c7759ea，independentterminal0ca22f5677840be43ae4f6337194eaf4adc1858f7a1ec198ab345bdcbc7e0d6a。原NPZ/详细审计仅server，active source/正式权重/renderer未改，不再围绕此取消校正配置做盲网格。

### NODE-STATEFUL-STUDENT-REVIEW-001 — 既有可续模型失败史与固定750接口（只读复核）

2026-11-07独立read/hash，无新训练或模型精度结果。current TrajectoryStudent.decode硬reshape750、latent_kernel未来h/H不返回、FastPureForecast每次重编码且只输出750；FastEncoder/FusedRHS与旧student构造依赖H64/H24/region参数，不能直接套无H56bb。旧040 MacroStudent.step其实已返回完整next_state及5个2ms场，forecast_state wrapper才硬150步/750并丢末state；不应只包装接口就称新可续学生成功。

真实旧证据server archive/历史资料/快速预测/session_040/为原millisecond_distillation_cvode_20261104/session_040同inode入口，未新拷贝。report e8d8fe90095ffc77f4e5ba7679910aae2b85f412b7f8bebbe5d180258d57928d；macro源码507b4fecf00438d5847daa90a5b68a6f95e31d7beeff7c558798f52fbb9bf27a，train294d76976a660b2bc70f20f297cdc2a05b88296560d06a6e4d65141720e5607b，log0a3c8e9caf158412d2e55220b108966adeca7f5995543863030af38371a7965a。无独立metrics.csv，权威数值在report.validation：16train/2400十毫秒转移、12val；best1000近11.657032597%/13.651278704%、late20.275946619%/18.575869594%、V激活microF1.01236411597，final4000 late19.824663048%/19.286796619%、F1.00888678133，明确失败。teacher为d172，直接parent038 best b486e1bd630d1d07466ff9e0437c2f95ff2dcab4e82e6ab95938329b89a2e3d8，040 best9eab5afeaa32beac515c45e7bff93a847c407eafca4f53a3bad1bab2c13f81d1；039同16train缓存teacher RK4/1ms的151state/750fields，manifest cf98842f7686932e2e7804391ef24c6baade71c1a89d2eb1f3a18c83e1568ae2。训练仅随机teacher锚起步：前500更新自主50ms，后3500自主100ms；encoder冻结，无未来中间state回灌。此失败未覆盖从初始0–500编码完整1500ms训练滚动，也未覆盖无H，不可误写整条macro路线已被否定。

旧macro H更新仅本区域pooled state的MLP，未显式复用teacher区域L/feedback/memory_rhs，是可查机制候选，不已证失败根因；d172实际memory_constraint=none，不能顺带宣称hard收缩/稳定（stateful_windows3000/pure_multi/continuous/forecast_metadata.json SHA945ef8dc0f15dac3387c76677795f47264f4703f12b3a9a5b218d5af0859d1ad）。后继A23已预登记固定权重四臂教师未来h/H干预、场始终学生自推，只诊断该case latent drift，非部署快模型/未来真值输入/新训练。两分支long父与≤2k真实监督、状态接续与速度/精度联合目标保持。

### NODE-STATEFUL-STUDENT-INTERVENTION-001 — 固定040学生的教师隐态四臂干预（A23）

2026-11-07，来源internal，等级experimental／受限机制诊断。按ideas A23及服务器预登记，仅固定原12val名单首例batch_020.npz/s20（既已开发暴露），H分支040 best权重9eab5afeaa32beac515c45e7bff93a847c407eafca4f53a3bad1bab2c13f81d1、对应正式长窗Pure教师d17208abbbe89444788c2466926525c0c84a9a1f3b1daa9df1929ef2ae64ad81。没有新训练、权重更新、选模或新增test；未覆盖无H56bb。旧040的失败及50/100ms截断段训练范围见NODE-STATEFUL-STUDENT-REVIEW-001，不以本诊断将旧模型重报有效。

9356单GPU5090／4CPU／24GB／5min实际COMPLETED/0:0、Slurm53s，终态已存。真实历史0–500ms只调用一次原生teacher.initial_state；学生冻结encoder全部权重/缓冲与教师逐值同。教师从同初态以RK4/1ms自主生成502–2000ms的750帧，以及500:10:2000共151个完整局部h64与区域H24端点（132区域）。四臂free、inject_h、inject_H、inject_both各自主150×10ms；先记录学生candidate的field/h/H误差，再只替换下一步输入的相应h/H为教师自主未来值。场始终学生自产生，不替换为教师或真值；注入后零误差只是构造检查。所有教师及四臂NPZ、SHA冻结后才读取该例502–2000ms GT评分；未读query full_init。这里“oracle”是额外提供教师未来隐态，不是可部署只靠学生持续推进的预测器，也不是实际未来隐态真值。

所有NRMSE为该单病例原43573节点×窗口帧的RMSE；预测NPZ已是归一化float32，直接使用，只有实际GT先以float32最低值[-100,0]、量程[150mV,.0012mM]编码，随后float64差，不重复编码或裁剪预测。500ms锚点排除场RMSE，近窗502–1000共250帧、后段1002–2000共500帧；五窗沿canonical WINDOWS。事件-20mV阈值、20ms一一匹配容差、2ms保存网格；单例事件F1不是逐例宏平均，first-miss为真激活节点分母，与事件漏检分开。

后段1002–2000结果（NRMSE百分数；单val/H-only）：

| 方法 | V NRMSE | Ca NRMSE | 激活F1 |
|---|---:|---:|---:|
| 对应教师d172 | 14.4111922903% | 15.1209597832% | .097998212535 |
| free | 22.2884125292% | 19.8615442813% | .011530829326 |
| inject_h | 16.1366721926% | 15.1033760476% | .068408139703 |
| inject_H | 21.2309126861% | 19.4137301250% | .022892073821 |
| inject_both | 15.8861096168% | 15.1227245138% | .074034768547 |

这支持该固定权重/病例下提供教师未来局部h比仅提供H更能缓解误差，不能推出h一般优于H、H无用或旧memory_head缺区域L就是失败根因；两种干预维数/强度相差很大（43573×64与132×24），且教师隐态与学生自推场可能不相容。联合注入相对h单独注入的Ca略差，收益不是逐指标单调。四臂首10ms的5帧场相同且已经与教师有残差，后续latent drift不能解释全部误差，但本诊断不定位感受野、相位或结构根因。教师该例本身后段两场>10%、晚期事件F1低；缩小学生与此教师的差距不是联合目标成功，也不推翻教师既有90case均值受限结论。

成本分开：原生一次编码约.521s、教师参考约7.199s、free150步含误差归约/clone/finite/同步诊断约.287s；未包括完整CPU输入输出等部署路径，不能把这些组件或oracle运行称为约300ms端到端学生。GPU峰allocated4,027,356,160 bytes、reserved4,672,454,656 bytes。source、权重、图/CSR、配置、encoder相等、阶段有限及冻结边界门过；精度不是execution completed门，未据单例改学生权重或教师。

独立9357仅CPU4／8GB／3min实际COMPLETED/0:0、37s，audit status=passed，无GPU重跑/积分/梯度更新。独立NumPy事件匹配及场/front/activity/first-node公式重算25行，与canonical NRMSE最大差0；对四臂每10ms末帧与teacher末帧独立重算600行field pre-injection RMS/max，最大差5.551115123125783e-17，均≤1e-12（事件/节点计数精确；时间MAE≤1e-9ms）。其余1200行中间h/H candidate未保存状态，只核来源、覆盖和有限，明确没有独立重算，不能称全1800行验证。被注入的末h/H对教师末帧逐值同是构造检查，不当学习精度。

独立审核还以actual500＋teacher h0/H0＋正确padding重拼初态，C bytes与9356初态SHA9d0181c8716d7b53e9b753d5d9001ad70bc515967b909131f80a939073d2d4bc一致；四臂首5帧逐值同，四份末态field等各自最后预测帧，注入组末h/H与teacher逐值同。teacher缓存只mmap读取h0/h150、H0/H150及shape，不整载1.7GB local_h；NPZ哈希用流式读取。小权重/config/encoder/坐标、源/时轴、实际GT逻辑字节和前后SHA均核过。该独立审核不升级agent-verified／human-verified，不证明教师准确、临床能力、>2000ms或可续NN学生达标。

直接服务器证据根为 `/data1/mhl/PDE 心脏代码2/archive/方法研究/自由窗口蒸馏/隐态干预/`。producer command.txt SHA390e945d774d2d74d3b807ab92e40f02fde4025a2dd897a835bc0d752c22b7cd；report.json 056b9481c946c8a87faf14ed8f615315c90f2a5073a265fbc22818025dcebfbd；metrics.csv（25行）ffeaa7cb026323df00fe31bbfcc60105b7e20d9e07e8e81449684e200dddea10；pre_injection_group_errors.csv（1800行）2a69e2b40bb02d64ff3f176a1c00848580752803633ffa15b892afb6bdcf9ab6；producer slurm_completed.txt 39b092128ff48aee85fe4485dfd3aab59c274e8b83a8273c9fcfe4567799c8d5。

同目录独立audit_command.txt SHA e3965fbdf340a52f2f987d47d97364fae47a8dbf2e06a2b000dfc34ae1be28e2，显式绑定并复用已过9355的独立helper定义前缀dd9960483b76d5e4d4853ba361ff5e610b15e2b9e4855ad542c272b1e6f1f6e4，不执行旧审计主体或调用canonical指标/Scaler。audit_report.json aba070759779f007b96adfe5ae75616048cf3da199872d3dae89444fad1fd702；independent_metrics.csv（25行）3b795fb0a30194e2868614222c5b0fd32becc5f87ba75df2286f6a87de0ee94a；independent_field_pre_errors.csv（600行）c89b673b3efdd37468cb4ea4a353c2b42ec08637878205b95cdbee70afd8a617；audit_slurm_completed.txt 88f7f4d44e13c8ed2014ca233704753a73b862567809b9657a370dccf1dcacd5。完整teacher/student NPZ、详细审计、日志与权重仅254保留；交付只需一份已核过的25行metrics.csv，不复制报告/源码/预测至工作台。两正式Pure长窗父、合法≤2k监督、完整状态可续与约300ms全路径学生仍分别验收，goal不因本次机制诊断关闭。

### NODE-STATEFUL-TEACHER-COVERAGE-001 — 正式长窗父的训练病例覆盖与活动分布

2026-11-07，9358 CPU1/2GB/1min实际COMPLETED/0、1s，仅读取冻结JSON计划、实际plain_steps、选中权重的SHA及来源元数据；不导入Torch、不读轨迹或重新训练。两个正式goal2父H d17208ab…、无H56bbf183…各自短窗权重→40更新→选中新增20更新。H原续调实际又跑100更新，但选中的是前20，未选80不能算入d172消费的监督；前40来源虽有360计划/steps，只计算选中前40。无H复用同案例/窗口前缀，分别从自己的父权重训练，绝非两支共享模型。

每个分支的选中父均60次阶段二更新、58去重train病例；其中15次1000ms监督、15去重病例，45次2000ms监督、44去重病例。因此完整2k监督覆盖44/600=7.333333%（分母为20batch×30例训练池），全部阶段二覆盖58/600=9.666667%。这不代表短窗预训练仅58例：短窗训练池另有600例。两父训练未来整750帧完整反传，checkpoint不detach未来梯度；旧macro学生50/100ms训练不能套到Pure教师上。

冻结steps的late_activation字段：前40中的30个长窗更新，18个有晚期上穿；选中的新增20里15个长窗，仅1个有。实际代码target从502ms起，target[499]=1500、target[500]=1502，标志表示1502–2000ms至少一节点上穿-20mV，不能说成1002–2000整个后段。9358辅助selected_case_draws.csv列名误写1000_2000，数值仍忠实复制既有flag；保留原冻结文件/SHA，以scope_note.json明确注释，不静默篡改历史。coverage.csv六行病例覆盖与百分比不受该列误标影响。该活动分布是可检验的覆盖偏差候选，与坏事件相容，不证明因果，不推出单纯更多更新必然改善；历史继续100/360未单调改善。

现有复合loss已有状态/差分/空间项、活动加权、1→2时间权重、电压软阈值BCE .02、事件变化项 .2和负Ca .01，不能建议重复添加已有项作为新方法。两父memory_constraint=none，名义Lipschitz正则返回0。选中父的当前方案按12val后段两场病例均值的最大者选模，事件/最差病例/峰值不参与主score，精度和事件缺口仍开放。后继优先保持架构/loss/LR、从各自long父对新完整2k监督病例及活动覆盖作小对照，物理>2k无标签项单独比较，不能将本覆盖核查当精度改善。

直接证据254 archive/方法研究/自由窗口蒸馏/训练覆盖核查/：command.txt 6100117d36d7653e635ec382a32324dfbc20e9fcd293b94dfb2e0eb111fbc95a；report.json d91e7c3e1b74caaad9c1d99a43a6b7147e5c584291d10398baca8a8da75d96d5；coverage.csv c9d02757fd2e23f3505f6e2e818708fcb8c2b910525b215f8bc0079cafd6e169；scope_note.json 20bf4afc7ddfa1b4f041f633039cd42058f4b6d98903c666448489e2999f2b73。原四阶段计划/实际steps/父权重及选中元数据的完整路径与SHA在report内。源码当前finetune_horizon.py 86a33acda3d82292fee049d6706d7d03c9bf0aa98f9a7c950ae858f405a4f671，H原冻结入口638064e0…，损失源码trainer3667be41/long_horizon3d5ce7da。覆盖核查证据partial-result，仅元数据，不升级模型/物理/临床结论。交付仅原long_horizon/free_window_methods_20261103/teacher_long_supervision_coverage.csv，同server原表SHA；25行A23量化同目录student_hidden_injection_single_case.csv已核ffeaa7cb…，两者服务器展示用symlink，无第二套NPZ或源码。
### NODE-STATEFUL-TEACHER-COVERAGE-TRIAL-001 — A24联合适配计划与真实提交

2026-11-07，预注册ideas A24及254 archive/方法研究/自由窗口蒸馏/监督覆盖对照/registration.md（cafd5748b25919430352c224071403efb2b57568483c325def04f6deae4955fb），保持原科学目标/两支ownlong父，物理>2k另作因素，不把本小试称无监督收益。只改变新增完整2k监督及晚期活动配比/继续优化的联合配置，无等预算随机控制，不能单因果归于活动采样。此前600短窗预训及未选开发续调可能见过这些病例，所谓fresh仅指未进入两selected父的阶段二58例前缀。

9359准备Slurm CPU4/8GB/3min实际COMPLETED0/6s（程序3.050505s）。依冻结seed20261107排列600train，先排除selected父58例，再依固定候选顺序扫描最多128；实际22例即首次齐8active/8quiet。只NpzBatch u1500–2000 mmap，active指1502–2000至少一-20mV上穿，quiet仅无此上穿；两组按pair随机互换顺序交错，因此每8更新4+4。16唯一病例全end2000，两支用同plan SHA cf65ccb52b1014918f3793924e0f70a0399a11ba3e482dc96329a8f2d02888b0。plan_command3513235fe104f562c495abdb378339fff52459b68bf6f5003b59bdd733197adf；plan_report9ae9b446bcd558dce20b4f7f9bd4da56b4b000af6843dc089d8a5b64c78252be；selected ddcb2195fa5062ce283869fec0e7ee366ed5cf5b4088f1d3fe08cffc3a764477；scanned e6886af34a5915e99a7d12de889eb9bf80597b14026f9473728871f883dc79c3；terminal f9f8f52392e373614c3a3d7e3460346edce7c59d8e7932349edfe5f89e6c7f88。

独立9360 CPU1/2GB/1min实际COMPLETED0/4s（程序1.4053s），从四stage实际steps重建40+20前缀、58any/44full，两分支相同；独立复现seed/22扫描前缀/首次8+8/交错/每8均衡/16全2k/val不交。所选16数组实际重算cross数/节点数及1500–2k逻辑SHA全同；其余6候选活动只核冻结元数据，不冒称22全数组独立重算。audit_command5930ef59a80a811a8666d880d371ebe1d903a0f32eb1169fbae2bbbcbe828dbf；plan_audit_report2e581a1b6ad516187c6c6d21d6aba53850a24017afd8facbd4d55d5625cc22f0；independent_selected_activity44516681357d0317edf362c9633f9a59973cf07e951bad28374927a775feb9c8；terminal e5fdc663c2fac208dd7700c08fb4637bc2353e67c87ca1ddc98cf226bc0ba6b3。来源/两权重/注册/计划前后SHA核过，只有计划准入，不是模型训练成功。

审核后root已提交两独立GPU5090/4CPU/64GB：带H9362最多45min从d172；无H9363最多30min从56bb；各16update，复用canonical finetune_horizon.py86a33acda3d82292fee049d6706d7d03c9bf0aa98f9a7c950ae858f405a4f671及既有wrapper bd3168d6e4be64da69af42e2cb20d5ac5b24da79e857e44be80dbdaaa5f1386e。args plain/full、LR2e-6（保持最近选中+20段，非默认1e-5）、val_every8、seed20261107、固定原12val10a4e76b…，无reference-run、full-val/test或新物理loss，继承各自训练options与完整未来BPTT。正式Pure/trainer/父权重/旧7186队列保留。实际baseline应与各自旧plain_val_000020.json比较而非旧baseline/未选+100末态；跨GPU浮点差如实记录。

唯一正式候选固定plain_target_best.pt（0/8/16按12val max两late字段均值选），near/late事件门只是预注册accept/reject，不看结果后改挑best/last。相对本次baseline两late场各至少3%改善、near两场≤1.05倍、near/late microF1各不降>.02、late first_missed总数不增加方可建议下一完整验证；否则父保留，不扩test或放门。所有NRMSE分母150mV/1200nM、每例节点×帧后病例等权。实际选中覆盖必须按所选前缀：update0=58any/44full，8=66/52，16=74/60，不能把完成16更新都算入target_best。当前仅真实提交，未声明精度改善或可续毫秒学生完成。

数学台原CURRENT ae221f39347e33959c62962a9003dec67efaeb2133594b4b2952522da6b921fc/7950B及原唯一note2c0361098f4b22fda825e650aead4874dede6c8f099854ece86abcefabd6bf5b已同步；9361 Slurm CPU1/2GB/2min实际COMPLETED0/1s，project_state audit OK、7canonical source内容版一致。terminal fbd034d23a76603d68a810e6d320e7c125bfc8ce2d02a4ac6ad462be93045fa3，log c447af68b9377722bc9e1b5ef66c92a885a8f849a2da79667eeaddb363ca4385，均A24根目录server保存。该audit只状态/源码，非科学认证；原历史producer、>2k真值/长期准确与NN学生完整时延仍缺，goal保持active。
A24收尾安排已具体提交：training_audit_command.txt固定1fdacda567ca88e4bce5f8ae230ced22260fe2bbfd7328d7758b5356d9ee64c6，root及audit_open_horizon独立静审无阻断；不再修改该使用中源。9364 Slurm CPU1/1GB/1min真实COMPLETED0/1s、AST_OK，controller SHA0aa06521e96e96b60b8c0e74ba1c9c0a9784ab3af238ea10404cf4ac4c93167d。H审计9365 afterany:9362、无H9366 afterany:9363，各CPU1/2GB/3min，均已实际PENDING(Dependency)；包括AST总7分配CPU分钟，低于注册独立CPU4×3min上限12CPU分钟。submissions01b187380ec2949b80bffe72c21e63e1fb54882703bec94c6cfb8892eb19c10c，training_source_before0756621cc6cf72aa6cefcfd1ea2c0a7c534fca42420c30466d27071249bab5a9。不要重复提交或因pending取消原任务。

同一108行stdlib命令以各自run目录带H/无H作参数，先capture原训练真实scontrol终态，再核complete/源/父SHA/实际计划、固定12val、750帧梯度协议和selected0/8/16；从baseline、val8/16、after16四份per_case JSON独立重聚合五窗均值、micro事件F1及first_missed总数，按唯一target_best/预注册联合门报告eligible_full60。旧同父plain_val_000020只报复现差，不替代本次baseline。输出同根{H,noH}_training_quant.csv及_training_audit_report.json，原始权重只SHA稳定性、不读取tensor/内部更新，不重新算raw轨迹RMSE或抽取事件；所有此类限制已在audit report scope中。覆盖总数须依selected前缀另记58+/44+，不把训练末态替代被选权重。

最新H9362日志完成10/16，update8的max两场late病例均值11.0960%较本次父10.5811%差、near guard=True、best仍0；这只是中间结果，不提前判定16步或放门。无H9363仍PENDING(Resources)。两模型最终精度尚未取得；所有科学goal/开放终点/物理无标签项与可续毫秒学生继续未完成。
### NODE-STATEFUL-TEACHER-COVERAGE-TRIAL-001 续：H真实负结果与保留父

2026-11-07，H训练9362实际COMPLETED/0、27m54s（09:11:43→09:39:37），完成登记16个新增长监督病例、各end2000、8active/8quiet、LR2e-6。固定12val完整后段1002–2000，V/Ca病例等权NRMSE父10.58105551256%/9.60999654626%，update8为11.09603632918%/10.10299329924%，update16为11.13539582521%/9.98450127805%；V150mV/Ca1200nM固定分母。update16后段activation microF1 .156203846781，对父.158396600540；first_missed节点病例总数215861对213942（分母为有真实首次激活的节点病例，不是全节点帧）。near均值护栏过，未弥补late场退化。

0/8/16严格原target_best选择0，未通过预登记‘两后段场各改善≥3%’门，eligible_full60=false，不扩60val/test、不覆盖正式H d172，也不从last/best改挑权重。训练末态确实消费16新病例，但被选权重没有消费新增监督，所选仍58any/44full2k，不写成74/60。额外新标签/全2k窗口/活动配比/继续优化是联合变化；本负结果仅否定此16步联合配置，不证明更多覆盖无价值、采样是唯一问题或截断训练一定更好。

独立9365实际完成、audit status=passed（完整逐例JSON重聚合/来源/计划/strict选择正确），模型准入false；其范围不是raw预测/事件重新抽取或checkpoint内部权重比较。H baseline与旧同父20步12val字段差约1e-11–1e-10 fraction，原跨4090/5090的微差如实保留，不能说所有raw字节相同。原训练完整controller H_training_audit_parent_terminal.txt cc1cd63fc60154f537fa747a0e70f733326b664aa40984acb5c08e9a6a37532d；H_training_audit_report.json d8e73f2fe67df290700b4653c54fe241f7abb614beb8a85d59e9dfa10f76fe65；H_training_quant.csv（20行）2e9d0a750f3d5b6860160c0e2992957a909b1cd52bc37d64b222376c7ab3d6d5；9365本身controller8907657a5f4dd6954cf10a1e7840dc6021ac7f918d5d100871f26c31c1af69b9。原R/带H/plain_target_best.pt SHA7fa8d330ff7d61e3e55933151b95cdda30bd648c88af7e5fee1fb26d6af3b91d是新payload包装，不凭文件SHA不同认定模型tensor变了；独立CPU内部lineage核查另做。

直接证据仍254 archive/方法研究/自由窗口蒸馏/监督覆盖对照/。仅核过20行量化交付至原NeuralODE/results/long_horizon/free_window_methods_20261103/fresh_long16_H_summary.csv，本机/server SHA同上，服务器display是指原量化的symlink，没有第二套源码/NPZ/图。无H9363此时已RUNNING，9366仍依赖等待；不从H负结果代替无H结论。证据experimental/partial-result，不升级全场认证、>2k精度、无标签物理或可续毫秒学生完成。
### NODE-STATEFUL-GRADIENT-PATH-001 — A25零更新状态梯度路径对照（前向门失败，未进入反向）

2026-11-07，上一goalturn归类progress：A24计划/来源独立核实且两训练真实提交；本turn新增H真实负结果与不接纳决定，非状态复述。为检验长未来梯度机制而不盲改模型，A25预注册6c8f0908c1eddfcbb82ed09362fd83a6ac96633afd3cec9215c684c30a384f84，唯一server archive/方法研究/自由窗口蒸馏/梯度路径对照/command.txt a0fa87d24918d758e5a70f397471d4822180a96c225566e29330fcdd962c62d6。直接调用现有canonical，无本机新增脚本/test/源码副本或旧Pure/trainer修改。root及独立audit_agent逐段静审过，9367 Slurm CPU1/1GB/1min实际COMPLETED0/1s、A25_AST_OK，terminal da3a033ec54c7f42bba5615036d2eb9783866658760be8b6109b28b69d62840b。

固定原long父H d172/无H56bb，不取A24未接纳末态。A24冻结CSV首active train019/s12、首无上穿019/s17，两个branch同病例；不按最大梯度/未来误差挑点。原计划每parent×case：规范750帧grad-enabled训练前向控制，再显式full和1000/1500ms完整packed-state.detach两臂，共8backward、0 optimizer/step；实际在首次full前向门中止，完成情况见下方补充。每次重新计算251历史初态，沿原最后16历史帧梯度政策；共享一次噪声/4096 loss mask，全750一次原field_loss及regularization，不把三窗loss平均。先append边界field再非原地detach，保留delta/event相邻1帧跨界直接梯度，不能称严格整损失TBPTT。全场最大归一化差≤1e-6/loss差≤1e-10的同值门先过再解释梯度；失败不改门或换病例。

原计划每name/组及全参数拼接向量记录未clip L2/dot/cos/差、None/zero和实际clipcoef（零norm cosine空）；禁止平均pername cosine或只取梯度非空交集。梯度单位不是场NRMSE，clip比例不是AdamW位移；大差不证明full路径坏或截断更准，小差也仅限四个固定模型—病例点。拟核模型state_dict完整logical SHA及父文件前后不变，保存4个小原始梯度pt供独立数值复核；实际失败前未得到这些梯度产物。全750场只临时CPU比较，不另存多套大轨迹。whole NPZ仅作源文件hash指纹，没有解码/使用full_init数组或未来状态作为预测输入；train502–2000仅进入合法loss。

正式CPU9369已从两父真实.pt只读提取actual options（无project import/构模/数据/预测），COMPLETED0/2s：两支loss_nodes4096/grad_clip1/history_noise.002/event.2/activation.02/negativeCa.01/delta.25/spatial.5/dynamic1/lipschitz.001/weight_decay1e-6相同，H区域132/noH0。parent_training_options.json2264fb05bc04567ceb58a5cc69cb993a51c42c589580630226e7a081832cbb2d；parent_options_command a4f7e3102f96ecf5b8d8f22e4f27e418932f7089521167de0213382f4621b5f3；terminal6bfbaa247a351e2b1212832a4bac26557c028b82ccb9d1f4aef305c30d5cea3b，均A24根。该实际metadata防止把mask slice当Tensor，并非参数防御分支或新数值模型。

A25 GPU9371已实际PENDING(Dependency)，5090×1/4CPU/64GB/15min硬上限，原generic wrapper支持-c；预计8–11min未实测，不自动扩时。原H审计9365已completed且实时controller过期，实际submission仅afterany:9366，H完成归档证据已核，仍满足两A24审核结束后执行；不重跑/重建旧任务。submission.txt27077af59fe9ad9594bdd82b551a7582bcbea75b6ce0df63f646f1356bafbbf8；submission controller a3c75269e8bda4b4cd0f34af20a0eebf7a2be77464427b41252178a388b63319。源锁至数值/独立核查完成，不重复提交GPU，不从排队/AST声称梯度门或精度已过。

A24额外tensor血缘核查9370已排CPU1/4GB/1min afterany9366，源dce257fedbf3151cb6a7b39bfc8e6d64a9c22d0309515c5ab0dbc2db07c5abd8，仅CPU加载parent/selected/last16。补metric audit未读tensor的限制；selected0应全参数/缓冲逐值同父，8/16更新段及累计分列，元数据改动不当权重改动，净L2不是单步Adam位移；config/protocol差异单列，不凭tensor同值单独宣称推理函数同一。原A24独立CPU上限12CPU分钟，目前AST1+两metric6+lineage1+options1=9CPU分钟，A25 AST另按注册。所有checkpoint/原始梯度仅server。

### NODE-STATEFUL-TEACHER-COVERAGE-TRIAL-001 完成补充：无H拒绝与9370张量血缘

2026-11-07，来源internal，等级experimental/partial-result，不升级认证。无H9363实际COMPLETED/0:0、21m46s，完成原登记16次全2k更新；既有H负结果见上节，不重复计算或替换。固定同12val、原0/8/16唯一target_best规则选update8：后段1002–2000ms V/Ca病例等权NRMSE父11.16661163543%/10.06101193998%，候选11.10622825402%/9.99117825946%；固定分母仍V150mV/Ca1200nM，先每例43573节点×500帧RMSE，再12例等权。两场均未达到各自至少3%的相对改善，且首次激活漏检节点病例总数205933→209869；activation microF1 .160988770249→.159666366068。首次漏检分母为有真实激活的节点病例，microF1按事件计数，均非全节点帧分母。Ca略低于10%不能抵消V、相对改善与漏检门失败。

9366实际COMPLETED/0:0、CPU1/2GB/1s，独立audit status=passed、eligible_full60=false：20行五窗×四快照的逐例JSON重聚合、来源、计划和strict选择一致；没有从原预测/真值数组重算RMSE或重新抽取事件。仅将该16步联合配置拒绝，不从候选文件中另挑last/best，不扩60val/90test，不将联合覆盖/活动配比/继续优化效果作单因素归因。无H候选8步累计68只是未采用的候选；正式父仍56bbf183…，与正式H d17208ab…均累计60更新。

直接服务器根仍`/data1/mhl/PDE 心脏代码2/archive/方法研究/自由窗口蒸馏/监督覆盖对照/`。`noH_training_audit_report.json` SHA90074fcabc3238b043c5da0fb902f6b4016914b8e8b3e4ea3b5124159493191b；`noH_training_quant.csv`（20行）66a6c037d3407eeebc3c5e38027972f5b5b97d3ecf4dfd5f31aa00a7ee1fbbdf；原训练终态`noH_training_audit_parent_terminal.txt` d1f4dd62c3fb4458341f8bd1b92e2baa67a3a0b6b4e695761ae7dc2cae047a51；9366终态`noH_training_audit_terminal_controller.txt` 53e224f05b7528e9a6d658f5874f885d28a273449c014e158dbcad18ec2e08a2。未采用的`无H/plain_target_best.pt` cec09578d8d293ce88f8d7e355a8c434e1b8861a5a18bf1bc32ba27a8a98bcf9仅server保留；未下载checkpoint或新增test。

9370随后实际COMPLETED/0:0、CPU1/4GB/1s，内部张量血缘report passed，196行核查。仅CPU反序列化两原父、各selected和last16，不import项目/构模/预测/评分：H selected0全部model_state_dict参数及缓冲逐值/逻辑SHA等父、净参数差0；无H selected8有42个参数tensor变化，净L2 .0018814545857163533、maxabs1.5655532479286194e-5。两父的long_horizon_updates=20、cumulative=60；selected分别0/60与8/68，两last16均16/76；origin_checkpoint_sha256各指向自己的正式父。两支各自model_config/normalization相同，训练protocol及更新/来源元数据差异单列，不把文件payload SHA不同等同权重变化。净差不是Adam单步位移，血缘正确不证明精度/可采用性，也未独立复算轨迹函数。

同根`checkpoint_lineage_command.txt` dce257fedbf3151cb6a7b39bfc8e6d64a9c22d0309515c5ab0dbc2db07c5abd8；`checkpoint_lineage_report.json` 62f9466ed2405a4414cbcee7fa153c9b475a2bd0d8a7a41bcfe31562dae632fe；`checkpoint_lineage_quant.csv` afc0e75765e108240f573a5217d18c58718dad569fc2066d6e73226abfa3d7a1；实际终态`checkpoint_lineage_slurm_completed.txt` 79aa6d694084a6f81743150d2fa7bbddc00df7d9116c893ad3f63889586d5c56。正式两阶段/自由窗口、物理无标签后段与可续毫秒学生目标不因本审计完成而关闭。

### NODE-STATEFUL-GRADIENT-PATH-001 完成补充：9371前向一致性门失败

2026-11-07，来源internal，受限软件/数值失败记录。GPU9371实际FAILED、ExitCode1:0、52s，report.status=failed_forward_contract。首个H active train019/s12只完成canonical控制和explicit full两次前向：750帧全场最大归一化差4.678964614868164e-6，大于事先登记1e-6；两者同一scalar loss均.08434759080410004、loss绝对差0，在1e-10门内，但不足以通过联合前向门。未执行detach臂、quiet或无H比较；backward_calls=0、权重更新0、rows为空，未产生原计划的梯度向量、clip比较或8次反向证据。

此失败只说明当前实现/环境下两条前向路径尚未达到已登记等值精度，不能断言完整BPTT、梯度消失/爆炸、clip、h/H或原Pure是根因，也不支持截断训练更准；未查明差异原因，不把loss相等替代逐点场门。旧1e-6/1e-10门不放宽，不重挑病例或自动重复GPU；原失败命令、注册、报告、日志和实际controller保留，未修改任何父权重或扩大标签权限。

直接证据`/data1/mhl/PDE 心脏代码2/archive/方法研究/自由窗口蒸馏/梯度路径对照/`：`command.txt` a0fa87d24918d758e5a70f397471d4822180a96c225566e29330fcdd962c62d6；`report.json` d75808bf081eb07d96a186f2c75fba778321f7ccad5eba005d905552d2c0910e；`slurm_completed.txt` 44293b98f2842614c47ffed714331beb9a3eb57debed8550d73ac4e11ec43229；原`slurm-9371.out/.err`留存。原本≤2000ms的合法train监督不变，>2000ms精度与可延续快速学生仍是GAP；当前用户的模型目录整理/论文核查是独立工作，不以整理或调研替代科学验收。

### NODE-STATEFUL-REPEATABILITY-001 — A26默认前向重复性定位

2026-11-07，来源internal，等级experimental/partial-result；这是独立预登记的零更新前向定位，不是A25续跑通关或梯度结果。唯一服务器目录为`/data1/mhl/PDE 心脏代码2/archive/方法研究/自由窗口蒸馏/梯度路径对照/repeatability/`。注册`registration.md` SHA dd5d14c6bea5adf60d3d4757974acd756a83f59dcad020b9f2a1d4d853b6bb53；薄命令`command.txt` 178b807e6d217c7c2e8f6e7f8e63bb6a676dff90148bf7a20ebfbfeb5de81202。9375 Slurm CPU1/1GB/1min实际COMPLETED/0:0、2s，仅AST；9376 GPU RTX5090/4CPU/64GB/3min实际COMPLETED/0:0、104s，程序101.88630998134613s，完整前向峰allocated约11.838GB。未改canonical、A25冻结材料或父权重，无新增训练、测试文件或重提交。

固定H正式长窗父d17208abbbe89444788c2466926525c0c84a9a1f3b1daa9df1929ef2ae64ad81、train batch_019/s12，seed20261107；历史0–500ms、noise .002、4096节点mask及合法502–2000ms标签的逻辑SHA与A25原报告逐项相同。train mode、grad-enabled、RK4/1ms、checkpoint_interval=1、rhs_checkpoint=False。交错运行C1/M1/C2/M2：C直接canonical rollout750；M显式每2ms checkpoint advance、相同750帧field_loss及regularization。四份完整场仅CPU临时保留以比较全部六对，不存大预测NPZ。新增两个独立initial_state、同一次encoded state.clone的20ms canonical offset-previous/manual literal2未来循环，以及固定field/h输入各20次pool。没有optimizer、backward_calls=0、updates=0，所有parameter.grad均None。

完整750帧×43573节点的最大归一化差如下；这是两次预测之间的差，沿原Scaler（V150mV/Ca1200nM尺度），不是对真值的预测NRMSE或百分比。六对的V、Ca均超过A25原1e-6逐点门：

| 比较 | V最大差 | Ca最大差 |
|---|---:|---:|
| C1–M1 | 2.384185791015625e-6 | 1.3560056686401367e-6 |
| C1–C2 | 6.9141387939453125e-6 | 1.9073486328125e-6 |
| C1–M2 | 4.649162292480469e-6 | 3.4868717193603516e-6 |
| M1–C2 | 6.705522537231445e-6 | 2.592802047729492e-6 |
| M1–M2 | 6.690621376037598e-6 | 4.172325134277344e-6 |
| C2–M2 | 3.0249357223510742e-6 | 1.8477439880371094e-6 |

四次scalar loss均.08434759080410004，但部分子项末位不同；loss同值不证明全场同值或定位根因。canonical自身C1/C2已超过原门，因此不能将A25单次canonical/manual差独归为manual算法错误，也不能据此恢复A25原梯度比较。两次编码的field与local h逐值相同，regional H最大差1.1920928955078125e-7；同一完整encoded初态下20ms两未来循环场最大差1.7881393432617188e-7（RMS1.5564361919627925e-8），末h/H最大差分别4.76837158203125e-7、5.960464477539063e-8。短窗结果不证明1500ms同初态推进会保持在原门内。

固定pool输入的首份输出与随后19份均不逐值相同：field最大差达9.834766387939453e-7，h最大差达7.748603820800781e-7。10个记录阶段的Torch CPU/CUDA RNG前后SHA全部不变；环境为Torch2.11.0+cu130/CUDA13、float32 matmul highest、deterministic_algorithms=false、cudnn benchmark=false/deterministic=false、CUBLAS_WORKSPACE_CONFIG未设、matmul TF32=false。该结果直接观察到默认pool及整体前向的重复性扰动，但没有替换pool、隔离其他归约或证明它是长程差异唯一原因；不能推出准确性退化、梯度爆炸/裁剪根因或确定性策略已经有效。未检验无H/quiet，不外推其重复性。

报告status=completed仅表示本次定位执行与有限/完整性检查完成；不是精度准入、A25原1e-6/1e-10门通过或八次反向完成。输入、模型完整state_dict、父文件及所有直接源码前后SHA一致；补充清单`../source_supplement_before.sha256`（4f3cc1bc18166c9bc4f96a8e590f5da3905f519ce7f76cc23de95c70827d8704）及graph_ode/ar_ode两依赖也逐项核过。原A25/9371失败完整保留，不放宽门、不产生梯度结论，也未自行启动确定性变体。

直接证据全部只254保存：`report.json` SHA427b2df26c8855fdce9d5bc307c10da132257e946d133ac12e41d322237eb2de；`quant.csv`（62行：18行长窗双场/分场、3行初态、3行短窗、38行pool对首份）c40144655220e4d13a1f7b83f550659d723c34f4bd7489ec291242a4da7b496a；`gpu_terminal_controller.txt` ce86cf25d7ab4569c23c213615b1a7e2083d652a60b802fe153d8e6ddbfd3db9；`ast_completed_controller.txt` d9f3bd661da89e62977e51743dd435ded3b6b58e0a3f230ad01b373cbd04d5ee。`slurm-9376.out` 2b4ef99a9684fefb209e673f590e5b71aa7a69d495c136a9314124d6f28f6b9a；`slurm-9376.err` f0e89210d1298b44a12305e4a2b8de7333db125e72b4de1804bba625e5b1c7da，仅既有sparse invariant warning。没有独立原场/梯度重算或证据等级升级；两正式Pure、>2k物理无标签精度与可续毫秒学生目标仍未完成。

### NODE-STATEFUL-DETERMINISTIC-GRADIENT-001 — A27严格确定性执行下的梯度路径对照

2026-11-07，来源internal，等级experimental/partial-result；保留A25首次前向门失败及A26默认重复性全部证据，不重写原结果。唯一254目录`/data1/mhl/PDE 心脏代码2/archive/方法研究/自由窗口蒸馏/梯度路径对照/deterministic_gradient/`，注册`registration.md` SHA1eeca90e66aebad2d749d86a328ba1ecf4e3fe6fcb68dc55d52632f2b619250c；薄命令`command.txt` b1ceb7f5c0283b00e2e54ff0aaab9fce8fcfe6e395612452d4a8e7dd99bcd4b6。9380 CPU AST实际COMPLETED0/1s；9381 GPU5090/4CPU/64GB/15min实际COMPLETED/0:0、12m18s，程序736.058875686489s、峰allocated13.138505216GB。仅新归档命令，无canonical、本机namespace/模型算术或权重修改。

原server canonical、正式H父d17208abbbe89444788c2466926525c0c84a9a1f3b1daa9df1929ef2ae64ad81与无H父56bbf1831e77220847581cfd24bf0fee0713c5e96cd463becec3741ea98134f4均前后SHA不变。两个唯一train病例batch_019/s12、s17分别为冻结计划首active/quiet（仅1502–2000上穿标志）；每父各两例，形成4对full/detach、8个原始梯度向量。输入仅0–500ms251帧，noise .002、固定4096节点mask、合法train502–2000ms整750帧原field_loss及regularization不变；每次重新grad-enabled训练编码，完整V/Ca/h/H自主推进，仅detach臂在1000/1500ms先记录场再断完整state梯度，保留原跨窗相邻帧loss桥。未构造optimizer、更新0，backward_attempts=8且backward_calls（成功完成）=8。

新执行策略是import Torch前CUBLAS_WORKSPACE_CONFIG=:4096:8、strict deterministic_algorithms=True/warn_only=False、cuDNN benchmark=False/deterministic=True、highest及matmul/cuDNN TF32均False，实际环境记录一致，无fallback。每case先canonical C1/C2，再full/detach；四组C1/C2均bitwise同，full/detach对canonical及彼此的完整场max差与loss差均0，原1e-6场/1e-10 loss门全部通过。源码（含graph/ar补充）、输入、模型完整state_dict及父文件前后不变、梯度有限门均过。这只表明该执行变体在4对固定实例上达到原前向等值要求，不证明pool是A25差异唯一原因或默认执行策略已修复。

下表为同名全部参数拼接后的原始、裁剪前梯度L2及cosine（H89280参数标量，无H84546；不除numel），不是预测NRMSE/百分比、参数位移或AdamW step：

| 父/病例 | full L2 | detach L2 | 差向量L2 | cosine |
|---|---:|---:|---:|---:|
| H/s12 | 17.71162042073672 | 4.682161878846902 | 13.500239258585836 | .9246963109992407 |
| H/s17 | .8948768653272872 | .3274106136367892 | .7036191622685548 | .7046645125924889 |
| 无H/s12 | 16.297737349862672 | 3.9671718928597994 | 13.80721975186844 | .7015240871612146 |
| 无H/s17 | 1.2380372018015915 | .5949957071784909 | 1.1024441739138136 | .4557075777156619 |

clip=1时四对full/detach系数依次为.05646010499673642/.21357651175401585、1/1、.061358207656789204/.25206868554336676、.8077295005207643/1；仅诊断clip，不更新参数。切断长程信用分配改变大小及方向，不自动意味着梯度爆炸是旧精度失败根因、截断更准或训练更快；尤其仍保留相邻帧loss梯度桥，不能称严格整损失TBPTT。没有训练/val/test精度比较、Adam位移或可续毫秒学生收益。

9382独立Slurm CPU实际COMPLETED0/4s，程序1.3291863407939672s、audit passed。NumPy float64从4个pair文件的全部8个原始向量独立重算完整参数名、所有组和联合统计共214行，核对norm/difference/cosine、None/zero、clip及原CSV/JSON；CPU restore_model仅核全names/shapes/offsets、配置及父state指纹，不运行forward/autograd，也不独立验证GPU反向图。大dataset未重读，仅绑定producer大文件SHA及history/noise/target逻辑SHA；已保存mask独立核其内容SHA/节点集合。raw-F64统计采用abs1e-10+relative1e-10，原F32 clip norm另用abs1e-8+relative2e-6，全部通过。此为受限数值审计，不升级precision、agent-verified或预测认证。

直接证据：producer `report.json` a4f6751cceff12cc5ce2bf8df978d10c97e9d5ec5b4f03b51db9b754b71d9c04，`gradient_comparison.csv`（214行）83b3a6051b0332fd4fa16b8bbcfb6117a5f3bd5cad6190a6671f9683adc86ad6，`gpu_terminal_controller.txt` 5ce0bbd88e0919bc995f8b623ca876218b57da5de6c7dac2909ee7aa80c82022。独立`independent_gradient_audit.txt` 72c1c9133efbccd2c237dab814a41a22c8274b32c0b6a3f4453c50670bccf586，`independent_gradient_audit_report.json` 016389a9ad38c4b7e05a837353b922cf06bcf02c6daca6335fdecb2cc1b7ccb9，`independent_gradient_metrics.csv`（214行）d14ef9625ce5970f68ad9d6e62386ea8fe08b38f60f5c5ee55e2c8d041be29a4。四份raw gradients.pt及其逐SHA在producer报告内，仅服务器保留。无自动追加训练/放门、模型接纳或goal关闭。

### NODE-LATE-ACTIVATION-DECAY-001（2026-11-07，两工作台联合诊断）

研究者provided-source提出长期波熄灭/恢复记忆假说并明确调用cardiac-workspace与graph-geometry工作台。先核现象与因果：96,600更新对应短H5dad选中epoch482，旧长H40 67db848b59c424248c512a9b6f909d680745704919d6b7fca15b0477ad89b978继承后+40；当前正式H60 d17208abbbe89444788c2466926525c0c84a9a1f3b1daa9df1929ef2ae64ad81不同。V1学生f64fa480…的near5.93124/7.05793%及教师3.19268/2.86529%来自另一H60对照，且V1为一次解码750时间基，不是未来场递推。已有V1评估仅late事件，near事件未记，不能按near场误差猜F1。

本次CPU9383实际COMPLETED0:0/1s，仅stdlib解析旧H40三份test30与三报告、H60完整selected_test90.json及已存checkpoint文件SHA。未读取NPZ/真隐态、未推理/训练/选模，不改旧证据。核两源同90唯一test病例、每例同GT事件/窗、末窗43真活动/47无末窗上穿；按−20mV、20ms匹配原口径重聚合，实际评分1502–2000ms/250帧，N43573。

43真活动例中predicted_events==0：旧H40为20/43，H60为23/43，故‘35/43无预测激活’不成立。全部90例末窗真事件1,935,393；H40预测10,706/匹配4,757/false5,949/F1.004888754，H60预测5,475/匹配1,296/false4,179/F1.001335485。47末窗无真激活例中，H40有5例产生229次误事件，H60有12例产生495次误事件；因此不能用全局持续激活奖励。43不是已认证折返，47不是自1000ms起全部静息/永久自灭，单个末窗没有上穿也不证明永久停止。

H40三窗首次时间MAE重算3.011872659/14.659751086/68.220934878ms，H60为3.2639/16.3548/66.1324ms（完整值见CSV）。其分母为每窗双方至少一次上穿的first_matched_nodes，总绝对时差/该节点数，既无方向也不包含漏节点；末窗分母分别10,012/4,697。20ms匹配事件的时间MAE另为9.632961951/12.331790123ms，分母4,757/1,296匹配事件，不能混用，更不能把unsigned MAE当‘提前到达’证据。此次只独立重聚合冻结事件JSON，没有从原轨迹重抽事件或认证ERP/波前拓扑，等级experimental/partial-result，不升级agent-verified或患者/更远时间结论。

直接server根archive/方法研究/自由窗口蒸馏/激活衰减诊断/：command.txt b3212fe5956763beaea1effb3a6400b546a3578218f86ecf54003d93f5a35f62，registration.md1e3854fe36f00323d8b46c37e989e9dca4704b1d89984415e2962d0319a81215，report.json9415507a252ac544784e12a28ee5377933de7c52f292908b5a310d769a012734，slurm_completed.txt b73d43c324c4dce9a42259ed37da48fb6b4e6675a6a38f6b8f1200f9494f18ec。summary.csv6行 f1eae9e50942883ebf960d9bcb8cdafa9e7803cc6eabba4e472cf128769b7d66；first_activation_timing.csv18行25677309d1b62ec7af110c8fb031e218402a15a0a31e8c7f5de63b011b0d2413；case_events.csv180行8ac932ebc840d83550274c558107f99b4c78c0693ce03e5d99e5fd79bd23aa7e。原输入/元数据/两权重完整路径与SHA在report；三旧JSON62989e70…/be0b1386…/26b706f3…、当前689db84e…均绑定。新计数来自已开发暴露test，只作失败诊断，不可据此选新权重或称新盲测。

联合方案：先按冻结轨迹区分错时、阈下波幅、真正不再传播；查signed到达/峰值/上升斜率/重复间隔与首个前沿消失，不降低正式评分阈值。保留h/H，优先研究0–500ms观测驱动Na物理h/j两门observer的条件初态收缩及插值误差，而非立即接全部q19。其标准线性ODE推导、未知前史/censor、age≠DI、同重建V包络≠v10真隐态包络、不能直接叠加Na电流造成双计数等限制，见graph工作台原note §14。恢复辅助监督/显式小state、front/background平衡loss及q19/扩散结构分因素；已有BCE/event不能重复当新方法。A28梯度路径配对可独立做，但应在正式新card加入末窗活动/误激活与误停指标，不只依1002–2000整段均值；本次未更改A24/A27旧门或提交A28。学生要对应其教师，保留完整可续state，未来靠自己的预测驱动，不回灌真值/老师隐态。新方案尚未实现或验精度。

### NODE-STATE-GRADIENT-TRAINING-001（2026-11-07，A28准入中）

方法卡见ideas正式A28：两正式长窗父、各full/window500两臂8更新，原A24前8训练病例/原12val；新增末窗传播与静息负例门，不改旧A24/A27。注册server archive/方法研究/自由窗口蒸馏/状态梯度训练对照/registration.md f2951eb798bb4e833ec13f9d6390b12d66cfbb7e8dbbc06d9980d63105e19494。复用现有两生产入口，新增可选梯度分窗/strict执行/输入指纹及同态末次validation复用；默认旧路径不变。新long_horizon.py a707d2ab83e1c1fadc807e17e2431ef5df9626d721e0c789f8d5139996d0e688、finetune_horizon.py 123e48284397f1c07975c5ef2fb51006ff535637dba988607915c3f9393ee165，仅server隔离入口使用，不动原canonical/旧作业。

CPU9385实际FAILED1/6s：symlink脚本resolve插旧根导致验证器import来源检查失败，未到94tests，不是数值门失败。全部源/日志/报告/controller保留同根validation_failures/9385（report bf59ed19736a784f373a524aeb24dcc9822bbe063cbe4f8c8ae67b1065641465）。仅修验证器逐entry独立进程与明确依赖来源，生产两源未改；新validation_command.txt 589cb283f18376f5b63dadcafcfd4a0362f2ea7030db8a19dd95eb2325e4697e。

修正CPU9386实际COMPLETED0/33s，94/94既有tests、34py AST、14未改模型数学AST、35源前后SHA、15模型/11独立entry实际来源、两正式父CPU严格恢复均过；CUDA未初始化。report 5fd34e090b287dc53e8d6f2ec077808eaf8f47172853ece16a39709fdae935c4、terminal b266938ce5a54498794c51e184bbb740311b983dfcd8cb9723f5a4ebc1193ea5、imports d31844f2617367d52d41c0af0b09cbcd2fb74db37b3ba685f7e2d9cc12fe8407、unittest 086eba02dc198d08617f8beeebe9683bf04577506ecbf2f3777ec75c3e8fbf34。仅code维度supported，不证明helper梯度等价或prediction；尚无A28更新。GPU8min准入及四臂96GPUmin硬预算、所有拒绝门见冻结卡，后续实际终态另记，不以提交当完成。

### NODE-SODIUM-RECOVERY-OBSERVER-001（2026-11-07，A29实现顺序门失败）

方法/预算见ideas A29；固定train019/s12、s17各1024索引节点，只读前500ms u，三种电压重建、h/j各0/1初值端点/logwidth。既有冻结CRN689和loader02be，未读Ca/full_init/未来/权重。server archive/方法研究/无标签物理约束/钠恢复观测/registration.md 31c49dcca339de20e039cca3208fd6a57b3a0d1edab6a01af73e1e036058d071，唯一command.txt 81539d36cadd577c3851355ab1e2c320f4eb30a743f8ca6a4eee0d39c284a6ae。root及audit全文静审后，同Slurm job先AST再runpy文件执行，不在本地/登录节点运行项目代码。

9388实际FAILED1/10s，首例s12的ZOH2方案第176步352ms发生endpoint_ordered=false，按原门退出；仅有0–350ms的time_summary176行，没有500ms端点、第二例或任何插值敏感性结果。接口双占位rates相同、RHS2:4重构、rates/端点有限且[0,1]范围、source/data前后SHA均过。失败处4096个端点值全部有限，min6.6067e-158/max.967281；2048个logwidth有限，范围-374.7573至-7.35008。报告未存负差大小，不能断言只是舍入，不能clip/sort或放宽顺序门后报通过。

此为实际实现/数值失败的局部证据，不否定同给定连续V下的条件线性ODE收缩定理，也不证明真实v10恢复态不可识别。两例500ms初态敏感性、输入插值敏感性和未来精度均not-assessed；未训练、无模型替换，当前配置停止、不扩时/复跑。直接report.json e4e8444d111eaf5b6a900f3d549422579d26075e2e7733eb55c9ea6d0686213b、实际slurm_completed.txt b6de1db2ac8a29ebb969ff1bde692bb25be3b23c0919c09f5cc38db5ac684009，原源/输出/日志仅server同根保留。后继先改进有明确数值含义的保序区间表示并另登记，不能把本次partial输出冒充完整识别结论。
### NODE-STATE-GRADIENT-TRAINING-001准入/启动补充

9387实际COMPLETED0/5min35s（程序331.998942s），4attempts/4backward/0optimizer/0updates。四组新helper对canonical的完整场max与loss差全0，H/noH的full/detach全部原始参数梯度对A27逐标量max/RMS差0、bitwise=True；coverage89280/84546标量，presence/总体统计/输入/源/父与完整model前后门全过。preflight_command.txt最终84b73630366d714e7ddacd6ac0373c85c044c2478db45b046ac51df97b7e17c5，report0a152928b45553a8c2ade1733b8a05f088e2cd16175e42c6fd7c6950bb2023f7，4行quant0734bfc3b1a0557ace445ac60e3e067f50ae8c841a1703fd8af34f4f1c353f9f，terminal66bab6255599979dba3af5c840b11a92cbbcedb15d1a3e7098655306e95cd468，仅证明该四前后向实施与已核参考一致，不是精度收益。

固定training_commands.txt 3c0aa715490aee513edc0f7be9b6708f3d5b4aa160bb17d19891a5ba3e4dbce9经双人实际审查，训练seed20261103（准入seed20261107仅匹配A27）；原卡/父/预算/计划/12val/梯度窗口不变。root已唯一提交H_full9389、H_window9390、noH_full9391、noH_window9392，各arm保存submission.txt/controller，主training_submission.log保存4ID；提交不等于完成，未用test。四臂真实终态后仅一次CPU1/2GB/2min执行quantify_command.txt 54f5be247e689d6cbc5b7bb3ffea1619048508bfe24554eb986fe908c060411c（已root/audit/physics实际静审）。审计只读已有producer逐例/逐帧误差及事件、参数文件SHA，不加载预测NPZ/权重tensor，不推理/训练；14门对唯一selected0/8，endpoint8分列，缺作业not-assessed。保存帧误差复聚合不是从原V/Ca重算，受限metadata审计不升级盲测/独立预测认证。

### NODE-SODIUM-RECOVERY-AFFINE-001（2026-11-07，A30条件observer实现准入）

原A29/9388失败源、报告及单次终态保留。A30是同一冻结率方程的正系数浮点实现修复：gamma=exp(exponent)、beta=1−gamma、各自乘法后加法，两个初值共享系数；没有sort/clip或放宽原finite/0–1/保序门。条件binary64/RN的保序证明及受迫误差/阈值事件反例见数学原note14.6/.7，均为标准推导/proof-draft，不能认证实际轨迹或推断旧失序幅度。源6e808bc4b0d0f18ecf54e8546d43698907d139b7460cd511e73b7ad1bd4349b5，注册afb1ca9328bf77497cb3b659f4aa3a8cd4a642df56d38bfac21e08f8c57464b9，server archive/方法研究/无标签物理约束/钠恢复观测/positive_affine/；双人实际源审查后root同job AST+runpy，CPU4/8GB/5min唯一提交，无GPU/模型/梯度。

9393实际COMPLETED0/16s，程序13.7654524604s。固定train019/s12、s17、每例1024序号节点，仅u0:2:500ms；同ZOH2、linear-midpoint1、linear-midpoint.5三scheme及h/j各0/1初值，CRN689/loader02be未变。双占位rate相同/RHS2:4重构、实际F64与RN前后、非负系数/浮点和恰1、每步finite/域/弱保序以及所有source/data/原A29源报告前后SHA全部过；没有负pair-gap。得到time_summary1506行、500ms原节点端点6144行、sensitivity24行，未使用Ca/full_init/未来、val/test或学习权重。

给定linear.5重建V时，500ms两病例最大logwidth(h,j)分别(-61.8094563,-15.0357841)、(-101.6275135,-18.8139476)；j端点数值宽度max2.95149412e-7、6.74848645e-9。logwidth为累计条件解析收缩量（求和亦有舍入），不等于F64端点实际间距；数值0宽不等于真不确定性0。它仅支持在本重建V/冻结率下对未知初始门控很不敏感，不能说恢复了真实v10隐态。

端点1为同一初值对照，500ms h*j在ZOH2减linear.5的节点RMS/max：s12 .0370012218/.836664735，s17 .0242632025/.477784760；linear1减linear.5：.000156166987/.00286731441与.0000952461613/.00222914240。全0–500ms251帧×1024节点，后一个对照的局部max仍.0835558854/.0793281422。全部为无量纲gate/availability差，RMS对节点（整窗再对帧）等权，不是V/Ca NRMSE，没有150mV/1200nM分母。原24行同时保存两个初值端点与h/j/乘积，不能混作真实初态误差或靠较小scheme差宣称.5为真解/收敛认证。该比较混合电压重建和冻结率步长敏感性，FP16、2ms间V和未保存的原split/RK-stage仍GAP。

结论等级experimental/partial-result：在两个train病例的固定子集实现了条件observer；prediction、真实hidden识别、teacher病因及临床维度not-assessed。下一步不能将ZOH2门控当真实标签或直接叠Na电流（双计数风险）；须检验历史重建和未来场/隐态一致推进。初值收缩不能消除未来predV驱动误差，平均场误差小也不能保证激活事件；不替代完整q19或两分支可续毫秒学生目标。

直接证据同server根：report.json0fecaf391fd53eaa19f134e7ca85dfaf94c6cdfc0c678c81b26bebb03f234de0；slurm_completed.txt7095157de2cd1e727669e7ada47703de751b99883ed32ca0fb9d3d68228b1b9c；time_summary.csv358559bef9578aad7eb876013f5013ece6b6bc11f6ddd22c4a34f415111cd07c；endpoints_500ms.csv29aacbea2510f8db71249562e5c571d2317995018d57544b6b5c4a12dabda4b6；sensitivity.csv45f9a41d152fe6bd11fd018fd3436f6c30d20d016b7e938b9e81df87ab107e88。本机只交付同SHA的NeuralODE/results/long_horizon/memory_physics/sodium_observer_sensitivity.csv，原节点端点/完整时间表/源码/日志仅server，不新本机test/权重/NPZ。数学原note14.8记录同结果。

### NODE-STATE-GRADIENT-TRAINING-001首臂终态补充

H_full9389实际COMPLETED0/23min，完整8更新，原12val0/8选模；target=max(late V/Ca病例等权mean NRMSE)从父10.5811%变11.0915%，target_best_update=0，reload_passed=True、after确复用update8。第一臂未改善，正式H父保留；不扩同配置、不提前采用endpoint8。实际report64e629f54c83038fc711499ccc46dec06cd66207258fac727e79b17591c60931、slurm_completed.txtfa42eb223cb1eef336174d646acc9f2e3e1daa08e2de29d6ee12d6364a8ddf2b，原R/H_full/。其余三臂按已登记继续，总14门及paired输入来源审核仍等四真实终态后唯一CPU，不把单臂选0当两分支全方法失败或总体精度结论。
### NODE-FIELD-RATE-CAP-001（2026-11-07，A31训练目标表示限制诊断）

按ideas A31，在CPU中实际核两正式父d172/56bb的config与field_rate_scale buffer一致、scale/solver/step/bounds契约；纯数据诊断，无forward/图构造/梯度/更新/val/test/full_init。注册在执行前按loader02be真实成员将u/v更正u/ca，原31796ef0582acb4de93fa1b4eaaa611d666c583942178ee9c16ecea8261d1344保留为registration_members_before.md，未改科学对象/预算/阈值；最终reg c34eecf0841620441cc8b0a1a9dd1d06eece6d213488f237ec018893813b1bd1，唯一command37ddfd8c89254ed2f8f688369c22a9aa42b51329febc5d56a67f50d13c6930df，经root/math实际全文审查后同job AST+runpy。server archive/方法研究/自由窗口蒸馏/输出速率上限诊断/保存全部材料，不改A28运行源。

9394实际COMPLETED0/83s（程序80.4861133229s），全部契约/覆盖/前后SHA过、80case-window-field行齐；5个独立NPZ分别before/after字节SHA一致。两父实际c=(.3499999940395355,.125)每ms、Scaler.scale=(150,.0012000000569969416)一致、RK4/1ms且无field_bounds；名义2ms物理cap为104.99999821186066mV、300.0000142492354nM。固定A24前8唯一train病例、全43573节点，500–2000ms原始F16 u/ca分64edge块转float64，Ca从mM乘1e6到nM；两父共享一次目标统计，不计16病例。

五窗near502–1000/mid1002–1500/last1502–2000各每场增量分母87,146,000=8*43573*250；late1002–2000为174,292,000；all502–2000为261,438,000。每窗统计包含其前一锚点增量，互相重叠，不能把五窗相加作独立例数。全部V/Ca正负超名义cap计数均0，所有逐例/病例等权ideal-real floor均0。全500–2000保存2ms最大绝对增量V91.890625mV、Ca276.0887145996094nM，均低于各自cap；这是训练标签的必要容量条件未违反，不是实际模型RMSE=0、可拟合或速率头没有优化影响。

floor只用每窗两个评分帧之间的内部边，舍弃首跨锚点边；sum_internal_excess²<=4*sum_scored_error²，因此.5*sqrt(sum_internal_excess²/(N*T))，不是以边数作分母或把重叠边独立计误差。NRMSE floor另外除固定150mV/1200nM，逐病例后等权。该源级证明只对理想实数/finite/正权RK4/同一对齐路径与无field_bounds成立；没有F32逐步舍入η界，不能认证实际F32误差下界。2ms保存差也不是.02ms阶段dV/dt；未违反不排除亚帧上升沿/动力学学习问题，更不解释长期失活。等级experimental/partial-result，精度、患者和2000ms外结论not-assessed，不据此增cap、改A28门或追加同配置训练。

直接server report.json fe44e74fd6b5bf3649be0e2259712c091decd26f6278e9ed8d83c6af5dfcab25；真实slurm_completed.txt5e75ced80b889eca1a62dffe6d0b2c6b58c89b850268a907f14a47edd9943e3d；summary.json（10行窗×场汇总）ed2ef029c7c677c3eaf22de4e34b5d858b809bed4e8a1df43bcb1da1e7e5165f；case_window_metrics.csv（80行）1b4a60bc2e1776db4772904a42e7925de24b92756b8e2a4569b339848d26012c。原NeuralODE/results/long_horizon/free_window_methods_20261103/仅交付同SHA field_rate_cap_summary.json、field_rate_cap_cases.csv，完整报告/源/日志只server。数学原note14.9/.10记条件推导和同结果，无追加数值审计或新test文件。

### NODE-STATE-GRADIENT-TRAINING-001带H分窗臂终态补充

H_window9390实际COMPLETED0/22min55s，8更新/固定12val0与8、target_best_update=8，target=.10509663112001272（10.5096631120%）；父target10.5811%，nominal改善幅度不足预注册双场各3%要求。reload_passed且repeat/reload差均0，after复用update8；未采用新权重，原d172保留。report f24ea106168a42d9459d75523b1a54b863f1c791e2b2050e39f994a84797f47d，slurm_completed.txt24a7f47d7da286b089a855e973b06590a87e671dec8fe3a75a6743bd1b0211b4，同原R/H_window/。完整反传H_full已选0/target8为11.0915%；不能据两臂梯度大小差称截断解决长期传播。无H_full9391已实际开始，9392继续排队；总14门、逐例事件和全8步输入配对仍待四真实终态后唯一冻结CPU审核，不从当前摘要替代最终量化。
### NODE-STATE-GRADIENT-TRAINING-001完成补充（2026-11-07，四臂均未接纳）

四臂各8实际更新，H_full9389 COMPLETED0/23:00、H_window9390 COMPLETED0/22:55、noH_full9391 COMPLETED0/16:20、noH_window9392 COMPLETED0/16:40；总GPU训练78:55，在原96分钟上限内，未扩时/重跑训练/增加val或test。两正式父各60长期更新，试验每臂起点均是自己的同一父，fresh AdamW/seed20261103/同cf65前8全2k训练病例与12val。CPU9386/94tests与GPU9387原梯度准入已过，当前active两生产源仍a707/123e，运行源隔离、canonical未改。

独立审核首次9396实际FAILED1/3s，是root提交SELF_SHA时重复粘贴fe908，实际54f5源字节和预提交校验正确、科学门未改。原完整报告/量化/日志/真实controller在R/audit_invocation_failures/9396；audit_invocation_correction.md ae2bd07d338b27d4bfda749183af4372c98b8f264b56142aba7bdf8266be71b0明确追加同预算参数修正调用，原单次登记不重写。9397同一冻结quantify_command54f5及f295注册、只纠正argv，实际COMPLETED0/2s（程序.361790512s），all_four_complete/所有metadata integrity通过、accepted=false；不是放宽科学门或以坏调用报成功。

以下为唯一selected0/8的固定12val病例等权NRMSE%，分母V150mV/Ca1200nM；near502–1000、late1002–2000、last1502–2000，均不含前锚：

|arm|selected|near V/Ca|late V/Ca|last V/Ca|
|---|---:|---:|---:|---:|
|H_full|0|3.4416/3.2101|10.5811/9.6100|11.4988/9.8860|
|H_window|8|3.4548/3.2490|10.5097/9.5578|11.4068/9.8067|
|noH_full|8|3.6231/3.2364|11.1268/9.9628|12.1044/10.7272|
|noH_window|8|3.6500/3.2252|11.1086/9.8590|12.1089/10.5904|

末窗真事件280,629，12val分6active/6quiet（不是90test的43/47）。自身parent→selected：H_full TP7→7、F1 4.96732e−5不变、active零pred1→1、quiet false31→31；H_window TP7→2、F1 4.96732e−5→1.42137e−5、active零pred1→1、quiet false31→36。noH_full TP1672→1461、F1 .0113981→.0100827、active零pred2→2、quiet false3154→2613；noH_window TP1672→1316、F1 .0113981→.00911184、active零pred2→2、quiet false3154→2437。F1是2ΣTP/(Σtrue+Σpred)，TP与recall同GT分母；首次节点与重复事件分开。

H_full选择0，仅双场3%改善门失败（实际endpoint8 target11.0915%且lastTP0，不能用选0掩盖更新8退化）。H_window双场3%改善不足、late首次漏节点213942→214666、last F1/TP/recall下降及quiet false增；两noH均双场3%改善不足、late首次漏205933→209251/210110、last F1/TP/recall下降；其余登记门通过。四候选均拒绝，正式d172/56bb保留，不扩60val/test、不用guarded-best或last补救。窗口梯度对H的第8步场误差比full好，不等于恢复末窗传播；此固定8更新/12val不能排除所有TBPTT训练，也不能判h/H漂移唯一因。

同branch baseline、全部8步case/seed/四input SHA、parent/source/strict执行契约均通过，0/8唯一选择、末次val复用及每窗逐例/逐帧归一误差复聚合一致。该审核只从producer保存的frame/case误差及事件计数重算，不是从raw V/Ca重抽、独立GPU反向或新盲测；最高experimental/partial-result，未升级agent-verified/临床/开放终点精度。直接R=server archive/方法研究/自由窗口蒸馏/状态梯度训练对照/：audit_report71761258d4d7515ba348f50a12ad1f5c300e791ed36f6405839a99ace06853ea，terminal0166f7d8f723e55425903d07bd6fea36655dfd92be536c856715ecec313d0694，quant60row92e618781a03f64cace608d2a32a5a282af45dac08e1511da8706474dfc97dd7、case480row a045afb194bd8eee98a4f208a4a2172d69155ae61c1f483c78bd649d4805569c、pure quantJSON a9cb9a8396d760eefc9bb15e55b538e283c7dd93b710c56b40d5aa23af119610。9391 reportecacce7e907717aac97f441d1de3d9239e72ba49d76f55c92391d9432168b82e/controller8f6c329955356c1bcd336ba30145242bc5da180a8c9e8145e0330172bc53ee3c；9392 report95939057b05d987c8084bda1cc020e3d59a324285efc745a2b93fff72810de5b/controller1ba40bce0e9edb5327e9f06d17caf017521c38b8a166148ccd44ad0928d9543f。三简明量化沿原results/long_horizon/free_window_methods_20261103/state_gradient_training_{summary.csv,cases.csv,gates.json}，逐SHA一致；权重/原轨迹/PT只server。

### NODE-VOLTAGE-FAILURE-TYPE-001（2026-11-07，A32原轨迹再抽取）

仅读冻结三预测，两unique val病例：H/noH val020/s00的A13物理pred_v，H val020/s20的A23 normalized field单次F32解码。对应两正式父d172/56bb、原producer63f/390e和metadata/NPZ完整SHA见ideas A32；ZIP_STORED用02be NpzBatch仅选V/time，不读h/H、full_init或Ca列，不重跑预测。评分只502–2000对原dataset/batch020，A13曾失败的新3k参考不当GT；500ms锚为已观测值，后窗预测锚来自自己的上一预测帧。固定−20mV/2ms/一对一20ms复用metrics9d502的crossing_metrics。

登记da59331df69d3fbeff91323132dafd5ce05ad2b810aa2cd7cf3c65b7645c7be3、源95a94c7337feb011fb81b7eed52bfb56cb7b8947031e9ccf87d0075af3b7c0fa，经实际root/math复审后CPU4/8GB/5min一job AST+runpy；9395实际COMPLETED0/21s（程序18.3688868443s），所有输入/格式/边界/有限性/事件恒等/分组/前后SHA过，15summary+2250frame行齐。原NPZ/父/数据未改；新脚本仅server archive/方法研究/自由窗口蒸馏/激活衰减诊断/voltage_type/。

末窗1502–2000：H_s00 true53396/pred0/matched0；真有上穿39222节点而预测无上穿，39222均为含边界全V<−20组，持续阈上和混合组0；这些漏节点预测peak中位−30.2539444mV、峰峰中位31.9603996mV。noH_s00 true53396/pred20/matched19，missed_first39202全below，peak中位−29.8435211mV/PTP32.7816772mV；H_s20 true64515/pred34/matched5，missed_first38849全below，peak中位−33.7139282mV/PTP30.6619034mV。因此观察是多数漏节点未达阈值但仍有明显电压变化，不足以称平直静息、永久波熄灭、已存在可传播阈下波或不应期阻滞。另H_s20在2000ms局部min−154.497/max300.807mV可与大多数阈下并存，三个固定点图不代表所有离群。

首上穿signed pred−truth另以双方窗内first-present节点为分母，不是20ms matched-event bias。near均值H_s00−1.1522/noH_s00−.6223/H_s20+3.1949ms；mid H_s00 both8356中early339/late7077/equal940，均值−.7398但median+4；H_s20 both5979中early378/late5270/equal331，均值−18.9935但median+6，不能只凭负均值说普遍提前。last H_s00分母0/time=null，noH_s00仅20节点均late、signed均值+176.5ms，而matched-event MAE8.736842ms分母19事件；H_s20仅34节点(2early/32late) signed均值+167.17647/abs175.76471ms，matched-event MAE9.2ms分母5事件，同时漏38849节点。首上穿可对应不同次激活，不能把不同存活子群/重复事件差当连续同一波的累计时间误差。

等级experimental/partial-result，仅两开发暴露val例（无H仅s00），不能跨病例平均比较两branch或外推90test43例、拓扑折返、ERP/安全因子及因果。直接report1d4369f9aaad8b7af77abdfd9c2e92e50e3d8ffa6eb483724084ab3790fb4700、真实terminal ea4147957ff690a47c6c132a7af73ac23adcb52f752a15cc45aabce36068bd2c、summary15 CSV4118883c20d17626ac238b06a6c59bac5553373417756a0112f15410b65352d4、pure JSON25b39073d943133b1009b35986755c57b88f3b1d2064d71b648172f0f7d0b86c、frame2250 CSV80deafe52e971be793c0dbbc4513f84c558298b83d34d8ee1a40156294a369f4。仅简明量化沿原results长窗目录voltage_failure_{summary.csv,summary.json,time_series.csv}，与server逐SHA一致。数学原note14.11记录同结论，无追加数值作业。

### NODE-VOLTAGE-FAILURE-TRACES-001（2026-11-07，A33原函数三点图）

仅薄调用原renderer f293aebf9b2706ad4569750df93a6d4889bdb354895fb386df33218c97391d55的left_normalize(fixed=True)/plot_time_series；未复制或修改renderer，未做新预测/训练。注册bd43b93b5e150042f14919a65bc6e39bd7c4e8dfa4522549791150bbadfacbcd，源47d9bd93cf83a6a0d2465f13534569b2c1b3da9e159e3c16ab130c247c2b0b22；9398实际COMPLETED0/16s，程序13.9408988301s，CPU4/8GB/2min。同A32三冻结预测/两val病例，只取固定节点4610/16113/31927的V/Ca，A13物理值不重复decode、A23F32两场单次decode后F64；history0–498+data500锚至2000，start1只对502–2000共750帧算point NRMSE/固定150mV或1200nM。全前后SHA/18点指标与图题公式、时间/成员/finite/CPU门过，root逐张看过三PNG，完整横轴/500边界/灰区/模型角色及波形均有效。它是三点例图，不是全场、90test或因果证明；固定点未覆盖的离群见A32全场表。

server原R32/trace_render/report e00ef8c46965c4dc070aa7fc9ea83bd527b478327ba494ee1307967991007e57、真实slurm_completed e93f800d3c297b837138fa32a3c52c4f15a0f2782af519f22f625fb8071d8dca。核图后3PNG及18row点CSV已从独立ownplots/移到server现NeuralODE/results/long_horizon/free_window_methods_20261103/并在本机同路径交付，移空暂存目录，不留另一套图片；promotion.tsv9f9044ceb841874171641079217924d791a2a9496729f54a4c4e1a9bcd0d20c2把冻结producer旧暂存路径映射到当前交付路径，未重写producer报告。文件voltage_failure_H_s00.png SHA527a72652df20c97f477aa70692bc3c4642037a2295544dd742842cda5f8c903；noH_s00 SHA82082518ac9c63084a6155573833e2d2a69af4ef2e26b76236f89c8fb0aa3d12；H_s20 SHA91bc60835e404af406c65b07bad31bf36e1107ccbfb9b14f244f57e511a79dd3；voltage_failure_point_metrics.csv524f556332f01a86230581a440c79433e5cf7598b536a94ee429bd4753ea7112。源/日志/manifest/NPZ/PT只server archive，展示区只PNG/CSV/量化JSON。本机临时核图文件已原文件移动到交付路径，无下载解包目录/源码或权重。
### NODE-PAST-PHYSICAL-INITIALIZATION-001（2026-11-07，A34通用past-only接口）

使能实现，非模型精度结论。generate_physics_teacher.py f46338f9…提取共享compiled_physical_phase，旧pair外层审计/两臂/未来评分保持；新增replay_past_q500从当前0ms观测匹配train-only52字典，自主物理map .02ms推进至500，仅按实际500覆盖V/Ca，保留19态并查交付state域。无h/H或NN/参数更新，不读query full_init或未来。新CLI分流在Numba导入前，旧normalization-checkpoint必选参数本路径不使用。注册2a575a5e…，源与直接证据只server现有物理读出分类/现场物理初始化，source_manifest736be4c5…；未改canonical及旧作业。

9399 CPU4/8GB/3min实际COMPLETED0/10s：两项AST证明旧phase主体仅外部raw0长度改q、旧pair除薄wrapper和unused import外同构；新入口导入和既有94测试通过。cpu_command84ec0046…、report a0139aa0184eadf0d2f6a91a8b8b897d234def95be7cf29c9eacb368f85282fd、真实controller d2356eaa5f9a950095803b742ae866c676f86088e2bf3b81d24651c22eeeca93。GPU四次过去窗尚待执行，不以CPU测试证明新病例适用、隐藏态恢复、500后精度或学生速度。

A34实际完成补充：9400 single5090/CPU4/64GB/5min实际COMPLETED0/3:35，程序212.5719671s；同一job四次初始化、三个唯一train病例，无future/query full_init/NN更新。旧012/s07 raw0与point0分别field251×43573×2、times与q500^-及actual500覆盖后的q500^+全21逐数组/Cbytes相同。两新train病例过去误差（NRMSE百分数，固定150mV/.0012mM）：019/s12全0–500 V .0096045621%、Ca .0073564932%，单500 V .0051357776%、Ca .0105132228%；019/s17全窗 .0094056201%/.0077236598%，单500 .0037139019%/.0104424887%。各25001全微步端点finite/原域、reset后域、19态保留与actual500逐值全过，四次clip计数均0；exp-tail只每2ms采样端点。原012/s07仍有Ca500单节点归一化最大跳 .10629，不能由全场小RMSE称逐点严格重放。循环用时旧raw51.0526411s（含第一次编译）、point46.8347558s、新s12 46.7007828s/s17 46.8640809s；不满足300ms全路径代理目标。旧pair独立warmup计时合同保持，后继学生必须连同初始化和可续状态一起蒸馏。

9401 CPU4/8GB/2min实际COMPLETED0/20s，独立NumPy从冻结field和actual0:251复算24项（4次×2场×全251帧RMSE/单500 RMSE/最大reset jump），rtol=atol=1e-12全过、最大差1.0842021724855044e-19；另核500前后全21 dtype/shape/finite/域、500reset全部bytes、旧两臂数组与源/数据前后SHA。它未重跑25001微步、未独立GPU积分/梯度、未证hidden真值/未来精度或历史v10严格来源。当前结果enabling-result/partial-result，尚未接新病例Coupled与两Pure父，正式教师/学生权重均未替换。

直接证据254原物理读出/现场物理初始化：producer report47a97a6c4b64f3b107c2189d815b77acdff9b12172868d46d58fa2b60ccffc62、gpu_completed_controller8f81b7a6df19ad6a3691dd113bd4bbb1c8822587eb160604316959167f5735ed；8行past_initialization_metrics.csv7c75c81543c3e2442f0abab505d474e465bb62131ba8b66fb592df50df5f8dcc。独立source0b5fbbbeae6b4754d93ebb15b0a77013bc67cd3799bb1ebb246661e3f936a93b、登记2575d265a00cf1edd4ec4085e0bb026636d407d4cb3d8c00405c6036419f8fee、audit_report db174c79cc5711773ba07a12b6dbe81c668873bc261879e7921f5e4ffe118fb3、24CSV109c72d25ab41060ef781bd602a7782bb3450c8d3c26f3d0a5839b378d69f24d、真实audit_completed_controller2336a00f8f9897214ee0fa513d9701639164984cf803bbdfdaba0b765f5659fb。代码冻结f46338f9…与旧465f4b89…只server源码版本；NPZ/日志/源/校验只server，不下载状态权重或在展示区放校验清单。

### NODE-PAST-PHYSICAL-FORECAST-001（2026-11-07，A35新病例长窗对照）

固定两开发train019/s12、s17，各A34现场q500后自主物理map .02ms至2000，对照各自正式H d172/无H56bb仅0–500输入原RK4/1ms；全部6预测先冻结，再单独CPU评五窗场NRMSE/150mV或1200nM及−20mV/2ms/20ms匹配事件。物理baseline无学习h/H，有额外train52全态字典先验，不能当单加q因果或替代原两Pure分支。探索主门逐例near/late双场<1%，last真事件时F1/recall≥.95、无真事件时pred0；每500ms双场均值1%另列，不当逐帧门。即使两train通过也不采用正式新教师或宣称泛化/无限准确/300ms学生。

登记d2385e42e2b68452944354e80bf32a5e3d9f03795ebd38d8c3fe7dd579355ff5；server现场物理初始化/forecast/command12d5c9bff05bfa05d934e71e708e71ef062976f7d163b85512eebadaf18bc8ea，CPU score_command d7f35e50f55e6a3c51016217a43e4bc778d192eec964f28358eef82b6ae16cb1。creator/root及数学agent实际全文静审，无阻断；命名空间新gen先import再finetune，并核实际module来源。唯一GPU9402/7min已提交，15:46实查RUNNING2:22，物理s12已推至1700ms，尚无未来精度结果；不动canonical/旧作业，NPZ/PT/源码/日志只server。CPU评分必须等待终态和六冻结完整性门，不从提交/执行绿灯推精度达标。

A35实际完成补充：9402单5090/CPU4/64GB/7min实际COMPLETED0/5:57，程序353.8065171s；全部6预测在任何未来评分前冻结，实际源/输入/parent/outputs前后SHA、onlypast与原两Pure的RK4/1ms/eval和权重buffer不变门全过。9403独立CPU4/8GB/3min实际COMPLETED0/1:34，30逐例窗、15等权method窗，所有完整性/同真值事件数/源码前后门通过。无参数更新、未选正式教师。以下都是单个train病例全部43573节点、窗口1002–2000共500帧RMSE/固定150mV或1200nM后的百分数；末窗事件为1502–2000，阈−20mV、2ms采样、20ms一对一匹配：

| method | train019/sample | late V/Ca NRMSE% | last true/pred/TP | last F1 / recall |
|---|---|---|---|---|
| physical map | 12 | .0166335394 / .0178329117 | 14711 / 14713 / 14703 | .9993882545 / .9994561892 |
| H d172 | 12 | 12.0182983764 / 10.2983643397 | 14711 / 4357 / 1153 | .1209355989 / .0783767249 |
| noH 56bb | 12 | 14.2128515522 / 12.7860712972 | 14711 / 15958 / 0 | 0 / 0 |
| physical map | 17 | .0122008587 / .0028821013 | 0 / 0 / 0 | N/A（正确无误报） |
| H d172 | 17 | 2.0557350073 / 2.4548389966 | 0 / 0 / 0 | N/A（事件门过，场门失败） |
| noH 56bb | 17 | 2.0462488992 / 1.9090767968 | 0 / 0 / 0 | N/A（事件门过，场门失败） |

两physical逐例primary（near/late双场<1%+last事件门）及所有三个500ms局部窗双场<1%都过；全部10个case窗的最大NRMSE为s12 1002–1500 Ca .0234902582%。两个Pure两例的primary及三个局部场门均失败，quiet s17两支事件负例门通过；noH active末窗有15958预测事件却全不匹配，不能再叫无激活/全静息。H s12 near V/Ca4.4941823%/2.5002664%，noH4.3252938%/3.1519593%；physical near .0110710%/.0096691%。不以两个case平均掩盖活动故障。canonical Scaler actualF32值已在GPUnormalization记录，CPU按物理F32→encode一次→F64差，名义分母150mV/1200nM；不同于A34的rawF64精确标称除法，未混作逐值同一计算。

结论experimental/partial-result：在这两个已开发暴露train例、额外52态训练初态先验与已知固定物理map下，过去初始化可支持准确到2k，说明该物理baseline值得后续新病例/hH接线验证。它不是原Pure加q的单因素比较，不证明hH是唯一病因、19态真值/一般可识别、临床或2000ms外准确；不修复A16连续分辨率失败或A13历史source严格重放GAP，不能据此采用正式新教师。physical未来loop约141.93/141.56s，另有A34现场init约47s；当前Pure四次原forward约7.73/7.44/5.33/5.33s，均非300ms学生。若蒸馏，初始化、状态推进、全部输出与续推一同验收，不能排除物理init成本。

直接证据同server现场物理初始化/forecast：GPUreport4d0302d00666aa72c1f8aa36dac4b98539c2a4f28a4aa2720358a6a44f5456ed、真实gpu_completed_controller fa16bcb43bafbf71a77ceb45b22b853698c8a5a18d1a5724f8db79e516f47153；CPU score_report0f2cf91f8fffcdeb4c4a187a12be7d8275ed2a1b24cc2951c0ac7cbbac69bc21、真实score_completed_controller3f8ef25dc12a607ae241247fb01941b3a0f242d712a4496fd21b6e179f384fb6。case30 ef33ce307da0ee33016c609940cc5a9f09994787a95f6448b693469435e46f26、method15 bd561c0cd47dd4745b92e4e79c3d7f75d915d3de8cb7f2a4f1958db2f483c729、纯量化summary95a9c27dc7e4148174e222b910343d0883cbe2b23422fa6be3fd66a26d366428。原A34八row纯量化摘列past_summary fc36f6f437c3be40700d611d1df91d66a9541c01391c68aee6fc802ad06297c6由本次同CPU产生，非新实验。四份量化已SCP到本机及server现results/long_horizon/memory_physics/{past_only_physics_cases.csv,past_only_physics_summary.csv,past_only_physics_summary.json,past_initialization_metrics.csv}，逐SHA同。原NPZ/PT/源码/日志与校验清单仍仅server，不下载权重或轨迹。

### NODE-PAST-PHYSICAL-TRACES-001（2026-11-07，A36同病例三方法点曲线）

9404 CPU4/8GB/2min实际COMPLETED0/13s，程序11.7224096s。仅薄调用既有f293 renderer（未修改/复制）left_normalize/plot_time_series，读取已冻结A35物理与H/noH三预测的固定train019/s12节点4610/16113/31927，均为物理F32→F64，无二次decode或新预测；GT仅本三点0–2000。图为history0–498+500观测锚+750预测502–2000，start_index1，点NRMSE750帧RMSE/150mV或1200nM。18项与renderer图题计算逐项吻合，来源/GT边界/单位/CPU与图数门全过。root实际逐张看3PNG：完整2k轴/500灰区/角色/点标题正确、未裁掉后段；物理三点曲线重合程度与0.0095%–0.0239%点指标一致，H/noH有时间/波幅/复极偏差。这是三个固定点例图，非全场或因果/泛化证明，不是快速学生。

注册f2fdfee082c566be613bac202d9c49bf7ec8e0b73b9cb11ca458cd6c2c80e968；最终源eee11fa004fe2f5b031ed410f972d8e032ff681d48a1441f5c5b262435dea49c。原eaca peer审过后，root仅从点CSV去掉父/预测hash两列（来源仍在report），未改计算/renderer；实际执行并核数的是eee源。report2109416e02398f0d965ba8fdf6b04ccd6e49c40e22d70477d3fb439df7f79a9b、真实completed_controller7b6cca552b8e96b1b361b46656748db20185a0a4cbedc9bebdb33b9cd830b192。运行材料在server A35/trace_render。

核图后PNG已从ownplots按原文件移到现results/long_horizon/memory_physics/，移空暂存目录；冻结report旧路径由promotion.tsv6192ccc32749b892545aa26831d3f149cef55b6d9847469fa930fbe615013cf3映射，不重写producer。图片past_only_physics_s12.png SHA775232519225e2e85c118eda1aff4e951067019fb5ca9ece8c77c88a6082c360；past_only_H_s12.png abc91262cfd1ca7df9c35c06918678fddf8a067b58e5864cc9c934f4625dfc87；past_only_noH_s12.png40f2c357e75a84bf8c72de1c755335f8adeea1a0ec78a7ad8c15f80318db222d；纯点量化past_only_physics_point_metrics.csv3f04b5c3781956d72ed1a23b94f8cda3060c19462ffcdbb750a0fb5fca0b4336。server量化入口为指向R原量化的符号链接（A35四量化同样），不复制一套量化原文件；本机交付逐SHA同，核图temp三PNG已Move到原results，无第二图片文件夹或状态NPZ/PT下载。

### NODE-PHYSICAL-RESIMULATION-SCOPE-001（2026-11-07，用户质疑A35极低误差和速度）

研究者明确追问物理baseline为何NRMSE极低、推理速度多少。重新核原初态审计server archive/free_window_methods_20261103/session_019/report.json SHA ccf35282935222824555f946d34673a720d1359a01294905c4c350f60fd36add及source/initial_state_audit.py：字典仅fit train000/s00的一例full_init0ms，包含52完整21态、52唯一V/Ca键、0歧义；在同为train但未用于字典fit的batch019全部30例、1307190节点，0ms all21 exact fraction=1.0。此是有限合成初态支持集+额外train full_init标签先验，不是从一般患者V/Ca唯一识别19态。A35据实际0ms V/Ca选回raw21初态，已知完整CRN/图/参数自主重演到500，仅按许可actual500校正两可见分量后继续2k；中间2–498ms主要检查past相容性。当前预测未读取query full_init/未来，但额外先验足以使结果接近生成器重模拟；不得将其与普通Pure当同信息条件、称NN/hH精度提升或真q可识别。原A35数据数值不改，科学角色明确为强生成器先验的慢速数值对照。

计时实读：s12/s17在9400的初始化调用seconds_total47.1086345473/47.2536799992s（各loop46.7007827526/46.8640809264s）；9402的future loop141.9329054831/141.5640513739s，75001端点/750输出帧。约189s只能称两个不同作业已有阶段相加的成本估计，不是统一单例E2Ebenchmark。future共享首compiled call3.763425s且部分cache命中，future各transfer/write/hash .660413/.664272s另列；init调用total已含部分IO，不能将所有IO都笼统说未计。43573节点、0–500输入、502–2000全部750双场输出、RTX5090/CPU4范围；非毫秒代理，不能省略init成本，也不将原NN或检索器速度套用本baseline。

9408 CPU4/8GB/2min实际COMPLETED0/22s，程序20.120926s：固定原两train物理预测，从实际物理值转F64直接RMSE/150mV或.0012mM，五窗×两场20项与已发布F32encode指标一致到舍入量级，最大fraction差2.4138430249304003e-10（百分数单位2.414e-8个百分点），无比例或分母错误。s12 late原值复算V .01663353860034817%（RMSE .0249503079005mV）、Ca .017832912021866223%（RMSE .213994944262nM）。不是所有位置误差均这么小：该窗最大abs V2.0787735mV/Ca8.2835904nM。仅诊断把预测同样F16舍入：s12late V .0141318673%/Ca .0190535560%，Ca反而略增；s17late V .0009929217%/Ca .0014030842%，可见量化影响但不能把剩余全归因量化。原预测没有舍入覆盖或据此选择；字典/求解器特殊先验才是比较解释的核心，不将上述对照称临床/泛化或严格历史source重放认证。

直接server A35/metric_explanation：source c5c5ed04d0a587487acb764b151c66d571c12c9cae8620c996b2026ad68219e5，registration a896e2c49c68c58a69a5f34dc037c8d9d2e1febc134b141befa26f3b0dfea86c，report c669134339ec310ff4013f138f964ef2771297da00004a46b228d72fb44d696c，真实completed_controller3485496016b3c22303ac6ff4bf0c85abd6f1278371ab7727252f41d4446ecad8。纯量化20row metric_quantization.csv5264ac6b00b86dcdf9804958d131a2c5153364dc0e401550ec45e2d5fe7c6a86，server现memory_physics/physical_resimulation_metric_audit.csv符号链接原文件，本机同路径SCP/hash同；无原NPZ/weights下载。等级experimental/partial-result，仅核冻结两train可见误差及诊断量化，未新跑预测。

A37代码状态如实保留：本轮已修改本机NeuralODE/scripts/finetune_physics.py为71015170141917bc67503e635b315f9a3dfa69ab6ecbff6518400984e11a9584，提取coupled_preflight_helpers并新增coupled-past-preflight/现场replay/freshreload/target-free FD和20ms敏感性backward（0optimizer）；数学/物理agent已静读，但尚未上传新隔离源、未过Slurm AST/94tests、未提交该GPU，不称已接线验收通过。旧S34/S0/server canonical和旧作业未改。A38仅定位冻结12val第1/2/7/8条（021/s04,s09,s29及020/s22），未写源/提交；不为扩大同强先验重模拟而包装学习收益。后续继续原两Pure阶段/完整状态可续学生，单独审计先验公平性和全路径速度，不暂停或缩小原goal。

### NODE-AI-DEPLOYMENT-TARGET-001（2026-11-07，用户排除CRN部署并更新数值目标）

provided-source：用户明确“这个太久了直接排除掉”“需要一个AI代理模型来代替CRN”，随后更新active goal：有监督预测500–2000ms精度在5%，无监督NRMSE10%以内。执行为纯AI部署，0–500一次观测初始化后自主输出/完整学习状态可续，不运行CRN反应扩散/19态数值积分或h/H+CRN耦合，也不以train full_init52态字典重模拟充当AI成绩。历史物理证据/权重/预测保留，只不再作为部署候选或继续其GPU实验；训练期约束与部署运行区分，不据此禁止离线辅助方法。

主门按既有研究者确认的病例等权整段口径：502–2000ms750帧、全43573节点，每病例V/Ca分别RMSE/150mV或1200nM后病例平均，supervised各≤5%，unsupervised各≤10%；不称逐点/逐帧/逐例保证。分窗/活动/激活指标仍报。无监督的原始标签边界用户未单独选择，因此当前明确保守假设500–2000真值不入训练/预训练/蒸馏/选模，冻结后评分；此假设是internal执行选择，不冒称用户已确认未来val政策。已见1k/2k标签的父模型不可改名严格无监督。

当前实际90test全750窗直接summary：H d172 V7.8477261370%/Ca7.1236323531%；noH56bb V8.4280371792%/Ca7.6118518362%，两者都未过supervised5%门，且监督血缘不满足strictunsup。H证据server archive/free_window_finetune_20261104/session_001/selected_test90.json689db84ee8fae0d797e18d5b480c0e37af24ce0aa2821ab4ada0e89cc4e2a5d7；noH archive/预测模型/长窗口/无H/phase20/plain_best_test_all.json a288c86098f7e355f5413ea4d109ac44812c07fd01578d1de17f724bf75776b9。noH plain_best与plain_target_best均SHA56bb，非混权重。未用近/晚case平均再开方拼整窗。040真正stateful学生同窗只现存单val020/s20：19.0344855082%/17.6801120696%（A23独立CSV3b795fb0…），不能与90test混列或当全部学生成绩。

A37未验证耦合补丁已按用户排除指示撤回：先将完整本轮71015170141917bc67503e635b315f9a3dfa69ab6ecbff6518400984e11a9584源上传唯一server源码版本710…py并核SHA；确认本机仍为该自有版本后，恢复server原namespace6f1afb70142849fa6aeea9d4946d8e6de885638c655716e116c1915b41fe5876。本机恢复后SHA完全一致；既有用户/项目代码保留，无CPU/GPU执行A37、无新shadow或优化更新。A38四val仅未执行方案，终止该路线，不据计划报进展。gen f463保留离线研究/旧复现入口，旧canonical与未改远端作业不动。

后续主线是原Pure两分支及纯AI状态学生，真实监督未来训练合法；当前候选先做原event loss wrong-sign/zero-change输出梯度对照（非CRN/no full_init）。040源码可复用的step确实只NN/graph/pool，返回完整状态+5场；旧forward只固定150步，训练仅16train/50或100ms自主段且encoder冻结，旧12val失败保留。full-window/更宽训练、无H独立分支与完整输入输出300ms均未完成。原goal不暂停、不缩小，5%/10%与纯AI部署作为新验收条件。

### NODE-AI-EVENT-OUTPUT-GRADIENT-001（2026-11-07，纯AI损失诊断，experimental）

A39/9409实际COMPLETED、ExitCode0:0、RunTime1:25，单RTX5090/CPU4/32GB/5min上限。两正式监督长窗父H d172/noH56bb，各对train019/s12、s17只用0–500ms初始化，全43573节点原RK4/1ms自主推至2000ms；固定4096节点保存原生normalized F32输出。四份预测全部冻结后才读train未来，750帧/3个500ms分组、288行统计/24次独立输出梯度计算；模型反传与优化更新均0。实际源/父/数据/预测前后哈希、标量与原field_loss event/BCE一致性、读取时机、有限值和分组完整性全部通过。无CRN导入、19态求解、full_init或字典读取；不是无监督训练或新模型精度结果。

真实预测并不支持“大量激活被旧ReLU零梯度卡住”：GT上穿组的预测sigmoid变化恰零数量均为0。在GT有非零sigmoid变化的边中，预测变化恰零仅H/s12 22/2237841、noH/s12 27/2237841、H/s17 20/888851、noH/s17 15/888851，均低于0.003%。原/新event对整750帧独立V输出的恰零梯度数量相同，四份分别0/1/2/3，分母各3072000。常值输出反例中旧event虽非零但自身梯度全0、signed可有梯度成立，但不能把人工常值反例当真实失败占比；完整state/delta/BCE等项仍有梯度。

signed主要改变变化反向处的惩罚。s12末窗1388个GT上穿边中，H439、noH499个预测变化方向相反；该组V梯度L2分别7.5644e-6→1.5404e-5、1.1818e-5→4.4524e-5，grad·(pred−true)为正并增大。反作用也保留：noH/s12中窗down组该点积−1.3726e-4→−2.5066e-4，更不利于该组独立输出一阶V误差。这里只是输出坐标梯度，非参数梯度、优化步或准确率提升，不据此替换父权重；若后续探索，只能作为最低成本同父配对的候选。数学agent只读审查与root检查不构成独立GPU重现，等级experimental，prediction/personalization/uncertainty均未新评。

直接证据全部在254：`archive/方法研究/自由窗口蒸馏/激活损失诊断/`。command.txt SHA270a7eb27f78eb86d73a96971e319dbcc55e491c993c51b18a8cb27eaa1578f4；registration.md 6e20985751e9a7f30568690c3251607602dd7a7a3a6e4553c13bda007229b6c6；report.json 0b58e8a117690f1ad246f345f236827c029976c10d644cd54e737c0bfe399799；gradient_groups.csv 0fe482ee5fab02fe79d3b8315d96088504097ddb369a949a404dee7af2f4b9ab；completed_controller.txt 823772d47205a745ff6c799ba4133e748a814821240586ddeb1965f952a54ae6。源仅server归档保留，不新增本机实验脚本/测试/预测或权重副本。主两阶段、5%/10%、纯AI替代CRN、开放终点和可续毫秒学生均未因诊断完成而关闭。

### NODE-AI-SIGNED-EVENT-TRAINING-001（2026-11-07，A40，训练中）

软件推进/enabling-result，尚无新模型精度结论。最新监督门保持完整502–2000ms、case内全场整窗RMSE/150mV或1200nM再病例平均，各≤5%；未来段无标签≤10%是独立血缘，不能混用。生产配置新增event_loss split/signed、旧checkpoint默认split，signed仅变事件变化平方项；finetune显式override并持久化。新增target-window-ms选择500–2000整750帧，旧1000–2000默认保留；达标采用≤，选择更优权重仍用<。选模窗口不改变训练loss，既有late_nrmse策略仍只用后段。

正式H d172/noH56bb各重放A24首8步全2k/4active4quiet，seed20261103+i、LR2e-6、原AdamW/噪声/clip/4096选点/严格确定性/完整BPTT、RK4/1ms/F32。各自复用A28 full的同父baseline/cases，只与其固定last8比较；不以H selected0或旧late-best作单因素对照。固定12val6active6quiet，无test或权重正式替换。相对控制双场各改善≥3%且不坏parent作为pilot，near护栏及late/last事件同时对parent/control保护；用户绝对5%另列，12val不代表90test。完整protocol和停止条件在server registration.md，不能根据新结果改门。

CPU9410（13s）因未改源码符号链接入口把旧S0插入sys.path，target_score旧签名/旧help两检查失败；9411（4s）审计子进程字符串转义失败。原source/log/controller保留R/cpu_validation_failures/{9410,9411}，非模型科学失败，未开始GPU训练。修复审计bootstrap并前后检查实际四module哈希后9412 completed0/13s：101tests全过、全staged AST和两个真实CLI通过，cpu_report SHA059b5994c07568e7cc59bb4af9685160b441062d967445a9e6434747d39f48cf，terminal2beb7e7e83109f0acefc75182369f0f5862a1ec7ed07f214f0b6a21fac1aae97，module_provenance bc38da209026dfa0974e85697f47b95c0c6fd7f57b83af65a36296c2de0a32fe。无独立type/lint配置，不虚报执行。

9413GPU preflight completed0/39s，0backward/0optimizer：各父真实train019/s17/750帧、相同seed/noise/mask下四input SHA同A28首step；新split与实际冻结旧trainer在同prediction逐parts/标量逐值相同，加regularization总loss对旧记录两臂差均0。signed finite、初始化251帧仅一次、权重/源不变及无CRN导入全过。旧A28未存原750primal，不能据标量相同称跨job整预测逐值证明。source bdb7a59c9c5b332b04eb87c1819846d469a5182cd15d832d7926edfa869a2be5（先前8209静审KeyError稿未执行），report cc2eee9c313c4b5959377016d783902bb299b475f9b4a6110813fa2a62050b3f，terminal2ddaa7685cf8d285dcdf6d8b83a4e4a0502259d8578a261ecd972cb46e6e0845。

直接server R=`/data1/mhl/PDE 心脏代码2/archive/方法研究/自由窗口蒸馏/事件方向训练对照/`。源5份独有版本仅R/code/NeuralODE，其余直接链接A28：default_config a2efabc5c979fd1cc4cf707213725700aed137d81917bd8da1b86b8d603286db；trainer7b13d2b69f3674eb62859bf15e96205f20b8967506a4b7329cead0f551cebe00；finetune_horizon f733d006ceb7f12c8a6183734b634f7cb3c202f92b65d02bfe3b9c04669b266c；test_neural_ode97cd5839c9c5cd44cade4dd35887362da7a583db4e396b208b8b6dad499876e9；test_pure_ode0e0c0b06d9be33481a8aa976485747a00c46aee0e9e59d6249ee148bc3fdf24c。source manifest513d49ec4386cdca2c9e928757a86b8ff772a9b8185d424d7319cbdff4db3988；registration be65abaf7f02479b84140958603bf92f5b0e1ad4cf5924b47e7ad77b7ccc7576；training_commands3237d9babf57c90258dcc7b7b1b2c2667e5a048549a68a8fff0b8fd0bfc2b169。

9414H_signed30min预算已实际RUNNING、9415noH_signed20min预算已PENDING，各8更新/val每8。17:37 H已有3更新、无非有限，尚无新val/完整接纳，状态须实时再查。所有PT/轨迹只server，原d172/56bb及旧作业不改。生产loss可选项通过不等于训练有效；长窗精度、真正未来无标签10%、开放终点长期准确性与可续毫秒学生仍未完成。

### NODE-AR-OBSERVATION-ONLY-LINEAGE-001（2026-11-07，A41，未来段无标签AR基线准入）

发现并实际恢复一份可复用的过去窗自监督AR，非Pure两分支或新快学生结果。固定server `/data1/mhl/PDE 心脏代码2/results/ar/full/first/baseline/best.pt` SHA9f39d68870b01e34858f03128789c579c3dd625a6d0ce3b960b668b18fbde048；run.json ba3b1985abd5f11d2933f0bd8d7b16d6e46e3106582fe8d1970d0be214ad0240，log.json4f6e24f7af089542f34afb1b072610daf8e01e518b4d06b6ba7bffc4e74581b8。直接原源code/ar/model.py9d36ea8b…、main.py6e13632c…、data.pye8610081…、ar_experiments.py35e7025f…；完整SHA与实际源码/读取记录固定在本节点CPU report.source_input_sha256，不复制原源。

静读原训练/strict验证正文与run/log后，经9416CPU实际torch.load验证：49个statekeys，reference_ar_v1/GRU64/两图层，无PCA/geometry、scratch无resume。原全run完成500×200=100000更新；selected epoch480对应96200，101次validation_within_500_ms重聚合选中score .14203043747183286与checkpoint逐值相同。全部500轮训练target_end_max_ms≤500，含100轮单步预训练；原strict锚50/125/200帧(100/250/400ms)均预测止500。固定Scaler V[-100,50]mV、Ca[0,.0012]mM；原saved policy range_policy=both、feedback_clamp=True、strict_validation=True继承，不能据未来误差换clamp。训练0–500内仍使用遮挡后续观测的数据监督，只称未来500–2000无标签，不称完全无数据监督；该监督范围满足当前保守未来标签隔离假设。

9416实际COMPLETED0/12s：直接复用S0 namespace新ReferenceOperator严格恢复，另importlib加载原model/data（不导入旧main或裸model/data）。真实train000/s00只fields(0,0,251)/u,ca,x_uni，全N坐标归一化后选固定7节点[0,7262,14524,21786,29048,36310,43572]。F32原生权重与归一化history提升F64CPU，对identity及ring图做251帧编码、decode、clamp、10步与2步prefix比较，17行全部数值差0；权重/源/原NPZ哈希前后不变，无backward/optimizer/CRN。小图只核软件，不是原43573图/GPU或未来精度认证。证据为受限partial-result，code/data支持上述软件与血缘；numerics仅小图compat，prediction/personalization/uncertainty未评。

R=`/data1/mhl/PDE 心脏代码2/archive/评估结果/AR/观测窗训练长窗评估/`；registration091efcd5dbabaa1e9b7cd20ac4735f93ad279ed7cde6a5d10da8e671d822095c；cpu_command88cb7e9ad15bed951d3c3dae4dddec1d1877dd38c8690725071142f0635089f0（旧62d07未执行稿已按用户0raise偏好改正）；report9bbb9572e024142e5ff42e47307560456248c6be8404136032a8b23d45f095d2；compatibility_quantitative.csv be3344c28d4ec4ef2d7b687f9f9ba77ef32b6bbeb279174d07c4f8b2a1ead797；cpu_terminal_controller f76fd78a353935f468ac88d9c01f6697a27d915c1d1e486a224ccf801a17ebd6。执行前ring与真实全图prefix兼容补充preflight_addendum e51a8fea0cfeddeb72631a4167cc02f25e79085810f0e7c5f009633b8d0372f3。

已注册后继单5090/CPU4/64GB15min全90test预测，所有251过去帧→750自主输出，首full预测前10帧对原model在相同真过去/真实图的20ms预测差≤1e-7，全部90预测先冻后另CPU4/16GB20min评分。当前producer/scorer尚准备，未提交/未评分，不声称10%过或精度改善。主门physical F64 RMSE/150mV及1200nM、case等权，近/中/末/late/whole与活动事件/persistence单报，不按未来score挑别的AR/PCA权重。原test开发暴露、二维合成/几何未入动力学限制保留。旧rollout最后一步未更新/返回memory，分窗完整状态API、300ms完整路径和>2k真实精度尚未通过，不能据可任意指定steps宣称主目标整体达成。无本机新脚本、权重或NPZ下载，正式父与旧作业保留。

A40最终补充（2026-11-07）：9414 H completed0/17:14、9415无H completed0/12:03，真实各8更新，9419 CPU指标重聚合completed0/3s，metadata_integrity全部通过，原逐帧→各病例windowNRMSE最大差2.1699309016298685e-13。90汇总行/360逐例行、两臂8×4配对输入指纹、source/环境/Adam8/cumulative68及only event_loss变化全部核过；不是原场/事件重新抽取，不升级独立模型认证。
固定12val整502–2000双场病例均值（150mV/1200nM）为：H parent8.8914516983%/8.0674916454%、split-last8 9.3057031643%/8.4755046663%、signed-last8 9.3124183573%/8.4800460477%；无H parent9.3890918109%/8.4384263598%、split-last8 9.3624069027%/8.3569615720%、signed-last8 9.3616591047%/8.3347609585%。H两场均坏于parent/control；无H相对control的V/Ca改善仅0.007987%/0.265654%，远未两场3%pilot门；不是减少0.007987/0.265654个百分点。末窗GT280629次事件中，H matched parent7→control0/signed0；无H parent1672→control1461→signed1392。两臂pilot均false、绝对监督5%均false；正式d172/56bb保留，不扩大本配置或把signed作为已有效方案。新whole-best/H选0与无H选8由规则另记；因果比较仅last8对last8。仅限制此两父/8步/固定12val，不据此证明所有事件损失或更大训练均不可能。
最终R/audit_report e144546bd1d31f8dbe587ab6cbfa4c1fdc5f78d584d42e51b6a317d74e6b32ad、audit_terminal d803442aebb6618f3c4df65ec26a4fcf4914471d406548504a09bb6efeb2e116；quantify源963d7b33d4eaf65d4ffc5ebc46a05eafecdf8a8de078492a7386f8ffe8c38e75，postrun注册42e30446fa714babd359efadf19893acb26885235bd18fe071433a737e5b0888。H/noH报告0379f40ad414789fb74c87b9ac5a1c5ebf1b288ba7ded3689794b9e7c4e333ff/6de96f7042df5d5e6d8ed8629b67624571c309faa24d456a8c9d40539723c9f8；last12val6705f09be62bd66a2bea9ded73d9f82dba10bae43669505689ec2f4d123afe4e/69f724291ee33af09570c92dcf286daf8250c211ae85dfb046d415600a1cb9f1。训练终态e18e035bdc04bad20ae206782052153d40ac8f1cc00e598abd4b0b6cc57a6427/1af6d9f134c403c6e51cc48887e4f40d28bc241290a94f25bc37e08d20d6cc3e。
唯一交付在NeuralODE/results/long_horizon/free_window_methods_20261103/signed_event_summary.csv fe9e38c2e1cefad35d818fe932d87360df025d2a1b2082f4bfe0eaad84b60edc、signed_event_cases.csv61837a92c2585e6e25d8d1e8865dab128a6bdf371ed3a8ee2446a6021cf61b76、signed_event_metrics.json195865043dd031baf19941a6100735779dc7c557ac94bc252f4273be39811968，本机逐SHA同。server展示只是链接R原quant文件，R/quantitative_promotion.tsv存映射，没有第二套科学文件、源码/权重/预测下载。等级experimental负结果；当前user5%/10%、可续毫秒学生与开放终点准确性不因试验完成而完成。

A41运行补充（2026-11-07）：9418全90固定test原AR/clampTrue自主750帧completed0/4:55，全部NPZ已冻结后才提交9420独立CPU20min评分。预测源77f95a9d2216dedadead6a407ccb77547042641258385045267effb6b066e8fb；producer_report56d0bd8153669594ab02d4bd6013d352eca1ced468458c93dabfff9ccf1a1ee4；真实终态e8c73959ba6831eb3b2b19f16bf037de46569fcb531240fa761efd78bbeb7e17。全部source/parent/weight与90读时机/输出完整性过，首test022/s00实际43573全图new750前10与原old10逐值差0，只有0–500输入/无futureGT。
90例每例一次的GPU模型时间均1.8748306439s、p95 1.9583369730s、max2.2243858268s；含归一化/past哈希与输出核查的CPU输入到CPU输出均2.3300248387s、p95 2.5171674099s、max2.7421144443s；不含输入磁盘读、预测NPZ写/哈希、模型加载或额外旧model兼容，非严格热重复benchmark/非300ms学生。单GPU总292.031699s是全90含导出作业主脚本时长，不能当单例推理。
9420提交时的历史快照：18:11完成17/90例；此时不能据部分病例先报整体≤10%。score源最终9429ae751fb9e254fdb522b0592e8de79349e1fbc5ef1e33e8a5e20ae1651512（原78f仅准备稿，root执行前补producer→score dataset bytes/mtime_ns一致；公式/门不变）。实际完成结果见下方NODE-AR-OBSERVATION-ONLY-FUTURE90-001，不重复提交。所有预测仅server，原AR9f39与Pure两个正式父不变。

### NODE-AR-OBSERVATION-ONLY-FUTURE90-001（2026-11-07，A41，固定过去窗AR的90test未来评分失败）

承接AR-OBSERVATION-ONLY-LINEAGE-001，固定同一9f39d688…权重、原feedback_clamp=True，无未来标签训练/验证选模、无CRN。9418已将test批022/023/024各30例、每例0–500ms输入后的750帧502:2:2000ms预测全部冻结；9420实际COMPLETED/0:0、14min20s，score_report.status=completed/passed=true仅表示来源/冻结/数据/数值输出完整性通过，**10%精度门为false**。评分无forward、backward、优化或候选选择；历史test开发暴露，不是新盲测。

主场指标从冻结normalized F32预测按saved Scaler的F32尺度/平移在F64中解码，直接算原物理误差。每例先在该窗全部43573节点×帧求RMS，V除150mV、Ca除.0012mM（1200nM），再对90例等权平均；不是先跨病例平均误差后开方。500锚帧不计入场RMSE，persistence固定真实已观测500ms场。五窗分别为502–1000、1002–1500、1502–2000、1002–2000、502–2000，帧数250/250/250/500/750。主raw指标与原normalized算法最大差仅2.9568553050474122e-8 fraction，不能将F32尺度舍入差当精度增益。以下全为NRMSE百分数：

| 评分帧时间（ms） | AR V / Ca（%） | persistence V / Ca（%） |
|---|---:|---:|
| 502–1000 | 35.7664786634 / 24.4352030102 | 29.7254622154 / 22.3054268096 |
| 1002–1500 | 46.3361872605 / 40.3652768848 | 34.6565779607 / 28.7360473334 |
| 1502–2000 | 46.3506415576 / 45.5887555063 | 34.3764810777 / 29.2100503450 |
| 1002–2000 | 46.3882149879 / 43.0920559311 | 34.5465319984 / 29.0402733678 |
| 502–2000 | 43.1771551027 / 37.9368143667 | 33.0860204124 / 27.1091159893 |

整窗V/Ca病例均值均未过10%，逐例双场≤10%为0/90；near已差，不能只称后期漂移。原canonical window_metrics/aggregate仅复用事件/front等定义；front是truth变化加权的normalized场误差，不与上述raw主场混列。激活以−20mV上穿及原20ms一对一匹配计数，TP/true为recall、2TP/(true+pred)为micro-F1；所有病例先合并事件计数。首次时间MAE按双方有首次上穿节点的分母，matched-event时间MAE按实际匹配事件数分母，空分母保留null。后窗各自用own prediction/true上一帧作边界，未真值重置预测。

整502–2000：true/pred/TP=7181661/1720196/1348285，F1=.3029221880、recall=.1877399950；first true/matched/missed节点=2659972/1396696/1263276，first-miss=.4749207886，首次MAE23.8201541352ms，matched-event MAE6.8777713911ms。末1502–2000：true/pred/TP=1935393/25025/2450，F1=.00249946695、recall=.00126589277，first true/matched/missed=1442169/8493/1433676，first-miss=.9941109537，首次MAE52.5562227717ms与matched-event MAE8.9730612245ms不能互换。按该窗真实事件>0固定43例、=0固定47例；43例中24例pred事件为0、29例TP为0，quiet47例产生14503误事件。仅称末窗活动/无活动分组，不称折返、永久熄灭或病因。全部预测finite不等于传播正确。

完整source/证据均在R=`254:/data1/mhl/PDE 心脏代码2/archive/评估结果/AR/观测窗训练长窗评估/`：registration.md 091efcd5dbabaa1e9b7cd20ac4735f93ad279ed7cde6a5d10da8e671d822095c；producer_command.txt 77f95a9d2216dedadead6a407ccb77547042641258385045267effb6b066e8fb；score_command.txt 9429ae751fb9e254fdb522b0592e8de79349e1fbc5ef1e33e8a5e20ae1651512；producer_report.json 56d0bd8153669594ab02d4bd6013d352eca1ced468458c93dabfff9ccf1a1ee4；score_report.json f8949ca141a14c2896d6ab910a36466c4ad95afee47acae26170ee534bed6daf；score_completed_controller.txt cf1cd110e4dd66157245fa9f0c869c8614f43f0bc9a3461d3bda04c4bea92cb4。原模型/源/数据读前后和producer→scorer bytes/mtime_ns均核过；这是独立进程从冻结场重算指标，未独立重跑模型。

单份交付为NeuralODE/results/long_horizon/free_window_methods_20261103/observation_only_ar_summary.csv（30行，92f7f964441c68627f2ef290169251c1993b75af6f0b5e9727dc212a56a3c70c）、observation_only_ar_cases.csv（900行，da86352d5204d34eb030e837b079fa270ab406f814462ac497f4ca2c25964a59）、observation_only_ar_metrics.json（81ac116e2ddb6c46e5927b97cfafe1a4770870f269e89e4cd6e5492aabf8de0d），本机与server原summary/case_metrics/quantitative逐SHA同。67500行per_frame_physical_nrmse.csv及预测NPZ/模型/日志仅R保留。等级experimental负结果；不能将此一权重失败推广为所有纯AI或所有未来无标签方法不可能。原AR末memory未返回/更新的接口缺口、可延续完整状态、>2k真精度与300ms路径仍未通过，不能替代Pure两分支或快学生目标。

### NODE-AR-PAST-VALIDATION-REPLAY-001（2026-11-07，A41，原≤500ms验证在当前数据重放接近）

为检验未来失败是否同时伴随原past性能失配，9422固定同一checkpoint，独立进程直接加载原code/ar/{main.py,model.py,data.py}并调用原main.validate，未改抽样/归一化/clamp或metric。原run20train/2val、geometry=None，原seed20260903（validate内部default_rng(seed+1000)），12draw交替batch020/021，STRICT_ANCHORS=(50,125,200)帧即100/250/400ms观测止点，均预测到frame250/500ms。实际为36次case-anchor评估、12draw但11个唯一病例（020/s11重复），不是36个或12个独立病例。仅读取u/ca前251帧、必要坐标/shape，未读future/full_init，无反向、优化或CRN。

原measure_forecast每次对normalized场的空间×时间RMS，aggregate对36次case-anchor等权；实际Scaler尺度150mV与F32的.0012000000569969416mM。front权重为min(1,max(|ΔVnorm|/.05,|ΔCanorm|/.02))，truth前一帧含已观测锚。旧activation_miss_rate是(true首次激活节点−双方均有激活节点)/true节点，false_activation_rate是误激活节点/真实无激活节点，首次MAE在双方有激活节点中计首次上穿时差；**没有20ms匹配限制，不等同9420的逐事件匹配指标**。horizon指标是各anchor之后指定2/20/100/250ms单帧误差，按该horizon存在的调用平均，并非新的绝对时间窗。

执行前注册六项各abs差≤.001 fraction（.1个百分点），原validation_score差≤.006，exact equality另列。9422实际COMPLETED/0:0、33s（程序31.358659s，validate含采集29.083275s），完整性和past_metric_close全部true、exact_all_scalar_equality=false。历史→本次：V .01981950833255218→.019819508384292323，Ca .015671197247381013→.01567119832098898；frontV .040395670880874→.04039567057043314，frontCa .032000101559484996→.032000103059949145；miss .017459788708211983与FPR .016684170743328702均逐值同。六项最大abs差1.5004641487625925e-9；score .14203043747183286→.14203043978720428，差2.315371422367818e-9。true/pred首次激活节点1167769/1154068、真实/预测重复激活节点438568/421936均相同，首次MAE1.5902490892293748→1.590252575432725ms（差3.4862033502225387e-6ms）。所有可对齐scalar/horizon/persistence/range/count差值保留原comparison.csv，未选择性只报六项。

原源完整SHA：main.py 6e13632c2f1e2b6f6c81fa3c4b812ae2a8357eea20ce7a1610af1516c05193f7；model.py 9d36ea8bc4a32093c0795112bc44d5f5ec220499b29fdb2d9170cab9edd55b96；data.py e86100816d130f6e689924f34c540973cd4a7369907fb42c48c282f6db62d603；ar_experiments.py 35e7025ffda130de6c6c5b383f4e5899779e3576c196ea66844dd2e961204931。R同上，past_validation_replay_command.txt 49f6ba014cb714224abe7f277edbace08c71f9c9a5dc27adc3494c3db84df99c；past_validation_replay_registration.md 4df1ddffe08b3576d13bef8a8eb5ac30809f200960d0e280107d54cbb7e96cf7；past_validation_replay_report.json 3911e74d10e446a240f7611c7837a2ca98df821dfc1fb4be6ecec4c46b382fb1；past_validation_replay_comparison.csv 05a37ab82556dd3462ba80dc9afd68fe29eff9a8f4dd781a1b7d0a0836b9c861；past_validation_replay_cases.csv 9aeb09e2ebb29287388d17bc8c8b6c54d99a221933e225d5cb81e37103531190；past_validation_replay_completed_controller.txt a587f74b60c5bfd38d41d0ab41137b3685f7c4d463b6ef50dbeec00fbfec06ca。只在server保留，不复制验证清单到results。

可确认固定权重在当前past验证协议下重现旧性能，结合9420支持其已测未来外推失败，不能把失效仅归于当前past性能整体失配。仍无历史dataset byte SHA/data_headers/原graph digest，旧log未存逐病例ID，旧4090→本次5090、历史NumPy/SciPy及精度flags不全；本次采集的past Cbytes/当前graph与前后stat不能倒推历史身份。接近门不是字节身份或唯一因果证明，也不独立复算原训练。等级experimental有限复现；不因此认证Pure、快学生、泛化或机制根因。

### NODE-STATEFUL-STUDENT-TRAINING-001 — A42纯AI完整状态学生与GT/近窗蒸馏四臂

2026-11-07，internal，experimental；阶段为目标二/有监督，H与noH分别继承正式长窗父d17208abbbe89444788c2466926525c0c84a9a1f3b1daa9df1929ef2ae64ad81、56bbf1831e77220847581cfd24bf0fee0713c5e96cd463becec3741ea98134f4，不读取旧040失败学生权重。主任务仍为test只0–500ms初始化、自身完整状态持续推进、当前502–2000ms的V/Ca病例等权整窗NRMSE各≤5%，未来无标签路线各≤10%另立血缘；这些学生不能改名无监督。全图43573节点/2ms输出750帧；每病例先跨节点×时间RMS，固定分母150mV/1200nM，再对病例等权。软件预检与pilot均不替代90test、逐例/事件或300ms端到端验收。

实际复用模块为NeuralODE/models/surrogates/distillation/stateful_student.py（SHA3b4a1e86d9a9034262fa68fd69ebb11a99c50cbee032673b59d5599f69ab2aa1）与scripts/train_stateful_student.py（当前SHA81ec222c2f71b3e333058308bae8164ca8ca684a8299530e76b14101da0a6df0）。step每10ms以NN更新V/Ca/局部h及可选区域H，同时解码2/4/6/8/10ms五帧；rollout_state返回完整10ms边界状态，可按50宏步接500ms窗口，未承诺任意2ms截断点状态接续。noH路径不调用pool/global/H模块；自身checkpoint含encoder/图/坐标/heads，load_stateful_student独立加载而不依赖父PT。未来GT只算loss、不替换状态、不重新编码未来、不截断全窗状态梯度；编码器读取全部251观测帧，训练时history_steps=16只保留末16帧反传，早帧以no_grad连续更新记忆，不是只输入末16帧（PureGraphODE.initial_state第203–221行）。部署只有NN，无CRN RHS/19态物理积分/初态字典。

R42为254服务器`/data1/mhl/PDE 心脏代码2/archive/方法研究/自由窗口蒸馏/全窗状态学生`。预检源S42=R42/code/NeuralODE，仅新模块/初版entry/既有test_pure_ode三文件，其他链接既有A40；stage1注册bf1086e81ae46a118e2aa85f997bc9bcacde30d4b7052a32d3d0ddec5d5ca351，staged_source.sha256为47de7418f44419825ee4e0b7aacbff2d111923bef895a038f8ed0645d3d5372a。9421 CPU completed0/12s，原tests共109项通过、实际导入来源/AST/CLI核过，无新增test文件；现test_pure_ode SHA0caee18af162632234da85043357fd948621eaa94942382339ef5546c8a99063。cpu_report SHA62dcad3a15dd6fa6a20bf8762851520d9c0811524bbef400d2a8caa92cad78b5，cpu_terminal_controller 0bc8cd1fb568c9e00dc1b00911c4cc86d3d8da1b7d0d32453598c8a7bbd。

9423 GPU completed0/50s：两父×两固定已暴露train019/s12,s17，实际四次完整750帧GT+.1近窗KD反向、0optimizer更新。150宏步与3×50宏步场及完整状态逐值相同，2002–2020ms有限、自有PT独立加载相同；history encoder/heads有非零有限梯度，noH未调用H路径，unused encoder未来heads冻结、teacher无梯度/文件不变。preflight_command SHA f4c45fee98a60d779e2013cc8f850a34b2c63735b203720210c0ca7e8c12868c；report a6e9291bf32339b75073af353bc5f4e060231b0d5bd9cdca6df034e01c5af336；terminal59defc1039d93c9cab31959c990824c53eca59e9dae910d23f3c015eb44bbf38；quantitative CSV1ff9f98e4f19b725977386b6f728d47584a80455c40688cbf9f6391213930e97。冷学生前向H1.597/1.002s、noH.465/.519s，反向H1.363/1.300s、noH.967/.956s，峰显存5.88–6.21GB；这是含初始化效应的单次诊断，不是热路径或CPU输出测速。初始整窗train误差28–38%，H梯度范数约5e5–8e5、noH约7e8–1.8e10，有限不等于易优化或已准确。

正式四臂冻结S2=R42/training_code/NeuralODE，仅entry从预检d3d79588bb317dccaf87582049a9ca37ac18fc67981a1bf8754380c43ec4d04d改为81ec，其他链接S42；不修改已运行依赖。training_registration.md c72e5321439ac3fc109fcdd942981a93bcd0ae323deb0d0ee4caaa5c4973825c，training_source.sha256 3b83ea952b1166ed25bd3f3cd7a14583caa161a11a2744e7749262935544c960。9424 CPU completed0/3s只读header/stat建计划：seed20261108的600train排列前32例，四次独立洗牌遍历同32例；前32更新end1000、次32end1500、末64end2000，全部input0–500，自由状态rollout。training_plan.json 8e4cb0f2306e31881c08fdee1c4d5a62cd3443a731b508bf48ce42d3dab54d69；plan report5003dce3e6651d08561b8783e634c4290fe33920a1d5aa2766604ea998ad2b3a，terminal b07f40b866df26c14c7f820daffee45ed405bf2742a2401907d86ce1853e833a。固定A24的12val名单10a4e76b7a68dc59f712f824d81d76acc747f6e5b59f455c536a996e2c4ce6c5（6末窗活动/6静默），未新增test。

四臂H_GT/noH_GT/H_KD/noH_KD于19:15实际提交9425/9426/9427/9428，分别15/15/20/20min，单5090/4CPU64G；training_commands.txt a317d4eb66114912c55d25459376dfb749d1857add62d5927373f9686d4f5dcb。fresh AdamW lr5e-5、clip1、原historynoise.002/4096节点、原split event和其他field项，最高F32/TF32false/CUBLAS:4096:8确定性。GT/KD仅KD权重0/.1差异，要求每一步history/noise/target/mask四SHA跨臂一致、同支初始权重一致。KD只用自己教师从cleanpast自主预测的502–1000场，32例GPU内存cache约2.79GB、无teacher隐态缓存/无磁盘库；teacher缓存启动成本另记。只初始/末128两次12val，无中间选最好或test。pilot需双场相对初始及正式teacher均改善至少3%、near场≤1.05teacher及F1≥teacher−.02、late与末窗matched/recall不降、active6零预测/零匹配不增、quiet6 false不增；绝对5%另门。规则在看新val之前冻结，不以pilot通过替代用户门。

19:34核查：9425已完成128/128更新并保存last.pt，但最终验证仅3/12后达15min上限，真实TIMEOUT/ExitCode0:15/15:20，原report仍running，不能写completed。固定last.pt SHA38f94c93bad993dee5427726fcd0009234bb9c869acef8b0fa509a2c78cc817e，report bfc9b2fc28813900db0f8625b88a3d128be13e81674ead9ddc777fdb781ae6c2，slurm_timeout.txt be4612f1a5b503c793cff0dcc5a5aa9c6f549c4bfae50468749def0d34e0faa6。9426当时运行、9427/28排队；历史状态必须实时查，不自动取消/延长/重训。独立只补固定权重12val的9429已于19:41提交（12min/单5090/4CPU64G），不构造优化器、不改原report/原job、不选其他权重；恢复源recover_evaluation_command.txt b039d6117d81cea41a8ca583717b005600e03ccf8f0917fe9e4e2ec6dcd88506、recovery_registration.md 5836bcac17f229239ee9d244d6021e024ecea8bd76af081fe180e8d0ea5be9a9。仅H_GT/recovered_evaluation增量after_val/report，复用canonical evaluate/aggregate；原TIMEOUT与补评终态必须分开，待9429真实完成后再记录完整精度。

量化源quantify_training_command.txt旧14f387ab1ade48f0607a85242e49d8a61f26c4875e66f2a79d4796c49d982a2e尚未执行，原稿要求四原job completed，现待最小适配上述补评来源；科学门不变。8快照（两支正式teacher/初始学生/GT128/KD128）拟120汇总/480逐例，从saved750逐帧RMS重新形成case-window RMS再病例均值；事件只对saved counts重聚合，不是原场重抽事件或独立预测。所有参数/状态/日志/独有源只留254原R，之后只量化交付现有results。仍没有新5%或300ms结果，长期>2k准确性亦未验证，目标未完成。

A42运行更正补充（2026-11-07 19:52）：9426无H_GT也完成128更新后finalval未完成而TIMEOUT0:15/15:27，没有after_val。原report11ee70149c5b66b6c08693dd16caa409728ad30160cf57b6786cba12c6c5c56b仍running；last.pt cda793fd35e2eefd254b623a20b07b5214c32b63b16b76fd9f4e1e24f37e7baa；baseline1b02534e7cde9abde3849123d7f8c9e01bdb356a0c91266dfd5b9f03ef79a2c4；真实slurm_timeout b1f655e4e42d76b044b7a68c04718aa617f5f3b7fb9f534d1691b19e535bd9be。root给原最终验证的时限估计偏短；保留失败记录，不重新训练或自动延长。通用固定权重补评源recover_fixed_evaluation_command.txt 99c1e4e2a3a774b920067600901440a61082b0bd984b276ce77ab41d06bdbe80经实际diff静审后，凭noH_GT/recovery_registration.json 5fa0df5999329e2d57f128abb3f2ac9b6144ce9d790a05b42f91a12cbc3533d0提交独立9434，12min单5090/4CPU64G、只补原12case，不训练/选模。真实作业ID是9434，不能按序猜为9430。原H补评9429/b039不变。两GT补评均须真实完成后才能报告完整均值。
当前量化源b08437e3ac40f6d7436f023c7cd3de49a69fe7f8186a2cc478de082978a30c69未执行；仅适配原9425/26 TIMEOUT/running128与各自独立9429/9434 completed0证据，KD两臂仍要求原COMPLETED0。旧14f3/3e2在server R42/historical保留唯一历史版本，未改变17科学门、5%目标、配对输入SHA、8快照与120/480行口径，不提前读新val后改门。

#### A42最终量化：9482完成，四臂负结果，9428调度器终态仍为GAP

2026-11-07完成；证据等级仍为 **internal / experimental**，不升级agent-verified。固定32个train病例、每臂128次更新与1000→1500→2000ms课程均已结束。四个学生都保留自身完整h/可选H推进，未来GT只在训练loss使用；这些有监督父血缘/学生不能改称未来无标签模型。正式H/noH父d172/56bb均保留，不替换为本次学生，也不扩大这套10ms/128更新配置；本负结果不能推出所有完整状态模型都不可行。

9482通过`srun`取得Slurm 4CPU/16GB/3min，实际 **COMPLETED/ExitCode0:0/26s**（程序24.332502s），没有本机或登录节点数值运行。8个去重快照=两正式教师+两分支初始学生+四个last128，固定12val（6末窗活动、6末窗静默），得到 **120汇总/480逐例**；CSV物理行数121/481含表头。四臂全部128步history/observed/target/loss_nodes四SHA对齐，同分支GT/KD初始state hash及除测速外的field/frame/event指标相同；checkpoint/optimizer记录128、规范来源/计划/Scaler/严格确定性、旧strict reload检查均通过。两KD均从原训练report核32个field-only GPU缓存、2,788,672,000字节、无teacher hiddenstate/磁盘缓存，未把补评report当缓存证据。

本表是同一固定12val、502–2000ms的750帧×43573节点整窗NRMSE：先每病例/每场跨时空RMS，再对12个病例的fraction等权平均，不是跨病例合并RMS或逐帧NRMSE算术平均。固定声明分母V=150mV、Ca=1200nM；沿用父F32 Scaler（Ca实际F32尺度0.0012000000569969416mM），没有改归一化口径。下表显示百分数，原JSON/CSV保存fraction。

| 分支/快照 | V NRMSE % | Ca NRMSE % | V/Ca相对正式教师误差增加 % | 独立双场≤5% | pilot |
|---|---:|---:|---:|---|---|
| H正式教师 | 8.891452 | 8.067492 | — | 未过 | 对照 |
| H_GT last128 | 15.561142 | 14.534512 | 75.0124 / 80.1615 | false | reject |
| H_KD last128 | 15.332984 | 14.670855 | 72.4463 / 81.8515 | false | reject |
| noH正式教师 | 9.389092 | 8.438426 | — | 未过 | 对照 |
| noH_GT last128 | 13.969244 | 13.893620 | 48.7816 / 64.6470 | false | reject |
| noH_KD last128 | 19.306035 | 17.541497 | 105.6220 / 107.8764 | false | reject |

四臂均比各自冷初始化改善（H初始30.488937/33.199355%，noH初始27.206208/34.431655%），但都差于正式教师，不能把“较冷初始化改善”写成5%通过。完整4×17项预登记pilot判定保存在`training_quantitative.json.gates`，各组如下，T/F表示对应门通过/失败：whole四项顺序为[V对initial、V对teacher、Ca对initial、Ca对teacher]；near三项为[V≤1.05teacher、Ca≤1.05teacher、activation F1≥teacher−.02]；late与last各五项为[TP不降、recall不降、active6零预测不增、active6零匹配不增、quiet6误事件不增]。

| 臂 | whole四项 | near三项 | late1000–2000五项 | last1500–2000五项 |
|---|---|---|---|---|
| H_GT | T/F/T/F | F/F/F | F/F/T/T/F | T/T/T/T/F |
| H_KD | T/F/T/F | F/F/F | F/F/T/F/F | T/T/T/T/F |
| noH_GT | T/F/T/F | F/F/F | F/F/F/F/T | F/F/F/F/T |
| noH_KD | T/F/T/F | F/F/F | F/F/T/T/F | T/T/T/T/F |

所有4个absolute_5pct_passed与pilot_passed均false；17门未改，空事件比值保留null。KD相对GT效应仅描述：定义`1−KD/GT`，分母为同分支GT last128、同12val同窗的病例等权NRMSE；H的V改善1.466204%，Ca恶化0.938060%；noH的V/Ca分别恶化38.203868%/26.255775%。相对teacher增幅的分母则为对应正式teacher，不能混成百分点或KD对teacher的新准入门。

运行来源必须分层保留：9425/H_GT、9426/noH_GT、9427/H_KD原作业均完成128更新后在最终验证TIMEOUT，原report保持running，分别用固定last128独立补评9429/9434/9452，三补评均真实COMPLETED0且只评原12例，无训练/更新/选模。9428/noH_KD内部report已completed128、旧checks真且after_val完整12，但调度器记录在MinJobAge后消失，没有保存终态；真实`missing_terminal_controller.txt`仅为`slurm_load_jobs error: Invalid job id specified`。**不得写9428或四原作业全COMPLETED0**。独立缺口注册`scheduler_gap_registration.json` SHA7f906342c769b2a24f9ad3d0b5d95ddffcd50bdcad7206a5fd4cc0307971ce7a固定9428 report/last/after/query四哈希；仅允许负结果量化，其余完整性门不变。

9482最终状态和交付JSON均为`status=quantified_with_scheduler_gap, quantification_completed=true, metadata_complete=false, scheduler_terminal_verified=false, passed=false`。该passed=false保留元数据GAP，不等于量化未运行；反之9482退出0也不等于元数据认证全过。剩余已注册完整性检查没有false，17科学门/5%独立失败也不能被GAP遮掉。此次只重聚合已保存750帧RMS、病例窗与事件counts，**不是**独立raw预测/GT重算、真实参数梯度重放、90test或300ms测速，也没有证明2000ms以后的准确性。

直接服务器根`R42=/data1/mhl/PDE 心脏代码2/archive/方法研究/自由窗口蒸馏/全窗状态学生`。模型/训练entry及S2 manifest/plan/注册的完整SHA已在本节点前文，不复制源码；最终量化及恢复证据如下（SHA256）：

- `R42/quantify_training_command.txt`：20d3bdaa4f95ce357b0ddb0b8cb656e84357f03e4fa6737f7892c831c71ca53c；仅CPU读取metadata与重聚合，旧db3/前版仅server `historical/`保留。
- `R42/quantify_training_report.json`：f1095c65c311753655bcd17b71af297e1cb71112f80cfcd39efbcc9dfe168c9c；`quant_terminal_controller.txt`：cb346e3c5a555694f2bb79b84c8adbf46a98b5fd2512a165c0fb122b3b1d2ebf。原运行日志`quant-srun-9482.{out,err}`只server。
- `R42/training_summary.csv`（120行）：1f0500f6a95fbd03c09574d93a394e3199c97450a25110010447fd1019107751；`training_case_metrics.csv`（480行）：a77784ee9d3052099f09ee5a6a05cf54c59533fca15a98bbd50688311f24d2b1；`training_quantitative.json`：78ce863269f9c7bf6e33aa85abbb5a19dc6944eae060cf347d89479f4710dce1。actual SHA与report.outputs逐项一致。
- `R42/H_GT/recovered_evaluation/{report.json,slurm_completed.txt}`：3e8da21ad094fedfc14da2dbcfdaa12de9a73a202e5eea71d5e147db97f2fe05 / 179ea10542dc4d89afa0009320f65bf41b8329669ef4c625a27064f8f1b89a28；对应源b039d6117d81cea41a8ca583717b005600e03ccf8f0917fe9e4e2ec6dcd88506。
- `R42/noH_GT/recovered_evaluation/{report.json,slurm_completed.txt}`：4cedc0b1d67d738dd7b53938c98e829f43c202b4538779dd6ff7af67df920626 / 84c12e2949473520455a299781af3a43fc1b85c104416ce192f50227f201b614。
- `R42/H_KD/recovered_evaluation/{report.json,slurm_completed.txt}`：d319975e754cf609d40dec5a9e813659c54e5119090b8280dca1a7d3a6e93977 / eafc744de6690cf4a49e4ac4f0c2a85c09ec762d8ebcb44f7a9970cfa812de3e。两通用补评同一源`recover_fixed_evaluation_command.txt`99c1e4e2a3a774b920067600901440a61082b0bd984b276ce77ab41d06bdbe80；各自JSON注册5fa0df5999329e2d57f128abb3f2ac9b6144ce9d790a05b42f91a12cbc3533d0 / f33d02794fdbe9b9c518c2399776180605b32ffc50d745cee7eb82f21e9cbc48，绑定各原report/PT/baseline/TIMEOUT四SHA。
- `R42/noH_KD/{report.json,last.pt,after_val.json,missing_terminal_controller.txt}`：6df9512c3672193a8d97532397c4202de99dfe7807f0d696506f5dc01d153a85 / 0b890c8bc620709bdafbc201bd63dc6ba26d0ebb3d23e37140849e9b12e3b20e / 7741fb001643c1f47ff71b46bdd1be6b71ab43435d2f0d0b33289f156f2864fe / e7cbc19b304ce7fb323ea1ccae489c74fbc1bdf5635781d0999740708566b8df；没有9428终态替代文件。

量化交付复用现有`NeuralODE/results/long_horizon/free_window_methods_20261103/stateful_student_{summary.csv,cases.csv,metrics.json}`，对应上面三份原量化及同SHA；server展示用符号链接指R42原文件，本机只一份小量化。PT/NPZ/源/日志/校验清单不下载、不进入交付目录。此完成补充覆盖本节点先前“量化未执行/补评排队”的历史状态，不改其失败记录。

### NODE-PHYSICS-INFORMED-NEURAL-STATE-001 — A43未来无标签纯AI状态原型（局部连接使能；32步小试提前失败，见最终补充）

2026-11-07，internal，architecture为conjecture，当前仅源码实现/可审设计，不是实验精度结果。从scratch PureGraphODE历史编码器出发，不加载任何看过500ms以后标签的Pure/A42权重。输入完整0–500ms V/Ca，状态为(packed V/Ca/h/可选H,q19)，q19由NN估计并真正反馈下一NN步，既不用52个完整q0模板，也不用过去CRN重模拟给q500。物理固定尺度是声明先验，不是真实隐态监督。部署每2ms仅调用NN；未来500–2000标签不用于训练/预训练/蒸馏/选模。当前只准备20ms零更新连接probe，尚未训练或评分未来，不声称满足10%/长期准确性/300ms。

拟复用新模块NeuralODE/models/surrogates/distillation/physical_state_student.py，接口initial_state(history)->(packed,q19)、step(state)->(next,field)、rollout_state、physical_path(state,tau)。单步局部学习路径C(s,tau)满足C(s,0)=当前21物理态，C(s,2)严格等于实际下一NN状态的V/Ca/q。训练采tau∈[0,1.98]，delta=.02ms，用D^-1[C(s,tau+delta)−Phi_delta(C(s,tau))]/delta约束该路径。Phi仅训练期调用：全图F32 V扩散+原clip[-100,50]，选节点的原离子F64 RK4再转F32；不是部署求解器、不是把2ms数据冒充.02ms真值，也不是连续CRN残差或已精确复现v10整轨迹。A16与原全2000ms producer身份/重放缺口保留。

root已在现有models/physics/crn_physics.py新增micro_map_defect(left21,right21,nodes,physical_lap,physics,dt_ms=.02)，SHAa787c194d7af806f7c0bd1e900db7ef70f58d4ddf351c80405cae1a1b20775c7，尚未Slurm运行；两端及map输入不detach，物理单位按norm_scales转成每ms无量纲缺陷，loss为两场/15门/4隐藏浓度三个group MSE之和，各组另报。默认只有过去自监督/物理约束；若未来添加真实q0或过去生成q500标签必须另立额外先验分支。

R43拟为254的archive/方法研究/无标签物理约束/纯AI状态推进。唯一拟GPUprobe固定train019/s12，仅fields(12,0,251)，fresh H、20ms NN自主预测、0optimizer更新。最后2ms取tau1.98使物理缺陷右端就是部署端点，检查V/Ca头、q头、编码器真实反向梯度有限/非零，q扰动对未来场有影响，完整状态两块一致，NN预测期间CRN调用数0；只一个V头参数方向FD，预登记eps.01、abs差≤1e-4+.05max(|AD|,|FD|)，不按结果调eps。先现有CPU单元检查再8min/单5090/4CPU64G真图probe，所有执行经254 Slurm，尚未提交。物理图为记忆物理读出/preflight/generator_graph.npz，SHAf0076846834b5632a0362395adc4edae6f0c161c175d8bcc11e8c5a48453cd03；batch019 b26d33b2634676b0b808c97eb54208b452c5b4ed6a5d5f7caf8f1add6dea5dd1。源码/实际构造/探针SHA和终态待落盘后补，不能以方案写完记为可训或已达标。

A43代码与CPU完成补充（2026-11-07 20:06）：实际新增PhysicalStateStudent模块a75a92579a905f866b5a48d0e844464e1a51ccb3cb8c139ed818455a4d8138a7，既有test_pure_ode扩4项后7bb026772079db42b21ff93e2b1f95ca50f74af625f93b05d825970e009f063b，micro_map helper仍a787。state q顺序为[m,h,j,oa,oi,ua,ui,xr,xs,d,f,fCa,u,v,w,Nai,Ki,Caup,Carel]，full21=[V,q[:17],Ca,q[17:]]；门/浓度由学习target和softplus学习rate的指数混合参数化，V为学习rate，不是CRN解析解。时间路径的2ms结果直接成为step的场/q，不另设与部署无关的辅助端点。
R43/code/NeuralODE仅3份改变源实际冻结，其余34份链接原S2；source_manifest.json SHA5979a9498b06a350e5a3d2ebe98b57f1c2344557c8ca197352787b25c0022ff8，registration.md f3b407fcee4436116c11698232fd7abfe64eb2e2b4a99fd68dac448cbed58931。未改A42/S2任何依赖，也未执行本机项目代码或下载权重/NPZ。
9440 CPU9s FAILED1，113tests里3errors源于归档脚本resolve后修改sys.path，导致旧finetune_horizon及旧CRN被导入；原失败report/driver在R43/cpu_failures/9440、cpu_failed_9440_controller.txt与原Slurm日志保留。root未改生产源/测试或移除检查，只将driver显式预载新核心，并按实际canonical源路径和SHA核查。最终CPU driver46218588c07eb9868a42dabc831e1e4588f3643e6dd01e455d3cf7c279e02f71；9443 COMPLETED0/9s，113tests全过、37源AST/前后hash与实际module来源全部过。cpu_report dc78f37ea14c1cf47760253efee4941815cbba5ed4abd70f1898e44455be8fb2，cpu_terminal_controller7ac0b216ff12db1d2fc72096e5688ba9f0be166e7abf69c9482c912cc2421bf5。仅支持软件端点/反馈/接续与梯度实现，没有未来精度结果。
首次GPU/FD执行前，root按全20ms V头偏置增益约1050mV/单位，将FD扰动从±.01改为±.001（约10.5mV→1.05mV），分母.002，abs1e-4+relative.05容差不变。这是在未运行GPU或读取FD结果前的数值尺度修正，旧5042未执行稿server historical保留。最终probe_command afdf224d33266af061f60b9add43e7cd2653f8a826afe2658f74c986c83d9ebe、GPU addendum gpu_registration.md24af0e7e1eb68caf2698d5f06ff69d5030c51ec61c99d0b0c58a048aaa192397。root实际全文审后于20:06提交唯一9447，8min/单5090/4CPU64G，当前排队；CPU通过不等于GPU已经通过。不得把此20ms0更新连接probe计为500–2000ms训练或10%准确性通过，正式训练与学生权重恢复入口尚未实现。

A42第三臂补评补充（2026-11-07 20:09）：H_KD9427同样128更新后最终val中断，真实TIMEOUT0:15/20:27；原report defd7ce90bcbce5fb5380c392cc608982c7e0a58ba7d6060ed1abd704a77deef、last889d2e4f26fd44c1fcc61688f95e19faae00c582554379d68e241b13e06cc940、baseline4151ea5d580587b6b2cd25f42248837b13f385107925af8f4b775548d9e3c410、slurm_timeout ad83ee82538aa4fc62fdf232ef2598b2642fa29ab21dc2672b90cf517e6f65b2不变，after_val未落盘。继续使用同一个generic99c补评源，H_KD/recovery_registration.json f33d02794fdbe9b9c518c2399776180605b32ffc50d745cee7eb82f21e9cbc48固定其父d172/weight.1/四输入hash，单独12min固定12val的9452已提交，不重新训练或覆盖原report。当前需查noH_KD9428以及三个补评9429/9434/9452真实终态，A43另查9447。量化稿待统一recovery来源映射锁源，未读新val后改任何科学门；尚无完整四臂新精度结论。

A42量化准备最终源更新（未执行/待root最终复核）：R42/quantify_training_command.txt SHA db3ec42500e1ec80b0d8ab493f1461a5549ce6370270db2ba931d8643dbd835c，将H_GT9425→9429、noH_GT9426→9434、H_KD9427→9452统一恢复来源映射；noH_KD9428仍需原completed0。旧b084在server historical/quantify_training_two_GT_recoveries.txt保留。指标公式、17门、5%绝对门及8快照/120汇总/480逐例不变。先实时核全部终态、实际审源，再提交一次有界CPU汇总；不能在补评未完成时运行或把原TIMEOUT报告改为completed。

### A43实际执行补充：原FD失败、局部判因与32步训练提前停止（2026-11-07）

本补充覆盖上文“9447排队/尚无训练入口”的历史状态，不改原失败材料。9447实际FAILED/1:0、15s，固定train019/s12、freshH/seed20261109、0–500输入后20ms自主，0optimizer更新。共享path的0/2ms端点、整state两块接续bitwise、q扰动影响未来场、部署CRN.forward/ionic_step调用均0、物理loss真实反向到V/Ca/q/encoder/pathhead/qhead有限非零等门均过；唯一single_parameter_fd=false。AD=-45.189674377441406，eps=.001中央FD=-41.369366587539425，abs差3.8203077899019817>原容差2.2595837188720704；中心loss4.631885977938706、minus/plus4.649448656482734/4.566709923307656。原probe_command afdf224d…、probe_report.json SHA5feaf30c7331971a963cc9dfd79f1be663d321dd203e935fc913d2d80d5301ee、probe_observed_terminal.txt04b82ca9c4228d10cb656016501085809759e410f2b5e9d3bec6e47c5be9a42a保持FAILED，不因后继换步长而改pass。

另行预登记的单次gradient_diagnostic/command.txt e0815c88816efec771d0a2ce3248eae738616e4b98f81d71ee7c4abae844b392与registration.md247362e61fecb2a77b299d7bf8a920fdc9fff21fd421b00d90b7788b7ad7da53，于9483真实COMPLETED/0:0、17s，2次backward/0optimizer。相同源/seed/输入的中心loss、21分量loss与两份完整末态Cbytes逐值重现9447；100个named_parameters含None/presence全覆盖，checkpoint/plain梯度all_bitwise、all_finite均true。预先固定全部eps=.001/.0005/.00025给中央FD=-41.3693665875/-44.2302885340/-44.9495391724，AD两路径同为-45.1896743774，abs差3.8203077899/.9593858434/.2401352050，epsilon每减半误差约缩小4倍，符合二阶中央差分的有限尺度曲率项，不是“四阶积分通过”。实际监测的4个离子RKstage之V<-40分支、m的|V+47.13|<EPS掩码、浓度floor掩码与所选节点V扩散clip掩码无变化；中心最大指数24.7506未到60。仅排除此点由checkpoint改变梯度的解释，支持有限尺度曲率，不证明所有物理分支光滑、两路径无共同错误或F32量化完全无影响。report.json dfe77f9e03883594ac0756a482303a4a78d1ef5ce2559bdde0051d32d5c03760、terminal_controller.txt82919e1934c8fb292e4bbcc0f63606252fadde9cd7f36cea54fe83de55ad25a4、gradients.csv04a01fbe0e1a249cb6afe8860b023fe24eda0a0dcc7a0d78b26272e1363d2ba7、physical_branches.csvcd20b8291a469175b0438f1abb8c98d0c983f837d4164d9f6e33ce669898cb86仅server原目录；诊断完成不是原FD门通过或自动训练许可。

独立S44正式训练入口在同R43/training_code/NeuralODE，仅更新entry/models/既有test并链接其余现存源，不复制整工程。scripts/train_physical_state_student.py SHA30a2177ed34cbdb7e76c310917ca9de8c41ae639d03976bd7be2b466974b07db；models/surrogates/distillation/physical_state_student.py f72182049a861c5bd4b59d54ae25829cda4fdd336ce00694e35aef757e5f7340新增自有PT strict loader/通用rollout，step/path算术继承a75a；tests/test_pure_ode.py bc1ca0c3389e9776b48f1b12851279db0b5a492e5275bed1605e82f03604ad39，helper仍a787。training_source_manifest.json07f5870092d0cf59203d0ccc8bc075d365b74f04a2875f6af968b27512f53585；training_entry_registration.md9ea252ad76c1bb8c50287e5e0fb43b9a644968d1cfc777c25e25d7353a33d50c。9481实际Slurm srun/4CPU8G/COMPLETED0/18s：115既有tests、CLI help及真实模块来源/哈希均过，training_cpu_report.json0ad640f6a1e6cf7b9e776bb73a25d3d8182eef5296896df8a84b404739950fda，training_cpu_terminal_controller.txt09f85202f77aa0289c15d0550cc30d6dd0e838f20f0a11ce5be8265bc10d0181。软件/PT接口通过不认证本次长窗last或真实隐态。

正式pilot在任何优化前固定：training_pilot_registration.md365818e66576c478c02fbaf77192f12a431849fedbb6fe0c7a816fff28fdeb7d，training_plan.jsond46f1a5b6d141af6784d3c3b3bb22fa373de84df1152174cb186a9f1d53e262e，training_launch.sh7d35f9cded44646030239187fe035a5947bd391b3b306d8c4e16dca576a0f9c2。H/noH各scratch、固定trainID[0,78,156,234,312,390,468,546]共8unique×4cycle=32计划更新，prefix100/200/300/200ms、物理终点500/1000/2000/2000ms，LR1e-4/freshAdamW/clip1/seed20261109+i/highestF32/TF32off/strict deterministic。每update只一次fields(sample,0,251)，past target由同tensor切；loss为past field_loss + .01*(3个past与8个future锚点分组map MSE的各自均值) + .01*((past自推到500的q−完整观测编码500的q)/q_scale)^2均值。两个q均是估计，不是真q监督。默认memory_constraint=none令encoder reg实际0；无500–2000 labels/教师PT/字典/真实q、无futureval选模，固定last，不将残差当NRMSE。未来全750步及整defect块非重入checkpoint、不detach，末tau=1.98的right为实际nextstate。每臂限45min，失败不自动续训。

两臂在同job的完整2000ms零更新反向先过：H18.994033s/峰16.231761GB/总gradnorm3050.6553，noH15.114717s/15.231256GB/160.8501，loss/state均finite且权重不变。此仅准入一次完整shape，不保证后续优化稳定。实时读取的实际终态已是：

| 分支/job | 实际终态 | 日志已完成更新 | 失败尝试与终点 | 有限forward total / future physics loss |
|---|---|---:|---|---:|
| H9490 | FAILED1:0/2:02，21:02:42结束 | 13 | 第14，train015/s18，prefix200→physics1000 | 1.2264777648e49 / 1.2264777648e51 |
| noH9491 | FAILED1:0/1:59，21:04:41结束 | 16 | 第17，train005/s06，prefix300→physics2000 | 3.7793202257e50 / 3.7793202257e52 |

两次均在loss.backward后、optimizer.step前的clip_grad_norm_(error_if_nonfinite=True)因总L2范数非有限退出。不能仅凭异常断言所有梯度分量NaN/Inf，未区分分量异常与F32范数累计溢出；也不是OOM或未来精度评分失败。report仍status=training/current_attempt.before_backward，不能改写为completed；末尾own strictreload/source-after检查未执行。按日志及原atomic save时序，last止于13/16，本次只核文件SHA、未独立load其tensor/update计数：training_H/{report,last.pt,terminal_controller.txt} SHA157c1a0d80ac7542baebec408e9743fdc72952af661f3559d811503308e97d68 / 8ac7ee5792858ede92e28eaafb6f5fbd10c443843780e877603ac662caff9cf1 / 8d8dc9a7038ab4ea25305f6df87de6180e63ea5d75ec03786970b7d3cdb72566；training_noH对应9e18ddd9611bdc861f4b665ef1418d30160b0297e5bfa23f6d6723de0726e19e / ad017fa0f5c7c795b767cfcfd73648e9870ceabc85a6db6cc215b629ceb4160b / d5b18d665a1b39be7fec0f856cf9dc7a996fbca21bcb5ef0a10947d79d1af0d1。两err相同内容SHA65e1cd897b4dac287416f604d73a93f9cb93dd003d6d53f3987e7d331bb107ed，原日志、PT及源只server保留，不自动重试或放宽门。

执行基础设施单列：本轮sbatch写系统盘曾I/O失败/根盘100%，root仅迁本人/home/mhl/.cache/uv到/data1/mhl/.cache/uv并在原址建symlink，逐文件SHA清单/验证日志在archive/整理记录/服务器缓存迁移/{uv_files_before.sha256,uv_files_after_check.txt,migration.csv}，SHAe0d8f384240bee3ff8ffb6113a79e8e728c910b56adad13df428ce1cb5a24621 / 87d765e753d288bcd4620d0a018383dc5ffd92de3487d33d8e68278ce950dd59 / 34cec94f7045ed5539670efe1e223fe763311e96e0d1241db6ba957495b3fd52。迁移未消除系统盘持续写满风险；本次后续df快照/为97%且余28G，不把历史100%冒称始终当前100%。9481/9482/9483均有真实Slurm分配与terminal，srun替代sbatch不是登录节点计算，未取消旧作业。7186_2依root记录自然结束，当前只读squeue见7186_3运行及后续array pending，本任务未改任何作业。

证据上限为experimental使能与训练partial failure：A43从未使用>500ms动态标签；仅past自监督/无标签物理约束/两estimated-q一致性，尚无未来NRMSE≤10%、完整90test、长期稳定或300ms速度结果，q可识别与原map/生成器重放及时间分辨率GAP均保留。不能以CPU/局部FD或单次fullshape准入替代用户精度目标，也不能从两次失败推广为所有纯AI状态方法不可能。正式d172/56bb与A42结果不替换；本次四doc收尾不新增实验许可。
### A43失败回放9492：真实NaN梯度与当前离散loss内部放大（2026-11-07）

在不改9490/9491、S43/S44源码/损失/clip或PT的前提下，R43/failure_diagnostic/command.txt SHAe873af21db058afacd3fa752e04404fa623ae79ce77bd3395f99c2afcbbd8d1d、registration.md a6bd8f1011c441e0583694af2bed75dd4b7392fce2443d84f55d0e4d60eeb7e3先冻结，9492实际Slurm单5090/4CPU64GB/3min上限，COMPLETED/0:0、29s（程序28.503220s）。依次仅加载各自last13/16，不恢复/实例化optimizer；load之后按原seed+failedIndex重置，重放原失败case/prefix/end。两臂5个input SHA严格同，total与全部part按预登记1e-12 abs/rel门重现，原tau、模型参数/buffer、data stat与所有来源/PT/report前后不变。actual strict loader核saved.updates=13/16及source/protocol同原；这是后继回放的核查，不补写原训练已完成32步或末尾验收。

反向各完成1次且无参数更新。H检测到112074个NaN梯度分量、noH98108个，Inf均0；两者原Float32 foreach→stack norm算术与Float64 L2均NaN，f32_norm_overflow_with_finite_components均false。因而先前仅凭clip异常未能区分的解释已收紧：本次确有非有限梯度分量，**不是仅由一批有限梯度的Float32范数平方累计溢出**。没有调用/禁用clip_grad_norm_、没有缩放梯度或修改error_if_nonfinite。forward总loss仍为约1.22648e49/3.77932e50且finite，并不保证其导数finite。

NN物理路径末锚左/右V范围下界：H998+1.98→1000ms为−117.513321/−117.516373mV，noH1998+1.98→2000ms为−323.084137/−323.090027mV，已越出声明V范围；当前loss微映射在离子步骤前把扩散后V clip到−100mV。实际H926ms锚（tau1.6803438663）的128所选节点组，RKstage1 m范围约.498，stage2 m最小−3.0368385，stage3 m最大21.2284783，stage4 m最小−926147.2797、V最大93739.7008mV，直接显示内部阶段放大。这里是同一锚点的分量极值范围，**未保存同一单细胞逐stage轨迹，不能当作已追踪的同节点数列**；所有stage/state统计均区分forward与checkpoint recompute，后者可因非重入early-stop只捕获部分阶段。

该锚初始m的实际RHS有效时间常数最小tau+EPS=.0014083992676545832ms，.02/min_tau=14.2005186024；冻结标量门控近似的RK4放大函数|1−z+z²/2−z³/6+z⁴/24|=1304.71945653。此为局部冻结门控警示，不是全耦合非线性系统稳定性证明。NN超出V范围、估计q下当前.02显式离子map严重内部放大、以及loss反向真实NaN形成一致的有限诊断链；未通过反事实干预确定哪一项是唯一根因，也不证明所有物理约束或所有AI方法失败。原v10 producer身份/完整重放、时间分辨率、off-manifold状态与q可识别性GAP保留；不能仅关有限门或调低LR后称问题解决。

本次report.status=completed/metadata_integrity_passed=true表示两次固定失败成功重现，非梯度或模型通过。直接证据：R43/failure_diagnostic/report.json4b6382a351e35b9b6aed8054974a40b4b5eabdb19f8ef0a17d33b7a4170a9451；terminal_controller.txt00b4ee9fd8833a0793a1a21d927653768d78e10530d27ccd9361c6f3a2c312c6；gradient_components.csv a351c918c4a24612d7c49be068275b2d17ee1ab746a7603a56005d30713dc978，所有逐锚/实际stage小统计在同report，不保存大Tensor或新GT数据。未增加病例、未来标签、精度评分或新训练；13/16 partial PT不满足原固定32门，不拿来筛模型或跑90future。root登记的原32门producer/scorer准备稿c1c…/f4ef…未执行，不能混为已有预测/GT评分证据。

下一候选只记实现状态：训练专用exponential-midpoint离散化与NN可选boxV结构、新CLI已由root授权实现，当前未运行；这改变训练约束的离散map/模型结构，不能冒称v10原.02 RK4 exact port或已修复全部数值/精度问题。旧S43/S44、9447失败、9483局部结果及9490/9491/9492全部保留，后续须另冻结来源/注册并在同job先做完整2000ms零更新反向、再考虑其固定32步。这里不授权新probe/作业，也不预报未来≤10%/300ms结果。等级仍experimental负结果与受限判因。
### A43 boxed_midpoint软件准入与冻结旧轨迹0更新比较9494（2026-11-07）

候选目录为R43/boxed_midpoint/code/NeuralODE，原S43/S44及失败材料不改。新训练helper models/physics/crn_physics.py SHA86d2246111d247648f5e020e8fa9efd0d4674a80107265549a52b3939035284b；可选BoxV模型models/surrogates/distillation/physical_state_student.py ddf66e4e68e49becf93f8bbf2fb505d04c3cd8477e2c78b0f43e8bb71390df31；新CLI入口scripts/train_physical_state_student.py6b2965c99606938d7bc971d17aad7ca5e621763e807bf636dbe583c044c12882；既有tests/test_pure_ode.py9d3de98c1276fab764abd0ea89e7b839ce22107ca39366accc39e1c0f1144b0b。source_manifest.json793d3603d43f6894ff8dd8b8717e8e47b3269a0f392a2111b83bdb9149d64ed6。9493实际Slurm srun/4CPU8GB/COMPLETED0:0、13s，118既有tests、CLI help与实际source前后门全过；cpu_report.json7bbb0ac80c94b7bf196e2fd8c2bbac2363856e600dd767d25ea1a4841510eaaf、cpu_terminal_controller.txtdb0f502e757ccd458abeed57fc63f5741dd84c9ec6a91e36d49979c12fc88ce6。这里只核软件/结构与接口，不是完整训练稳定或预测准确验收。

exponential_midpoint_defect是**新的训练离散约束**：以NN左右预测场驱动一次完整companion隐藏态更新，另独立半步给场的中点RHS，门采用指数更新/浓度显式中点，V/Ca采用中点反应+全图V扩散残差；全Double、无旧V扩散预步/clip。不是两半步串联隐藏target，也不属于v10原split F32/RK4 map的精确复现。参数缓冲与原CRN相同不使两个训练目标相同，不能把其loss值比原loss小解释为精度增益、原目标误差下降或生成器完全恢复。新BoxV是另一个可选NN结构；其全图训练尚须另立准入，本次对照没有使用它。

先注册后实际9494单5090/4CPU64GB/3min上限，COMPLETED0:0、46s。唯一源码为R43/boxed_midpoint/frozen_failure_comparison/command.txt1b153471417a289ea96f40cc0c70ad3a6f79090a6a1d49fd031e765063e96c13，registration.md2e854969d60839df2bc52f4ac21f71707e8f65a33445cbdc8f1d8a43cbd74d2d。只加载旧S44 H last13/noH last16及old entry30a/model f721，保持其无Box参数与推进算术；新86d2以独立importlib别名加载，并核物理params逐值同。旧objective只前向重现9492 total/各parts（1e-12 abs/rel门）与五input SHA，不重跑旧NaN backward。reset相同seed后仅替换entry.micro_map_defect为新helper；两组五输入、完整末state tuple哈希、参数/buffer及source/data前后均同，不修改原9490/9491/9492状态。

| 冻结对象 | 新objective total（不是NRMSE） | 新反向Float64 L2 | NaN / Inf梯度分量 |
|---|---:|---:|---:|
| H last13，原失败train015/s18，prefix200/end1000 | .5375951086249972 | 338.3639807518115 | 0 / 0 |
| noH last16，原失败train005/s06，prefix300/end2000 | .8180466326901523 | 439.9354492440956 | 0 / 0 |

全部past/future锚的finite与physics_admissible均真后，各执行一次新loss.backward；合计旧backward0、新attempt2/completed2、optimizer0/update0。admissible按新helper实际状态/输出、kinetic inf在[0,1]、tau+EPS>0及正浓度定义，指数延拓另记；不能将合域等同真实q或准确。源上NN推进不接收物理求解器输出，旧/新完整末tuple哈希同，**此结果不能归因BoxV或重新学习了轨迹**。没有保存/逐帧核对整轨迹，也没有GT未来读、clip或权重更新。

report.json3348fd1ccba5041959f62ab9472053f666267df9c91df008bd89d7fa95e35941；terminal_controller.txt18ecb34279dd15128ef35fc5dc97857508a4da25f71da661b5e70adc7b0700f8；new_gradient_components.csvf8e6fc1de91e6783ea38708d43cdb7e74fa32a615a4a1abdd84c77b2c6c95d62，均只server原比较目录。metadata_integrity_passed与repair_supported_at_frozen_states均true仅支持：在这两组固定旧NN状态上，换用新离散训练约束后反向有限，旧NaN不是模型状态/权重一旦固定就不可避免。不是原RK4目标通过、唯一全局根因、所有物理约束已正确、后续优化稳定或未来10%/速度结果；原source/v10重放、时间分辨率、估计q和泛化GAP保留。诊断46s不是部署速度。

root正在为两支freshBox32另行注册：从scratch、不复用13/16 partial，仍无>500ms动态标签，同job先完整2k零更新反向再考虑固定32步。此处仅记录计划，不替代其后实际source/终态；不运行旧32门producer/scorer对partial做未来评分，也不把CPU118/本零更新比较当新模型完成。等级保持experimental使能/局部数值比较；原失败和正式Pure父均保留。
### NODE-PURE-SUPERVISED-128-001（2026-11-07，A44，CPU计划完成／GPU已提交排队）

internal / experimental，使能结果，不是新模型训练或精度通过。目标为有监督Pure H/noH分别从各自正式长父继续微调，当前验收整502–2000ms共750帧、全43573节点，每病例物理时空RMSE除以150mV或1200nM后病例等权，双场分别≤5%。不等于每帧/每例保证，不覆盖严格无未来标签B、>2000ms准确性或300ms快学生。原父及A24/A28/A40/A42负结果保留。

协议A44：同seed20261110，600train无放回排列前128个distinct病例，所有end_ms=2000；两支同一JSON。只用0–500ms251帧初始化，未来完整750帧自主推进原packed h/可选H，full-future BPTT（state-gradient-window-ms0）、无未来truth反馈/重新编码，训练未来仅loss。fresh AdamW lr1e-5、clip1、weight_decay1e-6、loss_nodes4096、history_noise.002、原综合field_loss与event_loss=split；原父末段LR2e-6→1e-5是5倍变化，联合coverage/updates/optimizer/LR，不作覆盖单因素归因。每父累计60长窗更新（自身末阶段20），新128全完成后目标累计188；未执行部分不能记188。128仅本轮distinct，原全2k监督44例没有完整身份清单作为本次输入，overlap与累计case union为null，不能写44+128。

固定12val6活动/6静默、每32步验证，各自baseline重新计算，不用reference-run；因果端点固定plain_last128，val-best0/32/64/96/128另报，不能拿selected0/早期best替代last128。near场各≤1.05自身baseline、near activation microF1≥baseline−.02沿原入口保留，事件/波前单列；无final-validation或test flags，不用test选模。父代理实际逐行静审了source/plan/report/launcher/wrapper，这只是准备通过，不代表新GPU训练或精度通过，也不是agent-verified。

服务器唯一R=/data1/mhl/PDE 心脏代码2/archive/方法研究/自由窗口蒸馏/监督覆盖对照/128case。CPU9497申请4CPU/8GB/2min，通过已有independent_metrics.sbatch运行plan_command.txt；sbatch StdIn=/dev/null且srun继承。真实COMPLETED、ExitCode0:0、RunTime1s。全部来源PIN、600train文件名、128条互异、end2000、同seed再排列、JSON重读/映射和输入前后SHA通过。CPU只读目录文件名并生成计划，无NPZ数组/未来标签/full_init/PT加载、预测、反向或optimizer。

直接材料／完整SHA：
- R/registration.json（CPU执行前登记）：0da8d09452ae59c6e668cf680f1e2fb35c566fadf04a4dd86ed41d7caa3a15c0。
- R/plan_command.txt：36c9fb7b95197ffa1014111d5bcdfc613990ea5f91e134b7643749c73f194190；R/plan_submission_command.sh：2409eda5d0dc8e119ef28a116d10bb4789e8f6a094070f579040bdf6e3ea14a8。
- R/training_plan.json：536301e7be699ce0cac9029f1b6de061059791dd33377077dda412f215acc53c（8732bytes）；R/plan_report.json：24ca0e0f233afb482810c3723857ff863b8dd592a9aa8d252df984e96408e778。
- R/plan_terminal_controller.txt：3e80797ff8107a8215f715db8ad802670644b1b5ecce097e3708c95c54c207aa；原plan-slurm-9497.out/.err、submission/controller均原R保留，不凭排队状态当完成。
- R/training_commands.sh：361693d6416c8515222a8dd0f54a3f896c4aecbe805dabe632eae4b4fb8d6abc；R/training_registration.json：a43f8fdc463139a28842ac6c21cf501a07455e8afd4ef580fb54467b1f9eb362。根代理核全部静态PIN后已实际提交noH9498（3h）与H9499（4h），各单5090/4CPU64GB，输出各R/H、R/noH。实时只读9498=PENDING(Resources)、9499=PENDING(Priority)，TimeLimit03:00:00/04:00:00、cpu4/mem64G/gpu:rtx5090:1/StdIn=/dev/null与旧A40工作目录均正确，两目录无progress.json，未记录任何新更新或精度。R/noH/submission_controller.txt SHAad3aed290b6b16e3cb176cb84aad6610b18f6c9c698c83e5ee69a990338a8259，R/H/submission_controller.txt SHA424a041d01dd020e760d0ad6dcb9346b7933b0ec6c1d7fd2dc1e8fb50c7ae620；这些是提交/排队证据，不是终态。只允许硬限内一次；非有限/一致性失败/timeout保留失败或partial，不自动延时或续训。

模型/入口来源固定，不复制工程：S=/data1/mhl/PDE 心脏代码2/archive/方法研究/自由窗口蒸馏/事件方向训练对照/code/NeuralODE。scripts/finetune_horizon.py f733d006ceb7f12c8a6183734b634f7cb3c202f92b65d02bfe3b9c04669b266c；models/common/long_horizon.py a707d2ab83e1c1fadc807e17e2431ef5df9626d721e0c789f8d5139996d0e688；trainer.py7b13d2b69f3674eb62859bf15e96205f20b8967506a4b7329cead0f551cebe00；default_config.py a2efabc5c979fd1cc4cf707213725700aed137d81917bd8da1b86b8d603286db。旧A40 staged_source.sha256为513d49ec4386cdca2c9e928757a86b8ff772a9b8185d424d7319cbdff4db3988，launcher核整清单；旧micro/物理B源码不在本任务修改范围。

两正式父实际SHA：H=/data1/mhl/PDE 心脏代码2/archive/free_window_finetune_20261104/session_001/selected_candidate.pt，d17208abbbe89444788c2466926525c0c84a9a1f3b1daa9df1929ef2ae64ad81；noH=/data1/mhl/PDE 心脏代码2/archive/预测模型/长窗口/无H/phase20/plain_target_best.pt，56bbf1831e77220847581cfd24bf0fee0713c5e96cd463becec3741ea98134f4。原600/60/90划分保持。VAL=/data1/mhl/PDE 心脏代码2/archive/方法研究/自由窗口蒸馏/状态梯度训练对照/H_full/validation_cases.json，10a4e76b7a68dc59f712f824d81d76acc747f6e5b59f455c536a996e2c4ce6c5（noH_full同内容）。9369原parent_training_options.json2264fb05…支持clip1、4096/noise.002与累计60；不是新128模型metadata。

预算来自A40真实plain_steps：H约79.68–84.15s、noH54.01–56.35s/全2k更新，128仅训练估H170–180min/noH115–120min，再计独立baseline/val/重载与IO；H4h/noH3h是硬上限而非保证。旧两step文件SHA分别2e698843c82c6220dc1687fb4c980c6d8bcb0971c3d4c7821dcd3cb8704079a1／922026f1873aa1e3bd01079cc3b5671a0c06ec25b1c1e702cb2c7b0c06b49eff，只作历史耗时依据。当前两GPU仅实际提交/排队，尚无128权重、val精度或速度成绩；全部PT/源/日志继续只server，未新增本机结果、CURRENT或README。

#### A43 boxed_midpoint最终：fresh32与90test评分已完成，双分支10%门均失败

2026-11-07，internal / experimental；本补充替代前文“freshBox32尚未运行/无90成绩”的当前状态，不删除原9447 FD失败、9490/9491 partial13/16与9492 NaN回放。唯一服务器根C=/data1/mhl/PDE 心脏代码2/archive/方法研究/无标签物理约束/纯AI状态推进/boxed_midpoint；新boxNN与训练专用指数中点是联合变化、不同训练离散目标，不是原v10 split/RK4 exact或旧loss数值意义相同的精度改进。

两支均从scratch训练，无旧Pure/A42/partial权重、52态字典或真实q监督。只train0–500ms字段；固定8个train病例×4轮32更新，prefix100/200/300/200ms，physics_end500/1000/2000/2000；AdamW lr1e-4、clip1、physics/qclosure权重各.01，reg有效0，固定last32，无未来GT训练/预训练/蒸馏/验证选模。部署仅NN携带V/Ca、h/可选H和估计q19，自身PT加载，不调用CRN/19态求解器。物理约束只在训练期。

9495/noH真实COMPLETED0:0/6:26，9496/H COMPLETED0:0/7:31；各完成32更新、完整2000ms零更新反向准入、六项末检查和自身strict reload。各固定last32后，9500/noH COMPLETED0:0/5:17、9501/H COMPLETED0:0/6:47，各仅0–500ms编码并冻结全90test（batch022..024各30例）750帧预测，生产不读未来GT。首例完整packed+q的500ms分块接续与一次连续推进逐值相同，并从2000续推250步至2500ms有限；这是首例软件接续使能，非>2000精度或300ms全路径成绩。

独立CPU9502/noH COMPLETED0:0/11:41（程序699.789414s）、9503/H COMPLETED0:0/10:24（623.268001s）；均4CPU/16GB，申请硬限20/45min，无重试/取消/改门。score_report均status=completed、passed=true，450逐例窗/15汇总/67500逐帧行以及source/冻结预测/病例时轴/原数据stats前后门全过。passed只指评分完整性，以下accuracy gate均false。

主场指标独立按保存的F32 Scaler提升至F64解码，原始物理误差F64时空RMS除V150mV/Ca.0012mM（1200nM），每例43573节点×窗口帧数后对90例等权；不是跨例合并RMS或逐帧NRMSE算术平均。全窗502–2000为750帧，500锚不计分，评分不额外clip。原normalized数值仅舍入旁路，最大fraction差H1.5170193268e-8/noH1.5167967327e-8，远不足解释下列误差。表内全为百分数：

| 分支last32 | 502–1000 V/Ca | 1002–2000 V/Ca | 1502–2000 V/Ca | 502–2000 V/Ca | 双场均≤10%的病例 |
|---|---|---|---|---|---|
| H | 41.045381 / 25.760601 | 57.614009 / 15.018606 | 60.424213 / 12.728855 | 52.715425 / 20.397688 | 0/90 |
| noH | 36.389352 / 25.783245 | 38.105214 / 15.013072 | 35.422259 / 12.717531 | 37.612493 / 20.405738 | 0/90 |

两支V与Ca各自90例均值都>10%，故严格未来无标签主场门均拒绝。不能用训练loss下降、finite/重载/接续通过当预测成功；也不能从这个8例32步联合配置推出全部纯AI物理约束路线不可能。

事件沿用冻结canonical window_metrics/aggregate的原−20mV上穿、一对一20ms匹配和micro计数；front仍为canonical normalized口径。末1502–2000真事件1,935,393、末窗真活动43例/真无事件47例：H预测128,559/匹配5,035/漏1,930,358/误123,524，F1 .00487898943386、recall .00260153880891；活动43中零预测9/零匹配12，quiet47误事件57,080。noH末窗及整个1002–2000预测/匹配均0，末窗漏1,935,393、F1/recall0，活动43全部零预测/零匹配，quiet47误事件0。无事件双方F1/时间分母为空保持null；首次节点timeMAE不混成matched-event MAE。仅“无上穿”不证静息、永久熄灭或reentry，不能以quiet误报少掩盖活动丢失。两支全窗F1 H .0834089823421/noH .109176047935；不能用全窗近段匹配掩盖后段失败。

直接证据SHA256（均C下原文件，PT/预测/日志只254）：
- training_registration.md：2a346e6d767e881221a2d3b72a8183b8e93b6eae8cd8439d90adac3912428c5b；training_launch.sh：6413f05c5a2ce5603f80291e3dc64e762b6761b6f16a34fc42ab056c0a30898b；source_manifest793d3603d43f6894ff8dd8b8717e8e47b3269a0f392a2111b83bdb9149d64ed6，模型ddf66/helper86d2/entry6b296沿前文完整SHA。
- training_H/{report.json,last.pt,terminal_controller.txt}：5b933a1af557c031c04fa6e4ed23188aabf6178f7b31a9e9330d4c915f001fa3 / 80903b3d58e60e722308d3aa87e114a1c4515b91bca27dff66db6fe8def2b051 / b73f1a82b70feb7494a380069ca0a0f6fb039cbd249a8b27b9e3ecc350fdb55b。
- training_noH/{report.json,last.pt,terminal_controller.txt}：996c0c65b01448d325ad4af4ea2d8d91c8643b6d94a8f748146f57470aef7f61 / f42f40b0635be06d6e4f73cb13aa46cbac85c5345868ae5437684da20243acee / cf0c4b8b900af3c6eb575fec673fa85c4f5a804465106f59c27e6a1260a930d7。
- evaluation/H/produce/{report.json,terminal_controller.txt}：0583cbfda75e6d69b8fcc357a6f8f7416be48feff5fee6f1ed3439da492f5bd6 / a839deebb2f773c8be7bad767419674f7de7614f7aebe79d000310467d9871c3；evaluation/noH/produce同名文件：1234f23a3c6b984ee7575a4f3d598a4eac721562ca8975c388dcf75474e41712 / 0353ce4caf025996d0a6d1f0fd5231f258cc298085775b291af5ad4cd6f69044。
- 复用R43/evaluation/produce_command.txt c1c18fa14969c42c3bcfe8b25a7c0aa702dd282e0823a33e825b4278b04fdad7；score_command.txt f4efb667902a17c7f0393d2b8bfafecc070858a4ee370abc497b22064fa32bf6。C/evaluation/score_H_registration.json 5c1fc074249d7aeae253679adc3d97a7fe235bd6ec16bb82a275408487fc35bf、score_noH_registration.json324ff84c4346100f50318f2c65c8e0c0af9e0ab3ec1f48cfbe56e052e53551aa，均在结果前冻结。
- evaluation/H/score/{score_report.json,terminal_controller.txt}：c7a8188b51ae6ffdc03fdf72ccdd49845b76a7e0295ffeee6b41e7f279d3adb9 / 245730eef3ff45ca8ebf8f95d26573a683bae1a70d2c6ba193fdfacb4a1c36d1；noH同名：9c0d5348ec6ddce84a4ba46d4383e11ea135b0960a4aae6fe44fd2f04b769e7d / 81aaea06b7884632aeef9c5e8f6ce42c72f4f04151f720e483908f2634f02e0a。
- H score/{summary.csv,case_metrics.csv,quantitative.json}：1add47b3b3ad86a6c0092246a408c5c8f56a8b99e396e7e963fe69213f270acb / 536869ed5021129c56dc019940ac0e3ede1e8527148592b85549120572fc5b8a / 95c7677cbe308b38d25d95eb6f2f145e1baf18df4931b1957dd24c39e8070478。
- noH score同三文件：f4ea7c9983c34eba0df802024fb351a85e90db414050ee67ce4f4360c5471918 / 3f05c9b2aed56ef43ec80570952c894876057fbdb56d2bb459128bce58179a54 / 97399b8b524f853fa887d4a91084729fd60cb4b303969430f506f60911cf5870。

交付为现有NeuralODE/results/long_horizon/free_window_methods_20261103/memory_physics/physical_state_nn_{H,noH}_{summary.csv,cases.csv,metrics.json}六文件，分别对应上述原三文件；server仅符号链接，本机SCP后六SHA逐一相同，未下载PT/NPZ/source/log。每支15汇总/450逐例窗，纯量化JSON不含校验清单；67500逐帧CSV和全部元数据只server。测试开发暴露、2D合成数据、q不可识别、旧source/map/时间分辨率GAP保留；本负结果不认证盲测、患者能力、>2k准确或300ms速度。证据等级保持experimental；独立CPU复算物理NRMSE不自动升级完整科学认证。

### NODE-PAST-ENCODER-PRETRAINING-001（2026-11-07，A45，来源与运行中快照）

internal / experimental；仅代码/计划使能与待完成训练。严格B标签与选模边界≤500ms，主未来双场≤10%目标仍未完成，不混有监督两Pure的5%路线。方案按此前past误差与历史编码语义制定，未以旧C32未来评分选择新超参；旧C负结果、source/map/时间分辨率与q识别GAP均保留。每分支目标384更新，当前不能记完成、future10%、300ms或>2k准确。

初始化不是scratch：唯一外部PT=/data1/mhl/PDE 心脏代码2/results/ar/full/first/baseline/best.pt，SHA9f39d68870b01e34858f03128789c579c3dd625a6d0ce3b960b668b18fbde048，严格过去窗AR血缘见AR-OBSERVATION-ONLY-LINEAGE-001。仅observation_encoder.{0,2}.{weight,bias}四张量→encoder同名、memory_cell.{weight_ih,weight_hh,bias_ih,bias_hh}四张量→encoder.history_cell；ReferenceOperator按保存config/49state strict恢复只用于首train0–500 local h500数值核，随后销毁。其余动态/H/q头fresh、storage不共享，不取C32/future监督父/字典/full_init/trueq。原AR selected epoch480/96,200历史更新为预训练来源成本，不加到B384计数。最终自身PT含8权重与history_init provenance，部署不依赖源AR或CRN。

冻结课程：同A44随机128train身份、seed20261114，前256=每例两次prefix100/200/300/400均衡、targets止500，end500/physics_weight0，完全跳过物理计算、parts/admissibility N/A；qclosure.01只是两estimated q一致。后128每例一次，32:end1000/λ.001、32:end1500/λ.003、64:end2000/λ.01。原LR1e-4、clip1、split综合loss、4096选点/noise.002，全future BPTT、无状态重置或未来真值反馈。首itemλ0不使full2k预检失效：零更新BP显式override正λ.01，finite/梯度/物理域门保留。模型ddf66/helper86d2数学不改，指数中点训练残差仍不是历史v10 exact flow或重放证明。

val12按文件/sample元数据seed20261115均匀选，非未来活动分层；每case只fields0:251，分别仅编码至100/200/300后自主预测到500。每case×prefix全节点物理F64 RMSE/150mV或.0012mM再等权；0/每64/末次记录。只诊断，无past10%阈值硬停、无best选择，固定last384，不用未来分数调参或选权重。未来真值仅在两分支各自完整冻结预测后独立CPU评分；当前没有A45未来评分结果。

服务器唯一D=/data1/mhl/PDE 心脏代码2/archive/方法研究/无标签物理约束/纯AI状态推进/past_pretraining，code/NeuralODE仅实际新entry/test两文件，其余链接现有冻结源、不复制工程：
- scripts/train_physical_state_student.py：48d7a81513a2b3205ad5827d8ec61566026a7fc57e2c60f5e2603ac271115078；existing tests/test_pure_ode.py：a772a29b0a773d81178738e1e1ee177651f264f633b10f6a7714a1158d9b19cd。
- 模型physical_state_student.py：ddf66e4e68e49becf93f8bbf2fb505d04c3cd8477e2c78b0f43e8bb71390df31；physics训练helper：86d2246111d247648f5e020e8fa9efd0d4674a80107265549a52b3939035284b，均未改算术。
- D/source_manifest.json：d810572791385b8328669c977d07e3cef15cb9a58038a940ebdea2a0f0ef548c。
- D/plan_command.txt：cb606a0cd6833b01efe89781a472ee7b6aa91aa0d48e98f2d998d02170337c3d；事前registration.json：b77fb2c9b7375a1a2825955605a9bac1abc446658037ec062cc68e78ceaf4ead；CPU9511 COMPLETED0/1s，仅目录与A44 JSON，无fields/PT/训练。plan_report.json：968a706958b309c7d1fa7d7688b66888d429d696545bc8bc46a9d29b1b0304c8；plan_terminal_controller.txt：92680cb3c7d10b8c0363aa48cca32efb0e8e7b67f0e198db3add5b9bffd16c7b。
- D/training_plan.json：eeb15e4393814b0579ba01f3548c3533a25d0375a373eed884d790cb978180ac（384条）；validation_cases.json：9c23c7ba10d89ab8fad688745464c8a870b5501d5d51408bd2bf9841f5569cdf（12pair）。
- CPU9512 COMPLETED0/17s，121tests/CLI0/actualsource均过，仅通用小图/来源软件核查：cpu_report.json 4b321ebce5df6f1ae2ebb7203f3c6027a04b5cdca4a886cd7c9fe974bb81244a；cpu_terminal_controller.txt 6aaf01db87cbef34bf9274723007321a27b58fe694c304f6d07fe2221f65a5b5。
- D/training_registration.md：5f218c6ec2a239c494e422ae3fa5ee2c98263981eb595b44ec392a7f184ed7d7；training_launch.sh：afa51fc528b976059dff6a64b8ad86d310a159c12a03a001f652a26a084681db。

根实际提交H9513（单4090/4CPU64GB/2h30）及noH9514（单4090/4CPU64GB/2h），StdIn=/dev/null、工作目录D/code/NeuralODE与资源/时间实时核对正确。本次只读快照H=PENDING Priority，D/training_H/report.json尚不存在，**没有真实H h500/完整预检通过证据**；不能由CPU/toy或noH推写H通过。noH=RUNNING，本次至少看到54/384的past_pretraining记录（report持续变化，不作冻结终态），physics loss为null、parts空、admissibility N/A，不称物理门通过或384完成。

noH实际D/training_noH/report.json的history_init.checks均true：AR strict49、只8映射/逐值同/独立storage/其它fresh/同normalization/≤500元数据。真实首train batch000/s08的reference_local500和student_local500 SHA均5b0fe2b67ca1204586fafadd2e51ed4f83fe6228b7e911d73424593c7d647f9a，max_abs0；输入0–500 SHA963c3cffe041853977d74610d9c71cbac4d5835f4162fc94c7cb427ec5801e65。full2k正λ.01零更新backward_completed、initial_weights_unchanged=true，梯度范数256.772125/16.806650秒/peak15.187309GB；只是本例实际软件/数值使能，不是优化一步、隐态真值或精度。

noH past_val_000000.json SHA dfdf362126835bdcd905630a2fec8fcd37afe154e8388f1c0699f27723af6056，12case×3prefix=36pair finite；V .28300942179536326/Ca .34479732329315615 fraction（28.300942%/34.479732%）。这是优化前、输入只至各prefix的≤500诊断，不是0–500输入后的502–2000 NRMSE，也不施加10%硬门。所有PT/原预测/运行源/log只server；本记录仅追加已有四doc，不写CURRENT/README，不改模型/源或job。随后状态由root维护，不按预定开始/结束时间猜终态。

#### A45仅noH最终：384更新与全90评分完成，10%场门失败（2026-11-08）

internal / experimental。本补充只替代本节点noH“运行中/没有新未来评分”的旧快照；H9513本次实际仍PENDING(Priority)，training_H/report.json不存在，没有H384、h500预检或预测精度结果。不能由无H完成推写两支完成或作同预算H/noH对照，旧C32与A42、正式Pure父和旧失败均保留。

唯一服务器D=/data1/mhl/PDE 心脏代码2/archive/方法研究/无标签物理约束/纯AI状态推进/past_pretraining。无H9514实际COMPLETED/ExitCode0:0/40:56，固定last384、全部10项末检查/自身strict reload通过。不是scratch：只用严格P500 AR9f39历史编码8张量预置，其余动力学/q fresh，不用AR decoder/未来推进/优化器、C32或未来监督父、真实q/full_init/52态字典。源AR epoch480/96,200更新是另列历史预训成本，不加到B384；部署只自身PT完整学习状态推进，不再加载AR父或调用CRN。8映射与实际首train0–500 h500逐值同的证据沿前文，不证明q初始化为真。

仅128个固定train身份×3次：前256更新prefix100/200/300/400→500，physics_weight0时物理计算确为N/A，保留estimated-q closure.01；后128仍只≤500标签，分32:end1000/λ.001、32:end1500/λ.003、64:end2000/λ.01。full2k正λ.01零更新反向先过再优化；12val只past100/200/300→500的F64诊断，不按past阈值硬停、不best或future选模。source manifest d810…下模型ddf66/helper86d2不改，训练约束仍为不同于v10 split/RK4的指数中点，不称历史producer精确重放。

固定noH last384后，9515纯NN预测实际COMPLETED0:0/5:01，90test=022..024各30例全部750帧先冻结，report passed/all90/source/only-past/完整状态分块/2500有限门均过，预测不读未来GT；首例接续与2500有限仅软件使能，不证远期准确/300ms。独立CPU9516按4CPU16GB/30min执行原f4ef，实际COMPLETED0:0/11:49（程序707.933079秒）。score_report completed/passed=true只表示完整性；450逐例窗/15汇总/67500逐帧、冻结文件/源/时轴/anchor/数据stats门均真。accuracy单列三项均false，不混作精度通过。

主场为原预测F32 Scaler精确提升F64后解码的物理误差：每病例43573节点×窗口帧数时空RMS，V除150mV、Ca除.0012mM=1200nM，再90病例等权。500ms锚不计分，整502–2000为750帧，评分不再clip；不是逐帧均值或跨例混合RMS。raw物理与原normalized的最大fraction差1.3184530634e-8，不足解释误差。下表均百分数：

| noH last384窗口 | V NRMSE % | Ca NRMSE % |
|---|---:|---:|
| 502–1000 | 23.011229 | 18.345100 |
| 1002–1500 | 27.091118 | 14.329473 |
| 1502–2000 | 37.204659 | 12.501265 |
| 1002–2000 | 32.569465 | 13.570790 |
| 502–2000 | 29.777978 | 15.695552 |

双场90例整窗均值都>10%，V/Ca/联合10%门均false，逐例双场≤10%为0/90。不能称未来5%结果；本无标签路线门是10%，与监督Pure5%不同。原C32 noH37.612493/20.405738%与本结果预算/初始化/病例覆盖/课程均不同，只能列各自结果，不能归因于单个预训机制、作等预算比较或以误差降低称达标。

事件复用canonical−20mV上穿/20ms一对一匹配与micro计数；front沿canonical normalized口径。整窗真7,181,661/预测3,925,575/匹配268,795，F1 .0483999799770、recall .0374279710502；末1502–2000真1,935,393/预测3,239,641/匹配154,969/漏1,780,424/误3,084,672，F1 .0598910074794、recall .0800710760037、precision .0478352385341。末窗43真活动病例零预测/零匹配均0，但47真无上穿病例出现1,716,358误事件；活动43内也有1,368,314误事件。出现更多上穿不是传播恢复或时序准确；不能仅用零预测病例数或first_miss变小判断成功。末窗first_miss_rate .1948474832的分母为1,442,169真首次节点、漏281,003；first_timeMAE128.620934ms按1,161,166双方首次存在节点，**不同于**20ms匹配154,969事件的timeMAE10.382670ms；不混分母，不据前者推统一提前/延后因果。quiet仅表示本窗无真上穿，不是永久熄灭/reentry分类。

直接证据SHA256（以下均D原文件，完整源/模型/日志/预测只254）：
- training_noH/{report.json,last.pt,terminal_controller.txt}：0d0bab104b6d5451d7dfda3179d469b0df0536c37668a245bff0f0c61d0958bb / de1810184ecb3c015d19f4b1269c6e6cb786470a439496ab0a321f52328bfeda / 2454b6ce519205ebc61facdfbb066efe3990e9b790fc2d5fb0eac242f44ac7fe。
- training_registration.md：5f218c6ec2a239c494e422ae3fa5ee2c98263981eb595b44ec392a7f184ed7d7；training_launch.sh：afa51fc528b976059dff6a64b8ad86d310a159c12a03a001f652a26a084681db；source_manifest.json：d810572791385b8328669c977d07e3cef15cb9a58038a940ebdea2a0f0ef548c；entry48d7a81513a2b3205ad5827d8ec61566026a7fc57e2c60f5e2603ac271115078。原plan eeb15e43…/val9c23c7ba…/9511来源和121tests的9512完整SHA见本节点前文，不改原文件。
- evaluation/produce_command.txt：a5cc24a4d2f54d4f4d25619177050ccdc4d31a6119cb11aec6a0e9fe9afc86fc；produce_noH_registration.json：cc05a47c1ed18b78558d163c3c6f122bc757c9ecf55b1094df46b8055f2525a5。
- evaluation/noH/produce/{report.json,prediction_manifest.json,terminal_controller.txt}：60ee00b2b18a2ee3b4b3ae9ae283696f3d4b5ff78b5cafefe04028d5ebe64eca / e0403daaf7b4f15fb361b80fb8573b6e4e3cdda95edee33c07917d1ad3a2df11 / 77c5fb0b4572a4b3c3bc994d0b94e4aee841109973f9a869ea20aeb90adff0a0。
- scorer仍R43/evaluation/score_command.txt f4efb667902a17c7f0393d2b8bfafecc070858a4ee370abc497b22064fa32bf6；D/evaluation/score_noH_registration.json：6d83bc93f5c85ec70264ffde1fd06bb4b82916e80e7030bc1d0f9e8520f990b9。
- evaluation/noH/score/{score_report.json,terminal_controller.txt}：5d6566ec5f4313ef354c8cf8faf2e8b8a91746dbd9066cd38b4b5e7b2e1861c0 / 047a6f2a7f21d0d8f40b07d86c83e9931df77620673fbb30370b886979e1818d。
- score/{summary.csv,case_metrics.csv,quantitative.json}：bd88eaa736c838ddf1fb2743ed5980b1e70f4b21f76c148c21908c8f7c5d6447 / 57ab7fdd377c0ca71e86f1d2451e8b328b3daaf34045f1074c1d2035bd270be9 / 309d6991ffbba5c3cf65fcc7123bc7e3fe298ca2d5bb65bbf572196073aa0f5e。

交付仅现有NeuralODE/results/long_horizon/free_window_methods_20261103/memory_physics/past_pretrained_nn_noH_{summary.csv,cases.csv,metrics.json}三量化。server符号链接上述score原文件，本机SCP后与源SHA逐一同；旧physical_state_nn32六文件不动，未下载PT/NPZ/source/log/校验清单。独立raw评分不独立重跑训练、梯度或q真值；test开发暴露、2D合成、q可识别、原source/map/分辨率/长期精度与300ms GAP保留，不升级认证。

#### A44 noH128完成补充（2026-11-08；新90暂不提交）

9498原watcher终态COMPLETED0/2:24:25，128更新/strict reload过、重复与重载差0，原35源清单当前SHA核同。固定12val全502–2000、750帧/43573节点、病例内RMS除150mV/1200nM后病例等权：0/32/64/96/128的V/Ca百分数分别9.389092/8.438426、9.434150/8.079267、9.836917/8.083756、9.401639/7.785065、8.715328/7.559226。整窗max(V,Ca)规则target-best128=last128同文件SHA4a5c459e…；legacy guard-best0另报，不混同。128未达监督5%，early_guard=false；末1502–2000真280629/预测15/TP0/F1=0，不能仅用场均值改善宣称波保真。

直接server R44=archive/方法研究/自由窗口蒸馏/监督覆盖对照/128case/noH：report.json05666c14…、terminal_controller.txtbf946f68…、plain_last.pt=plain_target_best.pt4a5c459e…、plain_validation_history.json9c613f3c…、plain_reload_checks.json342b3021…。父lastleg20与累计60分开，新128的预期累计188仅待未来Slurm实际load PT核。R44/evaluation/produce_noH_fixedlast128_registration.json d3c95aa6…已备，producer9234475a…/scorer0f982a80…仍未运行；automatic_test=false且5%/early护栏失败，**不提交新90、不称已有新test成绩**。9499/H仍RUNNING，既有watcher存活，无H128结论。

### NODE-CONDITIONAL-GATE-PRIOR-001（2026-11-08，离线门控条件区间可行性）

internal / experimental。9518 CPU4/16GB/10min真实COMPLETED0/28s，report passed/allchecks true；唯一train batch000/s08 fields(8,0,251)、固定512节点，以所观测V/Ca的3种离散重建、q0∈[0,1]求13个门的条件区间与3scheme hull。500ms估计q13中m/h/j/w各512/512在hull外，dimensionless距离RMS .392801/.416852/.499770/.508303；f_Ca510/512、RMS .093052；ui平均区间宽.855302且0outside。260行量化；仅此病例采样/条件离散路径辅助信号，非真实q误差、连续或FP16不确定包络、NRMSE/可识别/因果/预测精度，宽度舍入为0不等于物理不确定性0。CRN仅离线先验，不回接部署AI。

唯一D45/gate_prior_feasibility/{command.txt,registration.md,report.json,quant.csv,conditional_gate_intervals.npz,terminal_controller.txt}：SHA前缀384a7cd6/ff6bec43/5979439d/3ca8a4cf/ac44bbf4/6078004b，直接路径与完整源SHA见SOURCE_MAP；全部只server，未加模型/损失、未下载参数或改旧结果。

### NODE-TRAIN-SPATIAL-POD-001（2026-11-08，训练集oracle表示诊断，运行中）

9519 CPU8/32GB/45min一次已实际RUNNING，source91fbf9fe…/registration ac233d00…，server archive/方法研究/自由窗口蒸馏/空间潜在状态流。利用冻结600train压缩轨迹、实际Q^TQ求共享rank128空间残差子空间，再读这600train未来作oracle重建/投影；不读val/test场值、不训练预测动力学。即使oracle表示≤5%也仅为该U的必要表示门，不能当0–500预测、Pure5%或可续学生成功；当前无最终数值/终态。prepared源码/注册原文不改写，运行事实由jobid/controller/report旁证；参数留server。

同轮AR同口径过去窗9517 CPU8/16GB/20min仍RUNNING，server archive/评估结果/AR/观测窗训练长窗评估/matched_past_validation，source c7b59a23…/reg6eef5f5f…。完整AR9f39在A45同12例×prefix100/200/300补到500，与已存noH384过去JSON对照，不假设旧随机短锚1.982/1.567%可直接沿用。尚无最终matched结果，不涉及future10%或q真值。

9519预算风险补充：实际range/power/small-Gram及U正交检查已过；raw评分前几例约8–10s/例，若持续将超过45min硬限。现仅部分投影，无600例完整summary或表示门结论；不延时、重跑或将部分memmap视为完整。9499与9513均已实时查为RUNNING。

### NODE-AR-MATCHED-PAST-001（2026-11-08，完整AR同口径过去预测）

internal / experimental。9517真实COMPLETED0/11:05，全部源码/读取/权重不变门通过。与A45同12val、prefix100/200/300分别补到500，共36任务；物理F64每任务全节点全剩余帧RMS/150mV或1200nM，再36等权。完整49tensor AR9f39、原clamp=True：V2.2298343290%/Ca1.8182117983%；A45无H384已存结果18.3709365380%/26.8468656691%。12次fields(0,251)，不读future/full_init，零反向/更新；72行对照。完整AR在此过去任务更好，但架构/训练/图与CPU-GPU算术不一致，非“只拷8tensor”的因果隔离，更非未来10%达标；原AR90未来负结果不变。

server archive/评估结果/AR/观测窗训练长窗评估/matched_past_validation：command c7b59a236ba85fdcd3a2ad732b4bcaf1ecc0a5a93addaf1085a1a2ffeaacfcc0；registration 6eef5f5fc2d6dcb59e988533c5411cee6dc24bffcfed913428316727830888f5；report d9814c5af9b3089f283b503597f9f35e8bce3a2d6202deae73603058bd7292ce；terminal e298a047d4c5928fba5beecfdd61a163dd507e5ea6f106cfd9a569b296297466；matched_past_metrics.csv c8cecbad8f71895247e53b80805414733a1eced23c1fb5af565ec5fc93604870；quantitative.json b4671fd9f6a33d17cee72f95ca74812545bcf4bb897b330f7478a25dca5fdffb。root实际重读原终态与完整report，未复制参数、未改旧模型/作业。

### NODE-FULL-AR-GATE-PRIOR-001（2026-11-08，E无H严格B候选，训练中）

internal / experimental；E=server archive/方法研究/无标签物理约束/纯AI状态推进/full_ar_gate_prior，只是strict-B局部h/无区域H候选，不是Pure长教师继续训练或H分支完成。完整严格P500 AR9f39的49项状态作为NN基底，附NN估计q19与初始W=0的反馈；不是A45仅8历史tensor，也不载未来监督父、真实q/字典。部署仅NN自身状态推进，无CRN数值积分。显式归一化Ca下限1e-6=0.0012nM，field微路径线性，训练离散约束非原v10 exact；NN canonical k7图与物理图分别记录，不混作同一图或连续物理正确性。

q13监督只为所观测0–500下三scheme离线条件hull，不是真q/完整不确定包络。128case×8次=1024门控预热只用过去，冻结AR/W、head lr1e-3；之后128沿已登记1000/1500/2000的无标签物理课程，head1e-4/AR1e-5。freshAdamW不继承旧AR优化器，但同次训练的moments跨阶段继承；固定last1152，不用未来val选模，past诊断只报告。Ca结构、q条件先验、初始化与优化课程是联合候选，不用局部信号推唯一根因。

9520原CPU真实COMPLETED0/22s：127tests/CLI0/实际train000/s08的qprior零更新反向过，AR/W无grad且模型不变，只软件/连接使能。9521已实际RUNNING，单4090/4CPU64GB/2h硬限、不自动extend/retry，原watcher存活；首full2k正λ零更新反向18.032678s/peak16.646886GB/finite grad28.357948，field/gate/concentration admissible、initial_weights_unchanged。实际past_val0同12×3任务V .02229834385065556/Ca .018182119656582632 fraction（2.229834/1.818212%），只证明当前过去起点保留，不是未来10%、q真/可识别或300ms。已实际进入warm，未完成1152、未提交自动90或声称预测准确。

直接证据均E原目录：source_manifest655de387…含38源=3copy/35symlink；entry527a459e…、model087a62d3…、existingtest1329e8e3…。admission_command226d7ceb…/registration4de105a7…；admission_report31e43b6b…、cpu_report959ca0a6…、根terminal54da86d5…均属9520，不能拿根终态当训练9521终态；训练证据在training_noH/report.json与其watcher。training_plan9f128638…/training_registration9c8e32fc…原文prepared状态保留，由实际jobid/controller旁证已启动。完整源码SHA/索引见SOURCE_MAP；原B32/A45与AR未来失败均不改，test开发暴露、map/时间分辨率/q/开放时域精度GAP保留。

NODE-TRAIN-SPATIAL-POD-001终态补充：9519于2026-11-08自然TIMEOUT/ExitCode0:15/45:00，原watcher保留terminal_controller.txt SHA8ce4ad671ab09f31dcd58845a018f457ebaba58425f55f1ce7cd23d5d8593202；report.json98facea797a9582fd7175543b20b2f6ce5c292734ece420a91212daf4270583a仍status=checking_anchor_case_422/passed=false。独立U阶段已有spatial_U128.npy，但全600原始oracle评分/最终表示5%门及quantitative输出未完成；raw_train_projection.npy虽预分配完整形状仍只partial，不能当完整参数交付或训练输入。未自动extend/retry/取消，源与prepared注册不重写；不是NN预测失败或全rank128不可行结论。9513末次仍RUNNING，无原终态。

A45 H训练终态补充（2026-11-08）：9513原watcher实际COMPLETED0/57:12，完整384、memory_mode=multi、AR8初始化/真实h500与全部10项末检查及own strictreload均过。D45/training_H/report.json40fb3d5f…、last.pte7032544…、terminal_controller4a755599…；past_val_000384.json e4257440…的同12×3过去任务V17.277801%/Ca25.090596%，不是0–500后未来NRMSE。source仍48d7/d810、仅8历史tensor路线，绝非E完整49。produce_H_registration2c09ff4b…已按实际证据冻结；9522已实际RUNNING（4090/4CPU32G15min、no-requeue），初查18/90、无futureGT，尚未完整90冻结或评分。原无H结果保持，不将提交/运行中记为10%成功；E根9520CPU终态不混作本H训练/生产终态。

A45 H生产终态补充：9522实际COMPLETED0/6:22（381.541s），report completed/passed true、完整90先冻/无futureGT，首例三500ms field及完整state bitwise、2500finite均过；这是软件与冻结完整性，不是未来10%。D45/evaluation/H/produce/report97118c1c…/prediction_manifest541f4888…/原terminal509bacdb…。D45/evaluation/score_H_registration.json2be6d1cc…已按actual90/H e703/sourcef4ef准备，预算CPU4/32GB20min；尚未执行/提交或出现H未来评分，不混E49/9520。

A45 H384最终负结果（9524，2026-11-08）：原watcher实存COMPLETED0/10:22（程序620.644267s），score_report completed/passed=true仅为冻结/来源/数值完整性。严格B仅0–500标签/AR8初始化、固定last384，不是E完整AR49或监督Pure父。独立raw F64每例750帧×43573节点时空RMS/150mV或1200nM，再90例等权：整502–2000 V17.9866265607114%/Ca15.002728999128994%，各10%及联合门false、逐例双场≤10%为0/90。1002–2000上穿预测/匹配均0；末真1,935,393全漏、活动43零预测/零匹配43，quiet47误事件0。不能以无上穿断言flat/静息或永远熄灭，也不以有限/低场均值代替事件保真。范围internal/experimental，非未来5%、q真或300ms/>2k准确认证。

直接D45/evaluation/H/score/{score_report.json,terminal_controller.txt}为568d93f7…/a626629c…；原f4ef评分不改。15汇总/450逐例窗/纯量化JSON已仅以past_pretrained_nn_H_{summary.csv,cases.csv,metrics.json}交付现memory_physics，server为score原文件符号链接、本机三SHA同（3221f783…/7b5d88f4…/1e0d9e64…）。旧noH/C32不覆盖，PT/NPZ/源/log未下；完整SHA见SOURCE_MAP。

NODE-TRAIN-SPATIAL-POD-001的独立GPU补充：原CPU9519 TIMEOUT/partial不改。新gpu_f64/9523真实COMPLETED0/7:48，report passed/complete_cases600/raw_latent_usable_for_training true；沿原U引用（52731c65…）完成全600train oracle，未复制U。病例内750×N物理RMS/150mV、1200nM后600等权：旧time128 FP16 V.980749%/Ca.471716%，raw-space U128 V3.360437%/Ca3.556834%，composite3.360855%/3.556918%。该U的训练oracle codec必要5%门过，不是0–500预测、动力学训练、Pure5%或strictB10%完成，不读val/test预测选模。新的完整raw_z仅gpu_f64/parameters/raw_train_projection.npy（06b30cf9…），旧CPUpartial绝不替代；source4dc36ca9…/reg992d4623…/report3a6968ca…/terminalbea18c13…及量化在原gpu_f64。源/参数/量化均只server，本轮未下载；SSM源码准备不预报测试/训练或精度。

### NODE-FULL-AR-GATE-PRIOR-001：E1152与90test最终负结果（2026-11-08）

本段更新原“训练中/score仅prepared”状态，旧记录按当时快照保留。9521真实COMPLETED0/47:19，完整1152=1024过去门控预热+128无未来标签物理课，10末检查/自身strictload过；固定last=e97284e1…，不是A45的AR8。past1152 V2.061944%/Ca1.597561%仅同36个过去任务，不能代替未来成绩。完整AR49(P500)+NNq19/W、Ca floor/线性微路径/条件q13 hull与原v10离散map差异保持声明；部署是纯NN完整状态，不调用CRN、物理19态求解或初态字典。

9525真实COMPLETED0/5:44，90份750帧预测先冻结后评分，来源/only-past/首例三500ms完整状态bitwise/2500ms有限门全过，仅为软件使能。9528独立CPU真实COMPLETED0/11:23，score_report completed/passed=true仅为完整性；全部冻结/数据/来源门、15汇总/450逐例窗/67500帧过。主指标为每例750×43573物理F64时空RMS/150mV或1200nM，再90例等权。整502–2000 V38.93575536625382%/Ca29.813988109499917%，双10%门false、逐例双场达线0/90；near33.987919/21.923451%、late41.129725/32.997484%、last40.162871/33.545984%。物理与原归一化旁路最大差2.1076e-8 fraction，不能把失败归为分母误用。

末1502–2000真1,935,393/预测20,434/匹配3,143/漏1,932,250/误17,291，recall .0016239596、F1 .0032139857；43个真末窗活动病例零预测32/零匹配35，47个末窗quiet病例误事件8,966。首次节点漏1,433,876/1,442,169与matched-event计数分母不同；无上穿不等于静息、永久熄灭或reentry。等级experimental/internal、已开发暴露90test；不证明真q、无界准确或约300ms达标，不将该配置失败推广为全部纯AI路线不可能。

直接E=server archive/方法研究/无标签物理约束/纯AI状态推进/full_ar_gate_prior；training_noH/report1625c116…/terminalbebfe038…，evaluation/AR_q19_noH/produce/report3ee40a45…/terminalc04169ef…，score/reportf85a8859…/terminald2fffc0b…。仅三量化ar_q19_noH_{summary.csv,cases.csv,metrics.json}以原文件server symlink并SCP到既有memory_physics，SHA628bc9f2…/1faeefad…/4f04e774…两端相同；PT/NPZ/源码/log未下。完整SHA见SOURCE_MAP。

### NODE-LEARNED-LATENT-FLOW-001（2026-11-08，F监督潜在状态流，12val失败）

F=server archive/方法研究/自由窗口蒸馏/空间潜在状态流/learned_flow_H。9526实际FAILED1:0/19s，symlink tests的resolve将旧源码目录前插，导入旧trajectory文件而缺新类；这是准入runner来源错误，原报告/终态保留，不作模型数值失败。独立预载bootstrap的9527真实COMPLETED0/56s，130既有tests/CLI/实际源、两真实train病例750步反向0更新、4参数组有限非零与自身PT恢复通过；20步对10+10仅短段接续门，不证明1500ms精度。

9529真实COMPLETED0/8:22，1024更新、600train全见、28完整性门全过。使用600train raw_z未来监督、冻结H selector、128 persistent+384 damped模态对，theta/rho/M/W可训；部署纯AI，无CRN，但保留prototype/500锚/past特征表，不称完全无查表或未来轨迹回放；不属于strict future-unlabeled，也不是Pure教师自身改善。固定12val的502–2000共750×43573物理F64 RMS/150mV或1200nM、病例等权：best=last1024，V13.100532530046788%/Ca12.70081085338081%，监督双5%门失败。末batch latent loss .02992554不是场NRMSE；未做90test、未取得事件/全路径约300ms或>2k精度成绩，不因表示oracle必要门通过而认定可预测。

直接F/admission_report9b9b3431…/terminalc12d09ee…，admission_preloaded/admission_reportd058a12e…/cpu_report403d4527…/terminal613aec31…；training_H/report8cf0e809…/terminal38ed8152…/validation_00102402b8f53f…，last.pt=val_best.pt SHA3647a21d…。来源与完整SHA见SOURCE_MAP。只保留服务器原证据，本轮不新增执行、下载权重或把软件通过升级为精度通过。

NODE-LEARNED-LATENT-FLOW-001的9530零更新诊断补证：真实COMPLETED0:0/2:19，12例原固定val、750帧502–2000、43573节点，0backward/0optimizer、无test/val初态拟合。先仅past选择一次相同K2并保存5状态、AI原生750帧与latent；12份完整场Cbytes SHA均逐值复现原validation_001024后，全12 NPZ/manifest冻结，才读val未来GT。原物理F64 NRMSE在预定容差内复现；nativeAI均值13.100532530015183%/12.700810853356034%与原13.100532530046788%/12.70081085338081%的微差为归约口径差，不是新训练/精度变化。

同savedF32 U转F64、不重正交；B=diag(S/D)U，S取实际metric_ranges、D固定150mV/.0012mM，Gram求解获得双场联合加权span投影。每例时空RMS后12等权：common64AI13.100532531640%/12.700810854364%，同K2和原decoder/anchor/correction的rawmix oracle5.792294211313%/6.375385266570%；GTspan同anchor4.073507183904%/4.422864401570%，GTspan clean actual500 anchor4.167329066718%/4.473079141673%。这些oracle使用训练未来rawZ或val未来投影，仅是误差诊断，不是可部署NN5%成绩、90test、严格无监督结果或修改原5%门。

五项native舍入/learned对raw-neighbor/neighbor对GTspan/anchor校正/span残差逐点望远镜和、各场MSE=分项MSE+2倍全部交叉项均通过；点闭合max2.3593e-16、MSE恒等差max6.9424e-15。S含实际F32 .0012、D为名义分母；rawZ来源旧U64与actual train500，故neighbor项还含表示/锚约定转移，不能单因果称K2选邻居错误。clean anchor的oracle略差于原校正可由残差相消出现，不与联合投影最优性矛盾；各RMS不可直接相减归因。前4train onehot自身拟合场RMS仍约V9.21–13.34%/Ca8.28–14.28%，仅4例而非600均值；支持继续区分流拟合/优化与容量，未判唯一根因。

全部源码/权重/input/冻结产物与本job数据stat前后不变、无grad/无CRN门真，实际peak13.457GB。历史val字节身份GAP保留：原9529仅落data_stats_unchanged布尔，未保存旧stat数值/全数据SHA；本次12原场SHA和原物理指标强复现，不等于恢复历史数据字节清单。范围experimental/internal，零更新诊断不升级正式模型；下一FullrawK2为待独立登记的不同问题，不能把ALS或GT投影单独当作5%解法。

直接F/diagnostics/{command.txt,registration.md,report.json,terminal_controller.txt,freeze_manifest.json} SHAcca2a3bd…/d3d1731c…/bd2a3a3d…/8ae7d74e…/ed707b4a…。最初不存在GPU partition的sbatch被拒绝、无job/无project执行，纠正记录submission_partition_correction.txt保留；实际9530按CPU分区+4090准入。仅5份诊断CSV以latent_flow_{summary,cases,component_mse,cross,onehot4}_diagnostic.csv交付原memory_physics，server为原文件symlink、本机逐SHA同；NPZ/PT/源码/日志不下。完整路径/SHA见SOURCE_MAP。

NODE-LEARNED-LATENT-FLOW-001的9531 FULLraw补证：真实COMPLETED0:0/52s（程序49.989742s、peak3.663GB），固定9530的12val/K2 indices/weights/5状态，不重载NN/不重算selector、0backward/0optimizer、无test。读selected train的500ms锚与502–2000真实场（fields250:1001）形成加权原始场增量，主臂保持原FP16-bank ref/observed/correction；辅助改weighted actual-train500 ref并同步corr。原五方法只复用已冻结9530 CSV，明确measurement而非重跑。原12 NPZ、全部9530 source/output SHA及selected-train对9523、val对9530数据stat先后绑定全过，旧9529 val字节身份GAP继续保留。

同750×43573物理F64 RMS/150mV或1200nM、12例等权：FULLraw主V4.709693036044788%/Ca5.098784601224286%，辅助4.709486325161031%/5.098672977249905%。这次FP16-bank ref与weighted actual-train500约定替换影响极小，不等于查询500ms校正项整体无影响。相较压缩rawmix5.792294/6.375385%可定位压缩/传递贡献，但所有oracle均依赖未来训练场、非部署模型，主Ca仍>5%，不能仅扩U或ALS即宣称AI5%解决，也不证明U256永远无用。仍experimental/internal固定12val，不是新90、strictB、事件恢复、真q或约300ms结果。

直接F/diagnostics/full_field_reference/{command.txt,registration.md,report.json,terminal_controller.txt}84bb2ba0…/3a1263b3…/3a1d5269…/9b9fb7fd…；仅method_summary/cases两CSV以latent_flow_fullraw_{summary,cases}_diagnostic.csv单源symlink+SCP交付现memory_physics，SHAa7aae6fb…/c5765ea4…两端一致，不下NPZ/PT/源/log。原9530/9529权重及结果保持。

F/ridge_als的9532 CPU数学准入：真实COMPLETED0:0/20s（04:15:59→04:16:19），admission_report passed、131既有tests含新增ridge代数/nativeF32回归与CLI0全部通过；未读真实数据值、未600case ALS fit、未重复真实43k反向、无真实模型更新，保留9527原准入证据。entry11fdbb7a…/test24e8cd3f…/manifest93b0abb1…仅数学/软件使能，不是修复13%或监督5%成绩，不授权自动扩训/重跑。直接admission_reportc0814503…/cpu_report3b23f59c…/terminal24c4e96d…与source/reg路径见SOURCE_MAP。

NODE-PURE-SUPERVISED-128-001的H9499实际完成补证（2026-11-08）：原watcher保存COMPLETED0:0/3:23:18（00:59:00→04:22:18），128更新、完整固定12val及自身重载通过；repeat/reload场差0、state_tensors/config相同是软件检查，不是新精度认证。父d172累计60与报告parent_last_leg20分清；新128为另一监督适配阶段，合法train至2000、部署仍仅0–500且纯AI无CRN。原LR1e-5/128训练覆盖/更新联合干预，不将变化单归于新增覆盖。源f733/原plan536301…保留，未用test选模/新增90。

主口径为每例750×43573时空RMS/150mV或1200nM，再固定12val等权。父baseline整502–2000 V8.891452%/Ca8.067492%；whole target-best=update32，V8.775957473420631%/Ca7.864048838158853%、earlyguard=true、双5%false。固定last128另为9.182019277237592%/7.859790318102333%、earlyguard=true、双5%false；after_val与val128文件SHA相同，绝不是target-best32评分。near父3.441559/3.210142%、best32为3.490923/3.281969%、last128为3.337573/3.268250%；late父10.581056/9.609997%、best32为10.410696/9.330091%、last128为10.960411/9.312480%。legacy DONE selection_score=.086920不是整窗NRMSE，不能取其替代主指标。

事件不能靠场均值省略：父/32/128整窗activation TP440040/437886/429741、F1 .586650/.584792/.574375；late TP51105/49558/48723、F1 .158397/.154187/.149739。末1502–2000固定GT280629，父Pred1213/TP7/False1206，32为1433/423/1010，128为8359/13/8346；末F1 .000049673/.002999341/.000089969。32末窗有局部匹配改善但绝非恢复达标，128误报明显增多且late匹配减少；不能以earlyguard通过、最后loss或重载通过称监督5%成功。formal d172/56bb不替换，automatic_test=false/主5%失败，新90不提交；两个新权重均仅作为服务器候选保存。

直接R44/H={report.json,terminal_controller.txt,plain_last.pt,plain_target_best.pt,plain_best.pt} SHA835b9339…/cd14f35e…/7dac97dc…/dbe7594e…/dbe7594e…；last128与best32真实文件不同，best.pt与target_best.pt文件SHA相同。val32c40c788c…、val128=after_val162f8949…、history0e8c5019…、reload_checks342b3021…；本轮仅read/hash未在login反序列化PT，内部累计更新/张量血缘不能冒充已新增独立CPU审核。完整路径/SHA见SOURCE_MAP，范围experimental/固定12val非90test、患者或>2k准确证明。

NODE-LEARNED-LATENT-FLOW-001的9533监督模型优化补证：真实COMPLETED0:0/2:06（04:26:49→04:28:55；程序124.257620s/peak13.207GB），父为F1024的3647a21d…，新模型冻结原theta/rho谱、U/ref和history-only K2 selector，只对全部600train raw_z监督targets做2次ridge M/W块最小二乘。新Adam/backward均0、ALS_sweeps=2，继承父1024另记，不能写1026次SGD；不是strictB、条件ALS或Pure教师微调，也不改变原d172/56bb。实际入口为immutable Rals/11fd，后续本机conditional改稿不属于本作业。

两个block/首λ固定后续重用、Cholesky info0/normal residual/condition门、F64目标与F32copy/native目标不增、2个train原生全场对idealF64及每sweep ownPT恢复门全过。固定ridge的原始latent目标508828677.3→36444633.5→25209639.9仅训练目标，不是NRMSE。真实原生F32 ownPT加载后同12val、750×43573物理F64时空RMS/150mV或1200nM、病例等权：sweep1 V6.203399828888195%/Ca7.063789561721033%，fixedlast=val-best sweep2 V6.059490396207518%/Ca6.830982349997894%，均未监督5%，未跑90test/事件评分。相较原F13.100533/12.700811%是本固定12val下新权重的实际改进，不能据此称全90达标或全因优化不足；验证已开发暴露/选择范围仅sweep1和2。

原生/理想F64的2train场parity最大约1.37e-6 normalized；首val750步对3×250场max1.0186e-6、完整状态absmax1.9073e-6并通过预注册rtol/atol1e-5，延250帧有限仅软件使能，非>2k精度。前4train projected fit component为0号V3.0430/Ca3.8253%、3号3.3121/4.1041%，1/2号约.33/.31与.62/.62%；不是完整600误差或实际val预测NRMSE。全部源/父/rawZ/数据stat不变、无CRN门过；部署仍纯AI ownPT，但2:06是离线fit+重载+验证耗时，不是推理速度或约300ms成绩。

直接F/ridge_als/fit/{command.txt,registration.md,report.json,terminal_controller.txt}953f4b6b…/0371e0fc…/0f86feaa…/6f1f9aac…。sweep1 PT28453088…，fixedlast/val_best均symlink sweep2 PT0fe2eabe…；val1/2为49634733…/583a5164…。独立9534 CPU1/1G/1min实际COMPLETED0/1s，只stdlib摘已存2summary/24case，不加载Torch/数组、不重算NRMSE或模型；源8edc61b6…/reg024838a1…/delivery_report7a2baa32…/terminal1a3a6e92…。三量化latent_flow_ridge_{summary.csv,cases.csv,metrics.json}以现memory_physics单源symlink并SCP，SHAf2309dd4…/36b3d601…/b3bcbfc7…逐项两端同，PT/NPZ/source/log不下；完整SHA见SOURCE_MAP。原9533不变，不提交新90/自动重跑或扩训。

F/conditional_ridge的9535另阶段数学准入：真实COMPLETED0:0/20s（04:35:00→04:35:20），132既有tests含conditional ridge Kronecker-forward/native初始化回归、源码/CLI0/全部admission门通过。real_dataset_values_read=false、large_ALS_fit=false、new_real_model_updates=0，未重复真实43k反向；不是conditional真实600拟合/新val或5%成绩，不改变9533 immutable11fd/PT。独立source entry31991ab8…/test7f556611…/manifest87cad56b…，admission_command86f10fb6…/registration540c91cb…/admission_report2c8f1512…/cpu_report421a7360…/terminal88273f4c…；仅原server记录，不下载源码/参数或自动执行训练。

NODE-LEARNED-LATENT-FLOW-001的9536/9537实际补证：9536真实FAILED1:0/11s，原C/fit源码46a696…在EncoderGraph.history.copy_处触发“Inplace update to inference tensor outside InferenceMode”，报告停checking_mixing，0个target/0次fit；不是loss/方程或精度失败，静审未发现的实际上下文限制由该作业揭露。原source/reg/report/terminal/stderr均保留。独立fit_inference_context仅L92改为with torch.inference_mode(): packed=selector.encoder_graph(history)，没有改病例、谱、目标、门或helper；9537真实COMPLETED0:0/11:53（04:55:22→05:07:15，程序711.487s/peak15.011GB），完整600targets、首2train×self/conditional共4个NumPy投影controls、2sweeps、nativeJ/F32场/ownPT恢复/接续和末source/data门全过。

该模型是监督H-selector路线：继承9533 ownPT0fe2的1024Adam+2onehot ALS，新增mu=1的2次history-conditioned ALS而非SGD；600train实际500锚/502–2000标签重建runtimeU32/S/Gram、nativeF32 observed/ref/correction/decay一致的self与conditional目标。相较9533同时改变目标约定和条件项，不能单因果归于A。额外600×600的past-cache K2矩阵排自身、encoded已经scale，不是out-of-fold；前2真实fresh query与cache邻居ID均相同但weights/encoded非逐值同（首例encoded max差.002774），全600 fresh-cache等价仍GAP，未按fresh差异修改A。使用同600训练未来、长期监督H编码器及历史val选择过的selector，绝非strictB；两个F64 target数组各[600,750,128]及mixing仅server训练资产，不是部署未来查询。

原生ownPT恢复后同固定12val、每例750×43573物理F64时空RMS/150mV或1200nM后等权：sweep1 V6.053442574675963%/Ca6.782953843859266%，fixedlast=best2 V6.031994684878591%/Ca6.753090208502055%。较9533 last6.059490/6.830982%仅小幅改善，仍未监督5%、没有新90/事件或>2k准确成绩，不是Pure教师自身提升或约300ms推理结果。谱/U/ref/selector冻结、运行纯NN无CRN；latentJ单调并非全部真实物理fieldJ单调的证明。直接C/fit原失败report67f540b7…/terminal21353590…；新source8d3d2c88…/reg22f0255f…/report47ab35fa…/terminalb0f2b759…，sweep1 PTf0efaa19…、last/best2 PTc7b74d64…；完整SHA见SOURCE_MAP。原父与失败不改，不提交90或自动加sweep。

### NODE-PAST21-TRAINING-PRIOR-001（2026-11-08，9538，训练期过去辅助资产）

9538真实COMPLETED0:0/6:32（05:00:30→05:07:02；程序389.105s），seed20261125仅train元数据均匀无放回固定8例：017/s08、002/s16、000/s22、006/s05、008/s13、005/s09、013/s21、007/s00；共用同seed独立均匀512节点。全图当前.02ms split map先推进再采样，字典为train-only52完整初态模板（8b32…），图f007…，没有query full_init、未来字段/监督PT或旧future teacher。20train文件的u shape只作元数据，实际字段读取全在0:251及x_uni，before/after stat和各past Cbytes/source/asset SHA门均过；是额外特权初态先验预算，不是一般V/Ca历史即可识别真q。

新gen66c951仅可选state_capture/past透传与导出，默认None保留旧f463数值及4返回值。首实际017/s08的0–2ms旧源/newNone/newcapture全q/VCa bitwise、0/2节点与全锚点12门过；不据此声称全8×500ms逐点重跑旧baseline。8例原过去<1%/全.02输出端点finite、正浓度/门控域及reset域门通过；过去全251帧V约.00935–.00950%/Ca.00748–.00799%、500各场<.011%，只说明当前先验重放的过去相容，非NN预测精度、内部RK stage全部域、连续CRN收敛或历史v10字节重放认证。

8份F32资产各sampled_state[251,512,21]、8张全图状态[0,2,100,102,300,302,498,500]及单列state500_after_visible_reset，共349,986,352bytes；全8anchor与采样节点逐值对齐、500前后hidden19精确不变、post visible等actual500。sample/full均500−，观测校正500+不是自主转移标签；不保存重复全251帧VCa。诚实名称“train-only特权初态先验下的past21辅助监督/当前离散map蒸馏”，可作future-label-free训练先验，不称完全无标签/真q/未来10%/部署CRN或300ms。尚未用这些资产训练新NN，禁止继承9537等已见未来的PT冒充strictB。

直接P21=server archive/方法研究/无标签物理约束/纯AI状态推进/past21_supervision；gen66c951…/driver8cbee1d4…/regfd23c865…/report9994035a…/terminale3e271b4…/plana7d21932…/nodesc383a834…；8 NPZ SHA逐份在原report.cases[].artifact。原A34 f463原件保留、gen66c正式复用保留，不清理/下载资产。

9539 CPU1/1G/1min实际COMPLETED0/1s仅stdlib摘9537已存2summary/24case及9538已存8past metrics，sourcea9455ee2…/reg8b891e3e…/delivery_reportf50fc736…/terminal00131144…。只做源/输入绑定和数值摘录，不加载Torch/数组或重新预测/重算NRMSE。现memory_physics新增latent_flow_conditional_{summary.csv,cases.csv,metrics.json}、past21_prior_{cases.csv,metrics.json}，server原文件symlink+仅SCP量化、五SHA两端同；PT/NPZ/源码/日志不下，不覆盖原ridge三量化，完整SHA见SOURCE_MAP。范围experimental/partial-result，不升级模型准确性。

NODE-LEARNED-LATENT-FLOW-001的9540表示资产补证：实际COMPLETED0:0/18:53（05:19:38→05:38:31），600唯一train全部完成、raw_latent_complete/usable及必要表示门true。每例750帧502–2000、全43573节点物理F64时空RMS/150mV或1200nM后600例等权，raw U256 oracle V2.59219008384885%/Ca2.5897503201985765%，time128再U256复合2.593483131431552%/2.5899932578153275%。旧U128前列精确、正交max3.33e−15、全600旧z128前缀/联合残差不增和固定2train独立CPU对照门过。使用train真实未来的oracle表示资产，不是0–500预测、监督NN已5%、strictB或推理速度；额外子空间是nested随机C/Q近似，非全局最优rank256。原CPU9519部分产物/旧U128/9523完整z均保留。

9542同SSM扩维拟合已由root提交：nested_U256/learned_flow_H_fit，sourcef4bee337…/regbb8ea8a9…；2026-11-08 05:45:48实际查询RUNNING2:15，起05:43:33，单4090/4CPU64G/30min/no-requeue。继承9537 ownPT、旧128读出保留/新增128读出零初始化，重算600监督目标后仅2次conditional ALS；同原12val的5%候选门与软件完整性分开。当前没有该作业完成或新val精度证据，不自动90；静审只记录源码核对，不升为数值认证。

NODE-PAST21-TRAINING-PRIOR-001的9541失败补证：CPU4/32G/5min实际FAILED1:0/2s（05:43:13→05:43:15），entryd5c8b746在L590 checks.update(内写字典键值但缺外层{}，L591 SyntaxError。前置AST即停，0测试/0元数据计划/0字段读取/0backward/0optimizer；此前独立静审也漏掉该语法点，不把静审当实际通过。原R=past21_training的source/reg/manifest/report和终态完整保留；source_tests.err72a8177a…与slurm-9541.err795580d6…是不同文件。dict_syntax_fix仅准备，尚无执行通过证据；这不是q训练数值或精度失败，9538既有8资产不变。

同节点9543后续实际准入：独立dict_syntax_fix仅给原entry补update({及})两个字典括号（actual diff核过，new5440aab1…），driver932472/test178921b7/model087a均未改。CPU4/32G/5min实际COMPLETED0:0/32s（05:48:07→05:48:39，程序30.213s），134既有tests/CLI0/全部source与信息边界门过；9541原失败仍保留，不改写为通过。

真实反向仅train017/s08的fields0:251之固定512节点，原节点重映射local0..511；251次单observed-GRU、NN自生q19初始化后250次未teacher-force推进，loss=.343417763710022，1backward/0optimizer、八个q-head参数梯度逐项finite且非零。AR9f39全49参数与W0冻结、无grad且全部模型/输入字节不变；实际warm的CRN RHS/ionic/reaction、两defect、场step/path/decode均0调用，没有未来/full_init读取。512零coords/identity图仅未使用的构造占位，不能外推全图场/2k反向或部署精度；q标签仍是9538特权训练初态先验的当前map辅助标签而非trueq。泛134测试中的物理函数与这次warm范围分开，部署模型仍纯NN。

同一CPU仅生成prepared metadata320计划：seed20261126从600train元数据均匀32例各两次，共64joint；warm原8资产×32=256，joint主32与轮转aux8各自读取自身过去，物理课程16/16/32对应1000/.001、1500/.003、2000/.01。plan_report明确training_executed=false、固定last320/过去验证诊断，无未来标签/活动筛选；GPU320尚未提交，fullshape2k零更新准入仍属后续合同。直接D=past21_training/dict_syntax_fix，reportcdd72120…/terminalb15da5d8…/CPU3155bcbb…/plan0d41a64f…/plan_report0b236e59…，完整SHA见SOURCE_MAP。

NODE-LEARNED-LATENT-FLOW-001的9542实际结果：COMPLETED0:0/11:38（05:43:33→05:55:11，程序695.610s/peak16.202GB），600train目标完整后2次rank-expansion conditional ALS；继承9537 c7b74的1024Adam+2onehot ALS+2conditional ALS另记，非新Adam/反向训练。旧128U/W复制、新128读出零初始化的父对照、首2train×两角色CPU投影、固定ridge求解/nativeJ/F32场、ownPT重载、源和数据门及完整状态接续全部通过。首val750对3×250场归一化max1.74623e−6、完整状态max1.90735e−6，延250有限仅软件范围，不代表>2000ms准确或约300ms部署时延。

同原固定12val、每例750帧502–2000×43573节点物理F64时空RMS/150mV或1200nM后12等权：sweep1 V5.716158292496693%/Ca6.452126366088097%，fixedlast=best2 V5.692073572322032%/Ca6.42701663812446%。较原9537 6.031994685/6.753090209%有改善，仍双场未监督5%、不提交90；9540 train oracle2.592190/2.589750%仍不能当该模型精度。部署学得SSM+既有past selector无CRN，仍是有监督H-selector候选、不是Pure教师或strictB两分支完成。report完整性passed与精度失败分开；本次只读报告/验证JSON及文件SHA，未独立重算raw预测，不因静审或同job门升级证据。report6fcd4566…/terminal2d9aea35…/last=best2 0e5281da…完整指针见SOURCE_MAP；原9537/9540保留。

NODE-PAST21-TRAINING-PRIOR-001的9544正式候选已由root唯一提交，05:58:09起、05:59:08实际RUNNING0:59，单4090/4CPU64G/45min/no-requeue。past21_training/dict_syntax_fix/training_noH使用薄driverc743cffc…/card907371eb…调用正式entry5440，不另训练循环；计划0d41a64f…固定320=256past-q warm+64joint，AR49严格过去祖源与52初态模板past21特权辅助边界保留。先全图2k正lambda .01零更新反向准入，再计划更新/过去诊断/fixedlast，未来真实标签不读，部署全NN无CRN。root另于05:59:14实读formalreport已training10/320，full2k BW19.823s/0opt/finite/weights unchanged；这是准入与运行进度，此刻没有完整训练、未来10%或时延结论，不自动90、不扩大两分支完成范围。

NODE-LEARNED-LATENT-FLOW-001的9545冻结诊断实际COMPLETED0:0/45s（06:12:47→06:13:32，程序42.906s/peak13.043GB），0backward/0optimizer、模型/selector/source不变、原12预测Cbytes及指标容差门通过。全部600只读实际500锚和已存targets，latent Jself=54383351.67204733、Jcond=112086598.99679494，ridgeM=46729.536034545/ridgeW=51106.34537785，合计166567786.55025464精确复现9542；这是Euclidean latent代理目标，不是物理场误差贡献率。

同750×N物理F64 RMS/150mV或1200nM、组内病例等权：固定train000/s0..3 own NN3.482981/4.037529%、对应runtime-span oracle2.440784/2.443447%；cached LOO-K2 NN3.468367/4.019690%、oracle2.360767/2.404975%。这4例未出现own显著好于K2，不支持据此把主要限制唯一归于K2初始化；4例不可当600物理均值。12val NN5.692074/6.427017%、runtime-span oracle3.083662/3.174399%、actual500同B oracle3.283559/3.319650%；直接NN到runtime oracle RMS4.719340/5.427731%，没有用NRMSE相减归因。每个view保留自己的nativeF32 ref/obs/correction常量后作F64 BGram投影；oracle允许未来知情的逐帧自由z，不满足原共享动力学时序，不能称预测、任意initializer下界、唯一根因或5%已达。逐case先冻预测后GT，12val逐case先核9542原SHA；非本job all12先冻才任何GT。原9542失败5%不改。

直接nested_U256/learned_flow_H_fit/diagnostics，source4f2ed670…/reg21a7b7d1…/report5be897cc…/terminal1b2bec22…；完整量化与SHA见SOURCE_MAP，本次只读产物未独立重跑。下一固定9542谱/读出等权重的未来知情单初态delta-h ridge oracle可行性probe仅准备、未提交：保持时间转移约束来探查可达余量，不改PT、不训练历史g，也不把该oracle当部署结果。9544仍运行、无完整320或未来精度记录；producer adapter363a/templateac4a仅备稿，actual权重/报告终态未就绪时不执行。

NODE-PAST21-TRAINING-PRIOR-001的9544后续终态实际COMPLETED0:0/25:12（05:58:09→06:23:21），320/320=256past21 warm+64joint完成，formal11/launch13项final checks全true、ownPT严格重载/source/数据/资产不变，原2k零更新准入保留。fixedlast320自身PT9d96bb49…；过去验证仍仅12例共36个case-prefix100/200/300→500组合，物理F64 RMS/150mV或1200nM后组合等权，V2.1753295443127717%/Ca1.7702419219474814%，不是502–2000预测，也不与不同预算的旧B/E作因果收益归因。AR49与train52特权past-map q19辅助先验公开，future训练仅方程约束、部署NN无CRN，不能称无任何监督。

evaluation/produce_noH_registration.json62fc37dd…已在实际终态后独立finalize，绑定formal3713e7e7…/launch8d5ec790…/terminal58238a1b…/lastPT9d96bb49…，source363a/templateac4a及预测数值循环不变；本次实读final卡相对template仅状态与实际pins，未自行提交。尚无本候选90预测冻结或未来NRMSE10%/事件/速度成绩，完整训练的软件通过不替代未来评分，原9541失败保留。

root审后只把卡内执行授权false改true，实际作业输入reg为a804e3ad…（62fc为审前终态绑定稿，templateac4a未改），06:26:33唯一提交9546 produce90/4090/4CPU32G20min/no-requeue；06:27:09实际RUNNING0:36。输出evaluation/AR_q19_noH/produce，仍无完成或未来精度结果，后续须全90冻结/source/接续准入后独立评分。

NODE-LEARNED-LATENT-FLOW-001的9547初态oracle实际COMPLETED0:0/58s（06:31:19→06:32:17，程序56.545s/peak16.029GB），冻结9542全部NN参数/谱/读出/selector，0backward/0optimizer；共享加权设计的正ridge仅求未来知情临时delta-h，并同时替换hidden及initial clone、500锚与校正保持。600train delta[600,1024]F32/2457728bytes完整usable，在任何val字段/val oracle前关闭并SHA固定；val hidden未导出。所有normal/正则J不增、4train nativeF32对idealF64、500exact/source/model门过，不是新预测器。

仍按750全场物理F64 RMS/150mV或1200nM后组内病例等权：4train cachedK2原3.468367/4.019690%→未来h0 native oracle3.046239/3.603959%；原12val5.692074/6.427017%→未来h0 native oracle4.122762730049583/4.867049635050221%。这只证明当前固定flow存在一个正则化未来知情可行初态可改善所测组均值，不是NN预测5%通过、无正则最优误差/任意initializer下界或过去能估计该状态。与9545逐帧自由z oracle严格区分；下一past-only residual initializer g仅授权设计/实现准备，未测试/训练，不改原9542精度判定，也不把600train未来delta监督混入strictB。

NODE-PAST21-TRAINING-PRIOR-001的9546后续实际COMPLETED0:0/5:44（06:26:33→06:32:17），320 ownPT9d96的全部90test预测先冻结，report580b41b5…/manifest0f520100…/terminal6427915c…一致；原source363a/reg a804与来源/onlypast/自身完整state分窗bitwise、延250步至2500finite门通过，生产无futureGT/CRN，非未来准确性或热时延成绩。9548已由root唯一提交独立CPU评分，source0404/实际执行卡ec90f53d…（2c331975为审前稿），06:38:10起CPU4/32G20min/no-requeue，06:39:10查询RUNNING1:00；尚无新90未来NRMSE10%/事件结论。只读核查并保留原证据，未自行运行或提交。

同节点9548实际COMPLETED0:0/10:07（06:38:10→06:48:17，程序605.583s），冻结90test的独立CPU物理评分完成450case-window/15summary/67500frame及43末窗GT-active/47quiet分层，source/data/完整性与末7项软件检查全true。主口径是各例502–2000共750帧×43573节点物理F64时空RMSE/150mV或1200nM，再90例等权；V37.3502296314422%/Ca26.717022016049214%，两场均未10%，0/90例双场同时达门。报告passed=true仅评分完整，科学field gate=false；物理减原归一化NRMSE最大2.0100892673e−8 fraction，不能用这一换算舍入解释大误差。近窗502–1000已34.174933/22.195691%，不把失败只称远期漂移。

末1502–2000真激活1935393、pred24065、matched2152、missed1933241、false21913，microF1=.002196525773964025、recall=.0011119188712576723，活动漏检仍严重；非“完全flat/永久熄灭”，也不能由该结果唯一归于初始化、K2、物理约束或某种传播机制。该320候选训练/初始化仍无500+真标签，先90预测冻结才评分，部署无CRN；过去12val约2%与9547未来知情oracle约4%均不能替代本实际预测。现结果仅否定本预算/先验/结构配置的10%达标，不扩成strictB不可能；不授权同配追加训练或重复作业，新机制仅只读review。

直接score_report8d91fbae…/terminal8f019c0c…；physics已仅将三纯量化交付原memory_physics/past21_ar_q19_noH_{summary.csv,cases.csv,metrics.json}，本轮OS SHA核实server/本机逐项同ec2f0434…/27a65785…/b5c49c8e…。旧E/旧B输出不覆盖，PT/NPZ/source/log不下；本次只读产物，未重复评分或提交。完整SHA及原server路径见SOURCE_MAP。

NODE-LEARNED-LATENT-FLOW-001的g软件使能9549：实际COMPLETED0:0/22s（07:06:45→07:07:07），准入程序20.794s，136既有tests用时13.440s全过/CLI0/实际模块SHA和来源门通过。隔离stage仅4新body（entry0da806/model3a776/kernel72e731/testsbed2b3）+35条Dfix链接；optional g=None保留旧路径，单次select_with_features/ctx外clone、H坐标loss/fresh基线平移、F64factor自身保存及续推测试通过，但仅软件范围。

另一次真实train000/s0只读fields0:251后选固定节点0..3，使用既有test fixture结构/PCA而非正式9542父/PCA64；零末层3步与no-head完整state/场逐值同（归一化max0），单head backward/0optimizer、末层梯度范数.1126245633有限非零，flow冻结/权重不变/ownPT reload/F64factor/无CUDA门过。不能写成正式43573节点750步、完整fresh600特征/PCA64/新labels或g训练精度准入。下一head-only GPU30min方案仅准备未提交，正式父同12原native Cbytes零头控制、train-only fresh600与新标签仍待其后实际GPU合同；9547 oracle和9548失败均不改。direct reporta1caf48b…/CPUd3808c45…/terminalb841ae88…/manifest82f6ab5c…，详SOURCE_MAP。

NODE-PAST21-TRAINING-PRIOR-001补充9550：实际COMPLETED0:0/13s（07:14:24→07:14:37），CPU4/32G；冻结9544 ownPT9d96、原8个已训练train例各512节点，仅fields0:251，0backward/0optimizer，CRN/field-step/defect mock调用均0、权重及source/data不变。对同一past-map先验q19的scaled误差，direct/replay平均MSE=.008535881203337417/.0047592606326484375，MAE=.04972617809450125/.032882012248253684；19项中钠门h、Ki、Caup的MSE反升。分母为各q分量尺度[1]×15+[15,150,2,2]，不是V/Ca NRMSE或真q；8例是warm训练内比较，不能据均值直接换部署初始化器、声称泛化/未来10%或唯一根因。reportf8aece25…/controller3ad099a2…/304行component_metrics fd5fec56…，只读实核，未重算。

本轮实读P21冻结gen66c951的compiled_physical_phase:356–407/replay_past_q500:409–453及driver8cbee:113，明确修正可能的混淆：raw0由声明的train52完整态字典匹配，0→500全21态自主推进；2ms只是采样/capture，不把真实观测写回微步或每个2ms。500结束才把V/Ca重置为actual500，q19逐值保留，采集的500^-在此之前。9550 NN replay则以真实过去V/Ca和cleanGRU逐2ms驱动自产q（不喂先验q），两种“replay”不是同一条件。旧A8等独立受迫物理teacher记录不因此改写；P21是训练期特权初态先验/current-map辅助标签，非真隐藏态或部署求解。

截至root 07:36:18实际快照，9551 g候选RUNNING3:28、fresh420/600、0optimizer，sourcee600/reg529b，CPU9549/136之后的30min4090/4CPU64G新合同尚无结果；9552 RUNNING1:13/10min、sourceb05c/实际执行reg31839870…，仅冻结权重的90条NN预测与旧预测场差及旧GT误差metadata的三角下界，不新读GT字段、不当新accuracy。两源/card已静读，未独立GPU复算，不写完成、5%/10%或部署收益；未自行提交/修改作业。
NODE-LEARNED-LATENT-FLOW-001的9551后续实际COMPLETED0:0/7:36（07:32:51→07:40:27，程序453.937s），fresh600与零头12例全750帧Cbytes、4096次head-only更新/262144抽样访问、冻结flow/selector、ownPT重载与接续/2500finite/source门过；flow参数更新0，不是总optimizer0。仍仅原12val：父9542 V5.6920735723%/Ca6.4270166381%；新候选按两场max选best2048为5.7793430636%/6.4910355695%，fixedlast4096为5.9779481095%/6.6652486764%。四个新选点两场均劣于父，validation_both5pct=false，未形成监督5%收益；不当60val/90test或9547 oracle成功。每例502–2000全750×43573先物理F64 RMS/150mV或1200nM，再12例等权。reportde2319a6…/terminal9536ff2d…/val_best.pt df7e61e1…/lastfe608a53…，sourcee600/reg529b不变；只读实核，不升级独立数值复算。

NODE-PAST21-TRAINING-PRIOR-001的9552实际TIMEOUT/0:15、运行10:20（07:35:06→07:45:26，申请10min），partial status=compared_90/passed=false：90个新旧场差标量已记录，但final_integrity不存在，GPU内存中模型after指纹未持久化，新90场数组未存，不能独立复算这些差。保留partial61de02d6…/terminal8896bb8c…/sourceb05c/reg31839870原状态，不能把90条标量、旧GT误差metadata三角下界或CPU后验静审写成新accuracy/完整GPU成功；后验CPU只准备未执行，不续时/重跑/自动90。

研究者最新重申的部署边界：AI代理直接替代CRN，推理仅学习模型推进V/Ca及完整学习状态，禁止CRN RHS/ionic/microstep或19态方程求解；物理仅离线训练、辅助标签/先验和约束。9551监督H初始化器失败与9552超时均不改此目标，目前仍没有满足当前完整精度/可延续与速度要求的达标AI替代器。本轮无新预测/评分、作业提交、参数下载或模型修改，CURRENT/README/problem由root维护。
NODE-LEARNED-LATENT-FLOW-001后续9553全60val由root于08:10:24唯一提交，08:10:49实际squeue/scontrol为RUNNING0:25；单4090/4CPU64G10min/no-requeue，原watcher启。固定9542 parent→9551 valbest2048、020/021各30例，直接冻结entry0da.validate逐病例预测750帧物化SHA后再读该例GT，原12预测/各场指标及原序均值须exact复现。新全60是更广开发验证，原12失败保留，固定5%门未改；软件完整性与精度分开，无优化/CRN/90test或自动90。本次source209f/card68b3实际静读及查询仅支持已提交/RUNNING，不写完成、60val数值或新达标模型。

NODE-PAST21-TRAINING-PRIOR-001的9554后验CPU实际COMPLETED0:0/31s（08:14:17→08:14:48，4CPU32G5min/no-requeue），sourceee419不变，root仅执行旗改true后的实际注册为d1f860fc…（f94ed127为审前稿）。metadata各门过、144项当前文件SHA/bytes/stat一致；旧9548逐例GT误差metadata重聚合均值V=.373502296314422/Ca=.2671702201604922，9552自报新旧场差均值=.0005893161766714853/.0005208733250819433，原global反三角条件下界=.37291298013775054/.26664934683541025 fraction，mean(caseclip)在舍入内相同，均>10%。口径仍每例750×43573物理RMS/150mV或1200nM后90等权。只能在90个producer差标量及病例/度量对应正确的条件下，排除“冻结9544权重仅换预先固定all19 qReplay初始化便救回10%”；不是新GT评分、独立GPU场差复算、全q无效或唯一因果结论。

9552原TIMEOUT/passedfalse/final_integrity及GPU内存model-after缺失、新90数组未保存均未补，9554 passed=true仅条件元数据/文件审计，explicit original_GPU_result_upgraded=false/independent_GPU_difference_recomputed=false。没有加载NN/解析GT字段/构造预测/更新或新精度认证；report5210b9ef…/quantad0e2e7c…/90case_bound CSV2f3b17a0…/terminal98f6e602…只server。本轮只读记录，不提交后续/自动90，不预填9553全60终态或结果，部署纯AI、CRN只离线边界不变。

NODE-LEARNED-LATENT-FLOW-001的9553实际COMPLETED0:0/8:23（08:10:24→08:18:47，程序500.733s），两冻结H派生AI候选在020/021完整60val、每例750×43573物理F64 RMS/150mV或1200nM后病例等权。9542 parent V5.215449034694223%/Ca5.540025141097542%；9551 best2048 V5.1957262609543184%/Ca5.533818717929172%。两者双场5%门均false，不提交新90。g在全60两场略改善，与其原12较差并存，不能把原12结论概括为所有60均更差，也不把新60均值改写成原12成功。

原12预测Cbytes/逐例指标/原序summary均exact，全部120次rollout/0optimizer、预测先于各例GT、模型/source/PT/data前后与noCRN末integrity门通过；report passed=true仅软件与评分完整性，不是科学5%通过。全60为开发验证扩展、非盲90test/新权重训练，500.733s是整个双候选评估作业耗时，不是部署热时延；无完整目标成功或noH分支认证。report02eaccf0…/terminal2f331b00…/两summary fe89c853…/120case e156e382…/纯量化a65ab141…直接源见SOURCE_MAP，三量化可供交付但本轮未下载数组/权重或新提交。后继结构仅准备，尚无运行/精度或默认替换。

NODE-CASE-COEFFICIENT-FLOW-001（internal，软件/小规模数值partial-result，预测未评估）：新增CaseCoefficientFlow把旧case模态与共享readout乘积展开为可独立拟合的case×cos/sin×spatial系数C，继承9542固定谱/U/锚，F64 clock与C收缩后nativeF32空间解码，完整六元状态接续；ownPT直接重建，无CRN RHS/ionic/微步或固定750表/2k终止分支，旧StableLatentFlow默认路径保留。固定谱helper解D=AᵀA+μI、K=TᵀT及实际physical BGram的三重谱欧氏C-ridge，尚未对真实600例拟合；未来target闭式拟合仍属有监督训练，不因0Adam称零训练或strictB。

9555实际COMPLETED0:0/28s（08:35:14→08:35:42，程序26.610s，CPU4/32G），138既有文件tests/CLI0/实际39source门通过：nonI空间Gram+非对称A与独立Kronecker/autograd RHS、parent/input不变、native续窗/ownload等仅软件数学范围。两target只mmap头，实际均F64(600,750,256)，freshmix I64/F32(600,2)；真实train000/s0只读250:251可见500锚和已冻ids[348,120]/weights，正式父新旧3step归一化max1.9402553638e−7<1e−5，500exact/六态/F64clock/F32C/parent+source+input/data不变/noCUDA通过。此不是全750实际父对照、GPU600fit、5%/10%准确率或推理速度，旧source/PT不动，尚无新权重成绩。admission8280164f…/CPU9ace5477…/terminal3defdeca…及source59cd/card26e699/manifestc48950见SOURCE_MAP。

9553的full60_summary与metrics纯量化已由root实际交付原memory_physics/latent_flow_full60_{summary.csv,metrics.json}，本轮仅OS核实本机与server原文件链接SHA分别fe89c853…/a65ab141…相同；120case明细仍archive，未下载数组/参数。原两模型60val均未5%，本软件候选不能替代该负结果；后续GPU source/card待actor锁定再审，未自行提交或写已拟合。

NODE-CASE-COEFFICIENT-FLOW-001后续9556由root于08:47:17唯一提交，08:47:40一次实际squeue/scontrol为RUNNING0:23；source86fc/card64bd、单4090/4CPU64G30min/no-requeue/原watcher。固定一次监督闭式C学习及自身PT后全60评估，部署纯NN；这是已提交/运行证据，尚无fit完成、精度或速度结论，不自动90，也未新跑物理baseline。本轮仅查询并入账，不等待结果或操作作业。

NODE-CASE-COEFFICIENT-FLOW-001的9556实际COMPLETED0:0/4:42（08:47:17→08:51:59，程序279.676s），600监督target固定一次闭式C学习、0optimizer；prefit原12父Cbytes/新750近似、F64及nativeJ不增、ownPT单load、全60/末source-model-data门均过。冻结ownPT681b0da5…，原020/021全60例的502–2000共750×43573物理F64 RMS/150mV或1200nM后病例等权，V4.886120674638014%/Ca4.967463101756708%，有限开发val双场5%门通过；这是H派生监督AI候选的有限场均值，不是逐点/逐例保证、90test/无H或strictB达标。

必须同时保留首val020/s0的失败范围：502–2000预测V最低−109.077560mV、Ca最低−.000127571344mM；其完整状态继续到2002–2500虽finite、连续750对3×250归一max5.08626302e−8，但V范围−3018.761475至3261.015625mV、Ca−.0292640589至.0324442126mM，明显不生理，不能称自由窗口合格/目标完成。源码是同一学习clock/系数和完整六态推进，无2k时间分支/CRN或未来重编码；真实接续接口不保证外推准确/物理有效。F64 J166523136.419→118753983.692、normal残差7.3955e−16与condition1.32285e9只作数值/拟合记录，不据此确定坏尾部唯一原因；native J是latent/Gspace proxy，非rawNRMSE。

report9b4210d7…/controller77a768f0…/validation60fc4cd6a7…/last681b0da5…直接SHA见SOURCE_MAP。未改μ/λ/clip或旧失败；root仅授权准备明确502–2000有限范围的冻结90forecast-only及独立CPU评分材料，尚未提交，不预报90/事件/速度。全60实测属有限范围partial-result，当前完整AI替代CRN目标仍未完成；本轮仅只读产物和四doc，不跑新实验或下载数组/PT。

NODE-JOINT-STATE-MAP-001（新Joint Q21学习映射，CPU准入未通过）：9557实际FAILED1:0/18s（08:58:10→08:58:28），报告failed_existing_regressions/passedfalse。旧Ghead bed136测试执行136项、13.552s、2个residual-initializer tests ERROR，CLI0；仅latent_kernel的module_check=false，实际误导入旧去除包入口workspace的12fcb6d5版本，缺LatentKernelForecast.select_with_features，预期是stage72e731版本。39库文件本身hash正确，不是Joint NN算术/物理精度失败，也不能称136通过或与新C138混写。generic导入次序未先保护kernel而被旧.resolve路径影响，上轮静审漏掉这一缺口，以真实失败为准。

报告field_reads/array_reads均空，0新全图endpoint backward/0optimizer，尚未进入JointMap新32pair/rare boundary/q→field/ownPT诊断或新teacher100micro，不能声称新分支使能/10%。原模型0681/entry92f/39source与9557失败材料保留；实际执行卡080bb530…（3b0daf72审前）、source d8f355b0…/reportc1145179…/CPUd204e43c…/terminal16417666…见SOURCE_MAP。后继新子目录adapter仅准备：精确替换generic子进程为stage五模块先预载再runpy，不改两Joint库/旧测试或原报告；未提交/重跑/放门。本轮只读入账后停写，CRN仍只离线，部署AI边界不变。

NODE-JOINT-STATE-MAP-001的9558独立import-isolation CPU实际FAILED1:0/38s（09:05:49→09:06:27），136/CLI与实际module/source门全过，9557 kernel导入问题已解决；原模型0681/entry92f/39库不变。新真实017/s08全43573节点endpoint已1backward/0optimizer，graph/head有限非零/q→V/右端detach/冻结initializer、ownPT单load无CRN、实际past初始化后4 vs2+2完整Q21/field bitwise及源/数据/权重门均过。overall仍failed_admission/passedfalse，唯一rare/gate_recovery_proxy=false：固定32pairs找不到“恢复proxy∩原门值精确0/1∩teacher门变化>1e−5”的样本，故covered=false，不是观测到恢复梯度为零。首pair确有39861个恢复proxy节点，不能误说没有恢复相位；activation原始边界有11门，结构/实际loss三梯度门全过。

原9558失败/136记录与零更新admission PT54fc6167…保留；实际执行卡ee022aff…（725b审前）、adapter b92cf…/report654c7efa…/CPUf75b0380…/terminala432e11d…见SOURCE_MAP。actor仅准备独立恢复interior梯度补查，可复用同一零训练PT，但不能把没覆盖的exact-boundary门改成已测/通过，未改模型或新增训练/数值teacher100micro。此为coverage准入失败及部分软件使能，不是JointMap精度/10%或整体验收通过；本轮只读记忆后停写。

NODE-CASE-COEFFICIENT-FLOW-001后续9559由root于09:11:35唯一提交，09:12:33一次实际查询RUNNING0:58；冻结681b、source d8b79/card d555、4090/4CPU64G15min/no-requeue/原watcher，只生成有限502–2000的90test物理F32预测并先全冻，尚未记完成或任何90分数，不自动CPU评分。已知负Ca和2002–2500极端幅值/full_goal_qualified=false持续显式保留，有限评估不代表自由窗口合格。本轮仅查询入账，不操作job/改权重或指标门。

NODE-JOINT-STATE-MAP-001的独立9560实际COMPLETED0:0/6s（09:14:28→09:14:34，程序4.544s），同9558零训练PT54fc/权重未变、0参数backward/0optimizer、仅2次输出autograd；不重136/历史编码或CRN积分。固定32pair首017/s08的0→2ms恢复proxy中39861nodes、398729个移动门，起点门范围.0002846272... .9988693595、原生精确边界数0；结构target导数全正、与解析式最大差9.3132e−10，实际MSE错配target梯度全有限非零，mix导数有限。仅支持所观测恢复内点可学习，不能写成未见真实0/1恢复边界被数值验证；原9558 failed_admission/passedfalse和9557导入失败均保持。

root结合9558已过的全图/activation边界/ownPT/四步组件与9560内点补证，认为可准备后续GPU软件候选；这不是改原失败或长期精度验收，恢复边界覆盖与物理参考数值match/学习效果仍有GAP。f40源/实际卡d2175f60…（726c审前）/reportfa71a52a…/terminal23b921db…见SOURCE_MAP；512+64GPU材料仅准备未提交，未授权自动训练/新10%结果。

NODE-CASE-COEFFICIENT-FLOW-001的9559实际COMPLETED0:0/2:33（09:11:35→09:14:08），681b固定模型的全部90有限502–2000物理F32预测先冻结，onlypast/noGT/完整state分窗及source/PT/model/data末门过；report614232e9…/manifest68f91da4…/terminala45b48c8…，无90准确性结论。已知极端尾部/full_goal_qualified=false不变，非自由窗口合格/新盲测。实际评分卡3fb67811…已绑定真实终态、90minimal记录与normalization并静审；1dd8沿0404的独立CPU SUP5评分尚未执行，本轮不预报分数、不动模型或自动提交。

NODE-CASE-COEFFICIENT-FLOW-001的9561独立CPU评分由root于09:24:57唯一提交，09:25:39一次实际查询RUNNING0:42；4CPU32G20min/no-requeue/原watcher，E/score，source1dd8/base0404/实际卡3fb678保持。9559全90已冻结后才评分，监督5%物理F64口径未改；当前无完整90分数或接纳结论。已知负Ca/极端尾部及full_goal_qualified=false仍保留，无论有限窗口评分如何均不自动等同自由窗口完成；本轮仅查询记忆，无新模型/作业操作。

NODE-JOINT-STATE-MAP-001的9562由root于09:35:36唯一提交，09:36:21一次实际查询RUNNING0:45，4090/4CPU64G30min/no-requeue/原watcher；sourceac9不变，仅执行旗true后的实际卡a33480fd…（341f审前）。前置21通道同map数值门与512warm/64离线自访课都尚不记通过或完成，无10%/精度预测。9558原failed与9560仅恢复内点范围保持，部署全NN、CRN仅离线teacher；NNadj来自冻结AR，teacher物理L来自f007/loader6f1，两者分开，coords/nodeorder匹配不能证明图/算子完全相同。9561仍等待独立评分终态，本条不预填任何分数。

NODE-CASE-COEFFICIENT-FLOW-001的9561独立CPU实际COMPLETED0:0/11:23（09:24:57→09:36:20），450case-window/15summary/67500frame和全部source/data/payload门通过。681b固定H派生监督AI的原90test已先全冻，502–2000每例750×43573物理F64 RMS/150mV或1200nM后90等权，V4.635158276867362%/Ca4.608252653357895%，整段双场监督5%门通过；仅50/90逐例双场≤5，非逐点/逐帧保证或新盲测。raw物理与canonical归一化主值最大差1.0960234664e−8 fraction，不以F32舍入作收益。后1002–2000 V5.064117/Ca4.928125%、末1502–2000 5.644334/5.116353%另报，不用整窗均值保证各子窗。

末窗真activation1935393/pred1388944/matched832201，microF1=.5006718633、recall=.4299907047，仍有明显事件漏检；主场5%不等生理/事件达标。9556已测首val负Ca与2002–2500千mV/负Ca范围反证持续保存，full_goal_qualified=false，不称自由窗口合格、临床能力、两Pure分支完成或300ms达标。report21c063f8…/terminal668f4823…及四量化直接SHA见SOURCE_MAP；仅有限502–2000精度子结果，未重跑NN或据test改681b/μ/λ/clip。量化交付只准备路径，本轮不下NPZ/PT。

NODE-JOINT-STATE-MAP-001的9562实际FAILED1:0/1:41（09:35:36→09:37:17），stopped_after512_warm_admission/passedfalse；前置017/s08原66c/689/f007 pre0→2全21 RMS/max均0且bitwise，随后512warm完成、0self，last=warm512 PT ea301a33…，源/数据/frozeninitializer退出检查均true。24训练pair/8个498→500时间heldout的单2ms scaled V/Ca RMS1.3723656094%/2.9058926890%，identity1.3274913219%/1.0407012806%；false门仅heldout_field_RMS、recovery_gates_vs_identity、past300_guard，域/其它已登记门保持原值。12past例300→500自主补全均值V29.8602780823%/Ca32.9895169219%，不是未来NRMSE；未进入64离线自访课，也未测未来10%，不能把暖启动停止写成未来评分失败或strictB不可能。

原预算/门/9558失败不改，report837492e5…/terminalc9403d0a…/last ea301a33…直接证据见SOURCE_MAP。当前仅准备同24train/8heldout零训对512的一步误差诊断，用于区分训练拟合与时间转移，未增加训练/重试或给机制唯一归因；NNadj/物理L与train52特权past-map标签非真q的边界继续保留。本轮只读结果并四doc收束，不动CURRENT/README/source或作业。

NODE-CASE-COEFFICIENT-FLOW-001交付补记（2026-11-08 09:44:27）：root已实际SCP三份纯量化CSV至本机NeuralODE/results/long_horizon/free_window_methods_20261103/memory_physics/case_coefficient_681b_{summary,cases,per_frame}.csv；本轮只读OS hash确认三份均与服务器原9561 CSV逐字节一致，server交付区为原文件符号链接。SHA及源映射见SOURCE_MAP；不含PT/NPZ/源码/日志，不改变有限监督双5与full_goal_qualified=false的原结论。


NODE-JOINT-STATE-MAP-001补充9563固定输入诊断：实际COMPLETED0:0/6s（09:53:44→09:53:50，程序4.394142s），48次NN单步前向/1008个model×pair×component行；0新teacher/参数BW/optimizer、dataset.fields与NN.initial_state均0调用，source/PT/assets末门全过。同24个train完整Q端点（0/100/300→+2ms，24×43573 node-pair加权）零训54fc与warm512 ea301的native F32 scaled RMS：V2.4854423803%→.7817024518%，Ca1.4654777592%→.2506336656%，固定训练输入确有改善。8个498→500时间留出指标只精确复用原9562 metadata、未新跑heldout/独立原数组重算：V1.3239164067%→1.3723656094%，Ca1.0265998001%→2.9058926890%，两场均退化；其病例身份并非全新heldout病例。native先F32差/尺度再double与9562相同，独立physical F64先cast再差/固定150mV及.0012mM等21尺度另列，不混舍入为收益。

这支持“训练端点拟合变好而该时间留出场转移变差”的有限结论；时点/相位和运动幅度分布不同，不能唯一归因过拟合、邻接或架构。两PT输入是相同完整Q，历史编码/q500初始化未调用，不能用初始化差解释本诊断单步差。prior非真q；passedtrue只指诊断完整性，不改9562原FAILED/3门、512warm0self或未来10%尚未评分。直接report bd35e6b0…/terminal c4644679…/1008CSV173ce70e…和source48af/实际执行卡a3d66bff见SOURCE_MAP；本轮只读记忆，无新增训练/重试/下载数组或模型。


NODE-JOINT-STATE-MAP-001新增过去覆盖资产9564：root于10:07:01唯一提交，10:07:27一次只读squeue/scontrol为RUNNING0:26（4090/4CPU32G15min/no-requeue，原watcher），尚无完成/质量或精度结果。从原同8个train已冻pre100完整Q自主接续至500，拟保存22全图时刻、旧100/102/300/302/498/500全21 bitwise及原域门；新增starts140/180/220/260/340/380/420/460共64pair，498仍原留出，全部pre-visible-reset。仅离线过去辅助先验资产，noNN/PT/新字典匹配/数据fields/full_init/future，不是部署solver或NN精度。源1b648/实际卡387cab见SOURCE_MAP；未来独立固定512更新的train24→88覆盖/采样分布干预adapter仅准备，dense报告SHA待实际完成后填写，仍未提交训练，不改旧9562失败或9563受限结论。


NODE-JOINT-STATE-MAP-001的9564离线稠密past资产实际COMPLETED0:0/4:59（10:07:01→10:12:00，程序296.474547s）：同8train pre100→500完成160000微步、每例22全图时刻及64新pair；8×6个旧100/102/300/302/498/500的全21态bitwise、域、source/data/NPZ和末检查全过。此为train52特权初态先验的current-map过去辅助标签，非真q/NN精度、未来标签或部署CRN；旧498留出保持。report052604d1/terminal78ff710f及源/执行卡见SOURCE_MAP，资产只在server。

随后9565同54fc/seed20261130/512更新/lr.001、train88+held8的覆盖/访问分布干预，实际FAILED1:0/1:18（10:13:17→10:14:35，程序74.806372s），stopped_after512_warm_admission，512warm/0self；前置同map及源/数据/frozeninitializer退出门过。同88训练端点V/Ca scaled RMS2.765855/1.804670%→.832583/.241562%，不能与原24训练端点直接当同输入比较；同原8个498→500时间留出改善至V.485308674%/Ca.229403548%，均过1%场门（9562为1.372366/2.905893%）。但恢复proxy场相对identity、恢复gate相对identity、past300护栏三门false；固定12past例300→500自主补全V47.9657721%/Ca22.1138108%，V较旧29.8603%更差，端点改善不等长rollout成功。last=warm512 fb3d7196…，原9562失败不改；未进入64离线自访课/未评分未来10%，不定唯一覆盖/图/初始化因果，也不继续训练或松门。完整report2634d0f9/terminal9a5f490a及past/plan SHA见SOURCE_MAP。

NODE-CASE-COEFFICIENT-FLOW-001另有κ封顶新监督候选9566由root唯一提交，单4090/4CPU64G15min/no-requeue；本轮一次实查RUNNING1:40，源99434379/实际执行卡fcfe716b不变。仅κ1e7矩阵定λ单次C重拟合、全60原750评分和同状态至5k的540范围窗；任负Ca/宽包络越界即science拒绝，软件完整性分开、fullgoalfalse/no90，不预记完成或精度。三库/681b/旧结果未改；本轮仅核结果并四doc追加，CURRENT/README与源码/作业未动。


NODE-CASE-COEFFICIENT-FLOW-001的固定κ1e7候选9566实际COMPLETED0:0/5:48（10:14:43→10:20:31，程序346.466735s），一监督C闭式拟合、0optimizer；λ由矩阵一次确定为.12483398538857367，实际κ1.0000000000000002e7、normal残差1.9297160074e−16，原prefit/ownPT/完整状态接续和全部源/数据/参数完整性门过。全60val仍按每例750×43573物理F64 RMS/150mV或1200nM后等权，V4.8990242868%/Ca4.9934416210%，有限监督双5通过，软件passedtrue。

但60×9共540个502–5000分窗虽全finite，any_negative_ca/any_v_excursion=true，事前V[-120,80]mV与Ca[0,.01]mM宽数值包络失败；首020/s0的502–1000窗已有5个负Ca点、最小−6.92327e−6mM，不仅是>2k问题。criterion_accepted=false/scientific_rejected=true/full_goal_qualified=false：矩阵条件改善仍不足使本次模型数值范围合格，不能把finite/双5当自由窗口或生理正确。此负结果只排除这一次固定κ改法，不排除整个谱模型类，也不据此扫描更多λ/提交90。report25ab05dd/terminal7c2e2185/ownPTcdcdab90及540窗量化SHA见SOURCE_MAP；源9943/实际fcfe卡与三库/681b保持，未重跑或下载数组/参数。


NODE-JOINT-STATE-MAP-001后续配对9567由root唯一提交，本轮一次实查RUNNING0:34（15min4090/4CPU64G/no-requeue，原watcher）；同fb3d父/72过去block/seed20261201/128同序，各臂freshAdamW1e-4对1NN步+2ms与20NN步+40ms端点。协议不新增teacher/不读未来标签；400ms参考/过去补全仅诊断，非有限与不可评分/停止步数分别记录，1/20步实际训练loss/域/梯度硬门保留。源cbf0ea/实际卡de821cca见SOURCE_MAP，尚无128完成、配对科学结果或10%结论，旧512失败不改、不自动重试延时。另9566 summary/window两CSV已实际交付现memory_physics，server单源链接、本机SHA逐项核同；三份681b/cdcd/fb3d PT仅服务器，索引127–129行保留各自有限5/范围拒绝/暖启动护栏失败标签，未下载模型。


NODE-JOINT-STATE-MAP-001配对9567实际COMPLETED0:0/2:43（10:32:24→10:35:07，程序161.441130s），同fb3d父/72过去block/128同序两臂各128更新，独立freshAdamW；两ownPT严格reload、冻结initializer/source/parent/data与字段0:251门全过，CRN/defect/新teacher调用0，240行参考CSV完整。共同before仅计算一次并复用。held8单2ms V/Ca scaled RMS：共同父.485308674/.229403548%，单步control .395401194/.202534742%，20步candidate .453401148/.424290967%；candidate短Ca劣于父及control，不能只报有利长指标。

past12的已存summary是12例×prefix100/200/300共36项的物理F64空间时间RMS/150mV或1200nM后等权，非原past300-only护栏：共同75.707682850/30.024371125%，control52.022094413/34.472559041%，candidate30.432343468/10.390571869%。给定辅助先验完整Q100再NN自主200步至500，三阶段全8例域/finite均真；candidate在全部8例500ms端点V/Ca都低于control，但端点仍约V67.97–77.65%/Ca10.84–17.27%，不是整条轨迹NRMSE或可部署输入。支持本次40ms端点适配相对配对单步训练的有限长轨迹改善，同时存在单步场取舍；forward目标/时域/梯度长度共同改变，不能唯一归BPTT或根因。passedtrue只代表协议完整执行，非未来10/长期准确或原512门转pass，旧9562/9565失败不改。report96dec6c2/terminal387f3f28/两PT与三测量JSON/240CSV/plan全SHA见SOURCE_MAP；无新teacher/未来标签/90/重试/延时或参数数组下载。


NODE-JOINT-STATE-MAP-001的CPU9568实际COMPLETED0:0/1s（10:44:50→10:44:51），仅重组9567保存统计、21行/source-card-input前后与原36项均值对照全过，不是raw独立NRMSE重算。精确past300→500（12例物理F64/150mV或1200nM后等权）共同47.965772/22.113811%、单步control39.924698/23.348153%、40ms candidate17.393982/6.590127%；与原12×3prefix36项均值分开。candidate的10个40ms稀疏参考检查点先每例RMS平方均值开根再mean8为38.867813/12.236648%，单500端点mean8为72.555444/15.430679%，均为辅助priorQ100起点，非750帧或可部署未来评分。

9569随后从同c7d7父（累计map640）以同64block/128同序/seed20261202独立freshAdamW配对20步40ms与40步80ms，各新增128、累计768，实际COMPLETED0:0/3:17（10:47:20→10:50:37，程序195.146713s）；两ownPT/冻结init/源数据/无teacher/只past字段门与三阶段诊断域全过。CPU9570实际COMPLETED0:0/1s（10:55:42→10:55:43），复用原聚合不改数值算法，21行完整。对本轮40ms control，80ms candidate的past100/200/300→500分别V/Ca20.768738/13.230773%、13.426835/9.611462%、8.203070/6.850272%；control对应35.291659/20.630694%、26.860391/14.445274%、11.716825/9.197257%。candidate只有300prefix均值双场≤10，不能外推为早prefix、所有个案或未来500–2000达标；36项均值为14.132881/9.897502%，control24.622958/14.757742%。

辅助Q100的10稀疏点RMS重组candidate19.285754/12.343363%（control33.741570/18.442691%），单500端点36.070316/10.255433%（control62.047692/13.640838%）；但held8单2ms candidate .505138/.411721%略劣于control .481684/.383516%，不只报有利长指标。新目标时域/端点/梯度深度及计算量共同改变，软件完成与过去改善均不改原512失败，也不是未来10/真q/全生理或唯一因果证据；无新teacher/未来GT/90/重试。三份report/终态、两ownPT及两张21行CSV全SHA/交付见SOURCE_MAP；160ms新源卡仅静审准备，尚未执行，不预报结果。


上述160ms候选随后由root唯一提交为9571：源969d65a9不变，实际执行卡ff37bc75…（仅执行true），15min4090/4CPU64G/no-requeue/W+WATCH预核并启；本轮一次actual实查RUNNING1:29。新两臂同dfea父累计768、48blocks/same128/seed20261203，比40步80ms与80步160ms端点、各新128后预定累计896；尚无完成/诊断或未来10结果，不改两库或已记9565失败/既有科学取舍。


NODE-JOINT-STATE-MAP-001的9571实际COMPLETED0:0/5:06（10:59:33→11:04:39，程序304.294957s）：同dfea父/48过去block/seed03/128同序配对40步80ms与80步160ms，两臂各128新增、map累计896，ownPT/冻结initializer/source/数据完整性与三诊断域门过、teacher0/只fields0:251，240参考CSV齐。CPU9572实际COMPLETED0:0/1s（11:09:23→24），原7f274的21行保存统计重组及前后SHA/36均值对照全过，未重跑模型或独立重算raw预测。

160ms candidate的past100/200/300→500（每prefix12例物理F64时空RMS/150mV或1200nM后等权）为13.370501/12.683477%、9.526800/9.591793%、7.586720/6.797988%；80ms control为17.593178/11.928512%、11.473291/9.447622%、8.247801/7.191397%。candidate改善V与past300双场，past100/200的Ca却略劣control；36项均值candidate10.161341/9.691086%，control12.438090/9.522511%，不能只报有利channel或把200/300prefix双10写成未来10。held8单2ms candidate .545279/.420915%亦略劣control .533824/.398848%。辅助priorQ100的10稀疏点重组candidate11.992782/11.817897%对control15.695114/10.886240%，单500端点17.030475/10.807627%对30.574759/10.273038%，同样V改善/Ca取舍；非完整轨迹NRMSE、可部署输入或真q。未来500–2000精度仍未评分，长期数值/生理也未由这些过去指标认证。

root随后唯一提交9573真实部署输入范围probe，15min4090/4CPU64G/no-requeue，本轮一次实查RUNNING0:26。方案仅560c control80与991f candidate160各ownPT一次、同12例0–500一次编码，完整学习Q自主1250步至3k；120窗包络/域诊断、无未来GT/CRN或训练入口/raw轨迹保存，软件完整性与范围结果分开。源3ec944/执行卡0104fdc见SOURCE_MAP，尚无范围或未来精度结论、不自动90。9571/72的完整证据及第三张量化交付已实核，四doc记录后停写，不扩训/改源或操作job。


NODE-JOINT-STATE-MAP-001的真实部署输入范围9573实际COMPLETED0:0/1:28（11:20:57→11:22:25，程序86.688599s）。同固定12val各臂仅0–500的251帧一次编码，control80(560c)/candidate160(991f)各ownPT一次，完整学习Q各自主1250步至3000；24case全部完成、failure=null，120窗口均finite/scorable/正5浓度/15门域通过。24past请求/同输入/参数与源数据未变/no physics或训练入口导入等完整性门全true，0BW/optimizer/未来GT，无raw大轨迹。report.passed=true仅协议完整性；两个arm及总range_diagnostic_passed均false，宽V[-120,80]mV/Ca[0,.01]mM包络拒绝，有限/正值/门界不保证正常生理。

固定首020/s15 candidate160五个500ms窗的Vmax依次87.451836、116.878288、4560.817383、7361.017578、8728.047852mV，Camax .001259120、.002264326、1.568076849、27848.492188、329455168mM；首502–1000窗已V越界，1502–2000窗已同时严重V/Ca越界，非仅远未来问题。control80同例首窗Vmax119.466599mV、末窗Ca8151.420410mM，亦不合格；这是预定例/范围读数，不据先后唯一归因、也不作群体误差或临床结论。无numeric-domain failure，不能写成NaN或数值任务失败；当前仅拒绝两冻结模型的部署范围，无未来NRMSE/事件匹配或300ms速度成绩，不扩90。新ConvexVoltageJoint路线仅获源码/既有test准备授权，尚未回归/训练/评估，不能预写修复达标。原report7f1c0b16/CSV3bf9df14/terminal48171d81及源/卡直接见SOURCE_MAP，四doc短记后停写，未改原模型/产物/作业。

NODE-CONVEX-VOLTAGE-JOINT-001（software-admitted，精度未评）：9574 CPU实际COMPLETED0:0/20s（2026-11-08 11:58:34→11:58:54，4CPU24G/5min/noGPU/no-requeue），report completed/passedtrue、源/模块实际路径/SHA及全部输入前后门全true。仅一次既有5文件完整suite，实际142个执行条目（含继承重复，不是142个独立测试、也非单test_pure_ode计数），13.907s，无failure/error/skip；4个新增JointStateMapTests分别核旧linear公式/ownreload、Convex共享与q35继承、极端logit边界与正常区非零梯度、自有PT与完整状态接续，全部通过。

新增真实探针仅train017/s08冻结P21辅助完整Q100/102（43573节点，current-map/52train初态特权先验，非真q或部署history输入）：同991f ownPT的旧0681 alias与新defaultlinear全21输出bitwise、差0；Convex.from_linear共享张量及q35旧行继承、父不变，一次全图软件目标反向两head梯度finite非零、initializer冻结无grad、0optimizer且权重不变；单步V[-72.345070,9.520180]mV在结构界、门/正浓度通过，ownPT单load/strictrestore及4=2+2完整Q/场、保存中间态不重编码接续全部过。probe的1BW/0optimizer计数不包含旧unitfixtures可能的synthetictraining；suite原有小CRN单元测试允许，不能称整个CPU进程无physics-import。软件准入不等训练、0–500部署编码、长窗范围、未来5/10%或速度；9573原部署范围反证保持。直接源f3c91b/执行卡f49d9b/manifest753074、报告b71ec00d/CPU7863bcd3/terminald5c9c418见SOURCE_MAP；未预写或提交GPU。

root随后于12:06:13实际唯一提交GPU9575（初PENDING），J/convex_voltage/training_pilot源ed75cd42/执行卡443c2dbd绑定CPU9574报告b71ec00d、finalized=true；只记已提交，不预写warm512、配对适配、部署范围或未来精度结果。

NODE-CONVEX-VOLTAGE-JOINT-001补充9575–9577（experimental/范围拒绝，非未来精度）：9575实际COMPLETED0:0/6:49（12:06:13→12:13:02，程序406.694760s），两臂各640新增更新=同88过去2ms pair的512次V-only+同48过去160ms block的128次full-map，initializer全冻结；继承同991f/混合map896，saved cumulative1536不是所有参数训练1536次。V新增640，q35/trunk仅新增128，initializer新增0。linear保留父V行，Convex独立2Vhead用同88train pair的常数target−51.239560mV/w0≈.1初始化，架构/初始化/参数量/FLOPs不相同，不能当唯一结构因果。source/ownreload/全部inputafter门真，7个CRN/RHS/defect mock调用全0，无新teacher/未来标签；2body+37links冻结保留，旧失败不覆盖。

9577 CPU实际COMPLETED0/1s（12:19:12→13），仅按原7f274算术重组四个已存阶段×7口径=28行，软件/输入SHA/原36均值对照全过、all_reference_domains_passed=true；不是raw tensor独立误差重算。每prefix固定12例physicalF64时空RMS/150mV或1200nM后等权：Convex最终past300→500 V8.6976522%/Ca4.8972711%，all36 case×prefix8.7596490/7.2925155%；linear最终对应10.3931397/7.7355001%和13.0804512/11.7558324%。Convex的辅助priorQ100十个稀疏40ms检查点先每例RMS平方均值开根再mean8为9.3891542/9.0599187%，单500端点mean8为13.3542975/9.3695714%；非完整750帧、部署输入或未来10%。held8单2ms另是nativeF32残差后pooled RMS，非病例均值；域失败时两aux项应null/计数0，本次全部80行可评分，未筛幸存例。

实际部署范围9576 COMPLETED0/1:29（12:15:03→12:16:32，程序87.145434s）：两臂同12val各仅真实0–500一次编码后1250NN步至3000，24例/120窗全finite、正5浓度/15门界、源数据/权重/ownPT/no-physics-import完整性门真，failure=null；但两臂及总range_diagnostic_passed=false，包络与数值域必须分开。预定首020/s15 Convex五窗V约[-79.91,15.33]/[-78.06,−1.33]/[-80.81,18.78]/[-81.19,22.69]/[-81.27,24.00]mV，V受控仍不足：Ca各窗max .001794689/.057822526/516.109741/5399104/44265205760mM，1002–1500窗首先越.01。linear在1502–2000已V[-5340.99365,3823.72339]mV、Ca max8.457936mM。不是nonfinite或数值域失败，也不能据V有界/过去改善称自由窗口合格、正常生理或未来准确；不扩90、不按同配置延训。直接报告/终态/量化及两ownPT SHA见SOURCE_MAP，证据维持experimental。

NODE-BOUNDED-CASE-COEFFICIENT-FLOW-001（新增SUP机制；softwarefix supported，训练/未来精度未评）：保留CaseC的H-selector/K2、clock/U256及physical参考锚，新增锚定光滑bounded link；新C是logit单位、从0开始，不把旧681b物理C直接套link。六态携带clock/clock0/mixedC/reference_logits/observed_physical/correction，reference先native物理混合后取logit，部署仅真实0–500一次初始化后自主NN接续、无CRN/RHS。该SUP路线可合法学习600train未来，不属于旧strictB的q19/过去先验分支，不能改写旧B失败、Pure H/noH或KD完成。

CPU9578实际FAILED1:0/34s（12:35:21→12:35:55）：一次既有5文件suite146执行条目（含继承重复）及4个新bounded tests全过，真实train000/s0仅500锚43573节点/预设self bank0、一BW0opt/ownload等过；唯一真实6步vs2+4完整状态门false，corr abs2.3932848325e−11>原1e−12，场归一max4.8506381791e−8，非训练或标签精度失败。原源/卡/报告完整保留。仅Bounded._offsets改F64、新既有续窗test加入corr≤1e−14，旧Stable/Case不动、不放宽门；独立9579实际COMPLETED0/33s（12:40:20→53），146条/4新测试、真实一BW0opt/ownrestore及所有源输入门通过，场差0、corr差1.0842021725e−19。两份未训练ownPT字节SHAdd2b4aae相同不表示两版计算源码相同；仅软件修复支持，未测history/selector部署、750精度或速度。

root随后12:48:36唯一提交9580（submission快照PENDING，4090/4CPU64G30min/no-requeue），B/fit源f683818c/执行卡28a7e14c；只记提交，不预写proxy成功/2048完成或全60/5k结果。预注册同600train ownGT全750×固定512nodes缓存、self+past-only freshLOO两view，逐view真实anchor/correction反变换投影，一次既有三谱logit proxy初始化后固定2048次C-only physicalF64 loss；seed20261206、每次64随机time、每case3/4访问，lr2e−4/wd0/clip1。proxy非物理损失最优，训练子集oracle不作预测；fixedlast后才全60/750及5k范围，单partial_last仅保最新已完成前缀、不自动resume/90。全部源/CPU/提交直接路径及SHA见SOURCE_MAP，证据仍experimental。

NODE-CONVEX-VOLTAGE-JOINT-001新增B离线on-policy候选9581：root实际12:58:39唯一提交（提交快照PENDING，随后root实查RUNNING0:01），10min4090/4CPU64G/no-requeue。沿同8train仅0:251观测、own247a、freezeinitializer，新Adam1e−4固定64；自己的visited估计Q用旧66c/689离线2ms×100短map产生训练目标，目标只进loss，更新后同left由NN继续。无原dataset未来GT/full_init，但物理合成future-time目标是额外训练信息，不能写成无额外未来信息或真q；部署离线教师不回接。独立cleanchild拟同12val/60窗至3k，结果未知；失败/实际count/PT保留、不自动retry/90，与9580监督BoundedCase血缘分开。源acb3/cardb41c/实际提交凭据见SOURCE_MAP；本条不预写64完成、范围或未来10。

9581随后实际FAILED1:0/24s（12:58:39→12:59:03），report.status=failed_teacher_admission/passedfalse；上条RUNNING仅历史提交后快照，当前已结束。只首train017/s08，7次teacher完成/7BW/7Adam，step749=1998ms第8次teacher调用的1998→2000短目标被failed_teacher_admissibility拒绝；100micro/101端点记录all_endpoints_finite=false，minimum_concentration及gate_min/max为NaN、domainfalse，clip1418100/4357300=.3254538361。传入NN状态的finite/positive/gate0–1前门过，但失败left仅存SHA ec1359de…而无全21范围/数组，不能唯一归因Ca/某分量、也非CRN本身错误证明。全部source/data/inputafter真；last.pt仅7更新、7498241B/be4c54b7、serveronly拒绝部署。未完成64/8case/独立child范围或新10评分，原失败/阈值保留、不skip/换solver/自动retry/90；额外离线future-time信息与部署无CRN边界不变，SUP9580独立。直接报告8dd89729/终态30be4e7e及PT全SHA见SOURCE_MAP。

NODE-BOUNDED-CASE-COEFFICIENT-FLOW-001最终9580实际COMPLETED0:0/18:56（12:48:36→13:07:32，程序1133.892720s，peak GPU14.584015GB），600train原GT缓存、1次logit代理solve及固定2048次C-only更新完成；only-C/frozen-selector/ownreload、逐val预测先hash再GT、source/data末门及runtime_no_CRN全true。软件passedtrue不代表精度：同全60 developmentval（020/021各30、每例502–2000全750×43573物理F64 RMS/150mV或1200nM后病例等权）V5.1406678965%/Ca5.5368120496%，both_field5pct=false；未过接纳门，不交新90，不按同配置续训，亦非新盲测/独立CPU原tensor重算认证。

该冻结模型同状态至5000的60×9=540窗全finite且V[-120,80]mV/Ca[0,.01]mM宽包络通过，首val750与3×250场归一差0/完整六态接续门通过。范围与精度必须分开：range_to5000_passed=true而criterion_accepted/full_goal_qualified=false；不称5k准确、临床正常、速度达标或Pure两支/strictB完成。last=b9608c0d…为固定2048 ownPT，仅server；原9578失败/9579软件修复与B9581失败各自保留。

训练诊断只支持有限分解：全600×2view的512node/full750 future-informed logit-U空间投影oracle，self V2.1850942%/Ca2.2603493%，LOO2.1034478/2.1965373%；代理初始化后固定首12train/512nodes的真实物理预测self3.5024256/4.1702781%、LOO4.2195883/4.7807475%。前者非预测/通用下界，后者非全图/val，不能把它们代换5.1407/5.5368或唯一归因初始化/动力学。全部CSV/纯量化JSON与原报告/终态/val/PT完整SHA见SOURCE_MAP；证据experimental，当前无达标新90或额外作业。

9580交付补记：root已仅SCP summary/cases/window_stability三CSV至现memory_physics，server交付为原archive单源软link；本轮Get-FileHash三项与SOURCE_MAP完整SHA核同，无PT/NPZ下载。交付不改变全60双5失败/5k范围通过及9581仅7更新失败的结论。

root已分别唯一提交9582（13:26:24，SUP weighted_proxy，30min4090/4CPU64G）及9583（13:27:53，B frozen_domain_probe，10min同资源），提交快照均PENDING/no-requeue。A只改weighted proxy后同2048/同60/540窗，model595/test8c未变、不重复146，同job固定toy尚无结果；B固定247a/be4c两PT、017s08/002s16两train、4时刻共16计划探针，0训练/不读原futureGT，失败probe输入拟仅server保留，非原online ec1359精确回放。两source/card/提交SHA见SOURCE_MAP；未知toy/cache/W/2048/16probe结果，旧失败不改、不自动retry/90。

9583冻结域诊断实际COMPLETED0/24s（13:27:53→13:28:17），软件/source/PT/data门全过，0BW/更新/原futureGT；两固定PT×两train共4条NN均750步finite/正5浓度/15门界，且同病例initialQ500逐值SHA相同。但16次离线2ms teacher只有11valid、0APIexception：1998ms四个均bad，另parent640的017/s08在1500ms bad。宽NN域与短map可用性必须分开，passedtrue只是诊断完整性。parent017五浓度max从500ms约13.6898/143.758/.00106144/2.15297/1.51862到1998约13473.52/1702.45/43.1532/15.5265/843654mM，partial7的002/s16在1998亦约735.466/1653.676/47.4165/3.73064/5493036.5mM；V仍宽界，不因finite/正值称物理正常。只是冻结NN visited估计Q观察，不是真q或唯一Ca/solver因果，更非原online ec1359左态精确回放/新未来精度。5份坏probe输入仅server保留，336分量CSV/源卡/NPZ指针与完整SHA见SOURCE_MAP，原9581失败不改；新Crelax仅方案准备未认定实现或成功。

NODE-BOUNDED-CASE-COEFFICIENT-FLOW-001的固定weighted-proxy9582实际COMPLETED0/15:51（13:26:24→13:42:15），同600train/512nodes/750time、1proxy+2048、toy/全部源数据与ownreload门通过；W正且无floor（.065977256–.096202097），weighted Gram cond37.16645、投影normal3.9841e−17，实际λ8.53310092e−7，原trace规则下旧λ1.10727190e−5，不能把变化唯一归因W。全60每例750N物理F64 RMS/150mV或1200nM后等权V5.1461438671%/Ca5.5298438919%，仍双5false；540窗5k宽范围true、首valchunk场差0，criterion/fullgoalfalse。停止此固定加权方向追加扫描/新90，不把范围或软件pass当准确，非新盲测/独立CPU原tensor认证。report6968405c/term e4ae4f71/val80d3b846/lastb50a9448及量化全SHA见SOURCE_MAP。

NODE-CONCENTRATION-RELAXATION-JOINT-001软件准入9584实际COMPLETED0/20s（13:53:25→45），一次5文件150执行条目含继承重复、4新方法全过；真实全43573辅助Q100/102一BW0opt，旧5b库同247a ownloader输出bitwise差0、新V精确/gates近似、共享值/6vs2+4完整Q/ownload与输入末门过。初草稿626b的sparse torch.equal与importlib.util问题在执行前静审修正，实际运行27cd源/55e3卡；没有执行626或“失败重试”。这只是软件，不是history部署/训练精度；未训练CPU PT仅server。

该新Crelax配对9585实际COMPLETED0/5:41（14:00:03→14:05:44），同parent247a两臂各640=512C-only+128full160ms，C新增640/nonC新增128/init0，累积2176是混合历史非所有参数次数。88past fullN推导的五项m=[11.2991725,138.7449307,.0003986275,2.07117737,.65403261]mM均正，实际初始化/共享V-gate30-trunk冻结/ownreload/源输入末门通过、7个CRN/RHS/defect mock全0；正target与同更新不等真q识别或唯一结构因果。四stage仅既有held8/past36/辅助Q100统计，未评未来NRMSE。独立9586于14:13:55提交部署范围（初PENDING，15min4090/4CPU64G），只同12真实P500输入、两NN各至3k/120窗，无teacher/原futureGT进入部署；尚不记录结果。原9581/83及SUP失败各自保留，实际报告/两PT/4JSON/CSV与新源卡指针见SOURCE_MAP。

9586实际COMPLETED0/1:27（14:13:55→14:15:22），同12真实0–500一次初始化，两臂各1250步完整Q至3k/共120窗全部finite/域/source/inputafter通过。新relaxation_candidate的60窗宽范围均通过，旧exponential_control范围失败，故总体range标志仍false。首020/s15新C五窗Ca max约.00104574/.00053956/.00039235/.00039228/.00039228mM，后段V约[-29.7245,-25.5625]mV，−20mV上穿首窗7321、后四窗0；只支持范围改善，不以无上穿判波是否正确，更非future10/trueq/生理稳定或速度。固定aae9候选未来90尚未评分，不追加训练；report/终态/120CSV全SHA见SOURCE_MAP，证据experimental。

9588保存统计汇总实际COMPLETED0/1s（14:31:47→48），9585四stage×7=28行/所有input及四阶段辅助域通过；只是已存统计重组，0模型/原tensor重算/teacher/BW/新未来GT。最终Crelax past300 V8.5267652%/Ca6.1108855%，all36(case×prefix)8.9482988/8.4622156%；辅助priorQ100稀疏十点9.4230657/9.8247079%、500单端点13.7815946/8.8828308%，不是连续750帧/部署P500未来NRMSE。分母150mV/.0012mM，prefix每例物理F64 RMS后等权；held8仍原native residual pooled RMS，辅助先十点RMS平方平均再根/8例均值，不混分母。root已仅交付6CSV，本机逐SHA核同server原物料，见SOURCE_MAP；未下载PT/NPZ/源。

NODE-SOFT-INTERVAL-CASE-COEFFICIENT-FLOW-001仅SUP新模型族软件准入：9589实际COMPLETED0/34s（14:39:00→34），一次5文件154执行条目含继承重复、4新方法通过；真实500锚/继承物理C/clock-U-refs、1BW0opt且仅C梯度有限非零、六状态接续/ownload/父源数据未改全过。Soft保存物理C单位、不是Bounded的logit-C或新B父；当前无GPU拟合/全60双5/新90/速度成绩，软件passed不当精度。原9582等失败保留；直接源/manifest/报告/终态全SHA见SOURCE_MAP，证据experimental。

Crelax90的9590只行政空跑：实际COMPLETED0/1s（14:42:11→12），绑定原false卡def8，stdout仅PREPARED_ONLY；0模型加载/预测/未来GT，无report，不能记90完成或科学成功/失败。原卡/作业/日志保留；root另final卡d517与输出produce_final后，9591于14:43:33首次实际90预测提交（15min4090/4CPU64G），source225906/科学协议未改。未预写冻结/精度；后继CPU卡须用produce_final的实际产物，不能借9590终态。

Crelax固定aae9的8probe仅server草稿已锁并由root/math实际静读：两train017/s08、002/s16，NN750步中left0/250/500/749独立66c/689/.02×100，共8计划/168分量行；继承原teacher域/clip/失败输入保存门，0拟合/未来GT/目标回填。绑定9584/85/86与9581失败/9583诊断，不改原物料；新未来时间合成map信息仅离线诊断，不是部署CRN/未来精度，8/8有效也不保证新64policy。source bfa3/card bda3仍false未提交，未记录实际probe结果或9591全freeze；路径见SOURCE_MAP。

9591首次实际90预测自然COMPLETED0/6:40（14:43:33→14:50:13），程序398.7554s；完整报告441 nestedchecks全部true、58source_inputs/after逐SHA与3data前后同，90 physicalF32文件/manifest全部冻结、future_truth_readfalse。首例750vs3×250场差0、完整Q bitwise；只是固定aae9预测完整性，不是未来10/真实q/速度，90已有开发暴露。9590 PREPARED_ONLY保留。9592固定8probe实际COMPLETED0/22s（14:51:04→26），两NN各750完整、8attempt8valid0exception、82checks/65输入末核全true、0BW0opt/原futureGT；168组件CSV已交付且本机SHA核同。只支持此冻结模型/两病例/四时刻的一阶离线map可用性，不保证新64政策或未来NRMSE，旧9581/83失败不改。

当前仅提交：9593 Soft固定600监督GPU（14:53:38，30min4090/4CPU64G）及9594 Crelax独立90 CPU评分（14:55:18，20min4CPU32G）；源/执行卡与原提交controller见SOURCE_MAP，未记训练/评分结果。新B64固定协议14:52已锁在读9594真值评分前，本轮不读该评分数值，不据future90选模/改门。range/teacher有效/软件pass与5%或10%精度分开，四doc短记后停。

9594原完整事件评分实际COMPLETED0/20:00（14:55:18→15:15:18，程序1198.9246818s），490checks/90caseintegrity/159源文件闭环及data末门全真，450case/15summary/67500frame完整；主场原生physicalF32升F64、每例750×43573 RMS/150mV或1200nM后等权：全90 V25.2917461356%/Ca15.9674301841%，双10false、逐例双10为0/90。physical−normalized max1.0817e−8 fraction，不支持用微小rounding解释主误差。全窗激活GT7181661/pred593132/TP184599，microF1 .04748654/recall .02570422，matched-timeMAE5.785329ms分母184599；first-nodeMAE44.504828ms分母247498，二者不可混。末1502–2000 GT1935393/pred0/TP0，F1/recall0、无匹配time为null；仅无上穿/漏检，不断言flat、永远熄灭或唯一因果。12val范围改善、8probe可用与未来10失败并存，fullgoalfalse，90开发曝光非盲测。备用field-only草稿不启用、不定稿执行；原B不重算，完整SHA见SOURCE_MAP。

SUP Soft9593实际COMPLETED0/19:04（14:53:38→15:12:42）：固定600train未来监督/C-only600更新、0proxy，完整性与540宽范围至5k通过。全60/每例750N物理F64 RMS/150mV1200nM后等权final600 V4.9079751127%/Ca4.9974495363%双5通过；baseline0为4.8861062900/4.9650521014%，所以固定last600不是min/best选择，也不宣称训练带来精度改善。物理C实际157267241/157286400标量改变、F64ΔL2=1.5270257仅数值更新证据；own44ee仅server。只是H-selector/Soft监督代理，不写成Pure两支、盲测90、任意远期准确或300ms速度完成。

9598实际COMPLETED0/2:18（15:27:30→15:29:48，程序137.2504s），固定44ee非baseline0，90物理F32预测全冻/不读futureGT；351nestedchecks、54来源前后、3datasetstat/90manifest/norm一致，首750vs3×250归一场差1.2716e−8、六态在原门内。9600独立SUP field5 CPU于15:37:58仅已提交（20min4CPU32G），源782d/执行卡4075；450case/20summary(all90+3batch)/67500frame口径，事件/front/活动分层明确不评估，无结果预写。其许可不来自B备用，B原9594不重算；仪器化137s也非热推理速度认证。

Crelax9596实际COMPLETED0/89s（15:04:07→15:05:36）：新64teacher/64BW/64更新、8train完整NN、无原futureGT，离线合成future-time信息已声明；initializer新0、C/nonC各新64、parent2176/mixed2240。独立clean NN同12真实P500→3k/60窗宽范围通过，但首020/s15后四窗V约+8.44至+11.85mV、0上穿，不能当波形改善。9597在解析L85缺括号FAILED1/1s，0测量/数据，旧源/卡/日志保留；9599仅12行补括号适配、同PT01e的0更新复测COMPLETED0/39s（15:29:25→15:30:04），非新模型方法。原≤500同36case-prefix物理等权V22.9800654%/Ca96.4148022%，相对parent9585的8.948299/8.462216%严重退化；held8 native归一RMS .02001885/.08863270，域/36past/80priorrefs及全部末核真，0teacher/BW/opt。仅据过去退化拒新64、不扩90/扫LR；没有评child未来10，不能写成新未来失败或唯一物理因果。7份量化实际交付与完整pins见SOURCE_MAP，无PT/NPZ下载。

9600独立SUP主场评分实际COMPLETED0/3:58（15:37:58→15:41:56，程序236.33748s），486flatchecks无false、90caseintegrity/180truthrequests/159source绑定与source-file/data末核真；450case/20summary/67500frame齐。固定9593 final600 own44ee、9598先冻全90后评分，raw physicalF32升F64减rawGT、各例750×43573 RMS/150mV或.0012mM后等权90：V4.6584436356%/Ca4.6375211801%，主窗502–2000双5通过，逐例双5仅50/90。1002–2000 V5.0903112%/Ca4.9581886%、1502–2000 V5.6722275%/Ca5.1448691%，不外推每窗/每例/逐点通过。事件/front/GT活动分层均unassessed，无F1/43-47或原规范化rounding指标伪值。只支持该SUP Soft/H-selector代理已注册主场项；训练past prototype/500ref/selector缓存与历史projection/source血缘GAP保留，不能写完全无查表、Pure两支/noH/KD/strictB完成或新盲测。2000以后准确、临床/trueq/速度仍未由本项认证，证据experimental、非独立模型重放。

root本次4份9600量化及9599的past36/reference80两CSV已交付existing memory_physics，本机OS逐SHA核同server原文件，server单源软link；无PT/NPZ/源码/日志下载。9601仅记录15:44:34提交与root在15:48:23的63/90、504timings进度快照，未在本条读最终速度/资格；不能以9600/9598整job耗时替代独立路径benchmark。原B9594与新64过去退化拒绝均不改，完整pins见SOURCE_MAP，四doc短记后停。

9601热完整251history→750帧测速实际COMPLETED0/5:34（15:44:34→15:50:08，程序332.6039s），all90/720timings/990次fresh initial_state与750 rollout；243checks/51source前后/3dataset bytes-mtime-SHA/模型SHA全过，0BW0opt/futureGT、无CRN导入。每case canonical物理输出SHA及输入past SHA与9598全部90逐项一致，所有timed输出finite/独立拥有/equal门通过，故可与同冻结输出的9600主场4.658444/4.637521%联合描述，但不新增精度、长期或外部认证。硬件RTX4090、Torch2.11.0+cu130/CUDA13、NumPy2.4.2、4threads/highest/TF32off/deterministic，basis/C为F32且link_tau仍F64。

两条路径须分开：GPU规范化251输入已驻GPU，计fresh编码+750物理场+ownedGPUclone，450call mean179.099431/P95179.750215/max180.319558ms，450/450≤300；CPU rawRAM输入计CPU Scaler归一化/H2D/fresh编码+750/D2H/独立CPUcopy，270call mean389.973409/P95400.532584/max423.465551ms，0/270≤300。每case3次warm共270另计，90raw历史约7.8745GB先驻RAM；disk/PTload/warm/check-hash不在计时。GPU179ms不能冒充CPU完整接口300ms通过，也不把332s作业耗时当单次推理。原参数/网络/F64tau未改；新host_io仅准备(pinned buffers+GPU原FP32归一化须严格bitwise)，无新job/效果、原9601不改不重试。CSV OS完整SHA见SOURCE_MAP，证据experimental。

9629固定SUP Soft/H-selector/no-g own44ee事件补评实际COMPLETED0/13:04（17:04:13→17:17:17，程序783.215589s）：只读9598已冻结90预测，无模型运行、CRN、训练或重新选模。494checks、90case全部nestedchecks、161source/PT/预测文件末SHA及3dataset末stat全真；450唯一病例窗/900个场NRMSE fraction与9600最大差0（不是900病例），450case/15summary/67500frame齐，per-frame文件SHA也等于9600。主口径仍为每例750×43573物理F64 RMS/150mV或.0012mM后病例等权：V4.6584436356%/Ca4.6375211801%，仅50/90逐例双5，未改变原9600结论。

原五窗、2ms、−20mV上/下穿和逐节点20ms有序一对一匹配不变。502–2000激活GT7181661/pred4645030/TP3144242，micro F1 .5317196501、recall .4378154302、precision .6769045625；matched-event MAE10.345187ms分母3144242，first-node MAE136.687910ms分母2334493（双方均出现首次上穿的节点，可相差>20ms），不可混用。末1502–2000 GT1935393/pred1389388/TP830372、F1 .4995047794/recall .4290456770；GT末窗有上穿43例中3例零预测、4例零匹配，无GT上穿47例中4例共48927虚报，GT空分母recall/时间为None。43/47不是波永久熄灭分组；这些结果表明仍有漏检/误报，不证明生理传播、真实q、任意远期准确或完整目标达成。事件/front/活动分层由本次补齐，未新增事件成功硬门。证据experimental、固定已开发曝光90，源码/执行卡/报告/终态及四量化完整SHA见SOURCE_MAP的9629条；原模型/预测/9600与B结果不改。

9632六例固定展示实际COMPLETED0/1:48（17:28:43→17:30:31，程序106.913495s），198checks、74源/PT/六预测/data末核全真，模型/PTload/BW/optimizer为0；两pass每例使用同9598预测与GT，六例三点[4610,16113,31927]事前固定。全750 NRMSE对9600最大fraction差4.25354e−15，36个600/800/1000快照最大差1.33504e−14，18PNG+6条1001行trace+36snapshot/36point/12full及quant共28文件齐。root目视b022_s00 V/Ca与b023_s13 traces无版式/标注问题；波前变钝/振荡仍是模型误差，六例不替代全90事件或长期准确。服务器唯一交付NeuralODE/results/plots/soft_interval，batch_*目录改交付名b*，原stage软链维持report路径；本机28文件SHA逐个等原stage，临时预览已删、无本机archive图片副本。9629只新增3量化交付memory_physics/soft_interval_9629_test90_events_{summary,cases,quantitative}，SHA核同，未重复下载原f6 perframe；无NPZ/PT/renderer复制。直接报告/终态/映射和交付SHA清单见SOURCE_MAP。

普通CPU Tensor候选：9633仅Slurm AST解析47行adapter、25行host及DELTA/NEW_WARM成功；不运行模型/数据/pinned输出或测速。9634于17:38:29实际提交单4090/4CPU64G/10min，快照PENDING/Priority，0实际模型调用/时延/pinned结果；源2dd87/独有host9da不变，旧S39/cbce与模型44ee/F64tau未改。候选返回同步完成的普通owned pinned CPU Tensor，与旧NumPy-own-array接口分别记录；首例3warm/990fresh/720timings和实际pinned所有权门仍待GPU核实。原GPU179ms/CPU390ms/host623ms保留，不能把9630语义或9633语法成功写成300ms资格。9625同样仅Priority等待；本轮未改作业、自动重试或新增精度结论，experimental。

9625 strictB/noH学习Q21的过去窗配对实际COMPLETED0/8:13（2026-11-09 00:56:30→01:04:43，491.679876s），两臂同aae9起点、同8train×100/200/300前缀×4轮各96实际更新；map LR1e−4，joint仅额外观测编码器/GRU/q初始头LR1e−5，固定last96无选best。504checks、83输入末SHA、data末stat、ownreload及未用历史模块冻结全真；44次fields全0:251，7个CRN/物理teacher接口调用全0，无新teacher/futureGT。原12val×3前缀≤500、物理F64 RMS/150mV/.0012mM后病例前缀等权：父V8.9482988358/Ca8.4622156348%，map-only8.4519864478/5.9700689912%，joint7.8272512802/5.1719665618%；三个stage域真，注册的joint双场均值优于父和control门true，不是每例/每前缀更好或未来10通过。first joint100→500自主200步Lobs单独=.010018754563779427；obsencoder/GRU/qhead各4参数张量、None0/全finite，梯度范数分别.08287901721/.02710222136/.03480698367，qaux未用于此梯度门。P21 q辅助仍为train52先验/currentmap过去标签，不是真q；80个Q100辅助点/阶段不等于部署初态证据，未评future500+或自动90。仅过去发展性支持、experimental；完整新PT/after/source卡pins见SOURCE_MAP，SUP44ee主线不混入。

9634 ordinary CPU Tensor真实FAILED1/2s（11-09 01:04:43→45），report error/passedfalse/0.958013s：DELTA在main后部引入`import gc,weakref,importlib.util`使importlib成为局部名，原main前置import_module先使用而触发UnboundLocalError。0fields/0initial_state/0rollout/0timings，尚未触及真实pinned/模型/速度门；先前静审和9633 AST未捕获此作用域错误，不将其当性能失败或GPU准入通过。原source2dd87/host9da/card9196及失败report/终态/日志完整保留，未改默认API/自动重试；原GPU179ms、CPU390ms、host623ms不变。源与物料完整SHA见SOURCE_MAP，四doc只记事实不升级认证。

9681实际COMPLETED0/1s，完整装配TEXT编译/符号表22门真：旧9634 localimportlib负控检出，新global绑定与独立util alias正确，main未执行/无框架导入或PT数据读取，旧失败保留。9682随后实际COMPLETED0/5:34（11-09 10:35:47→10:41:21，331.606238s），539checks、90例/720timings/990次fresh251编码+750场、69源/PT/model/data末核全真；全90原始输入/预测Cbytes逐例与9598/9601/9602相同，0futureGT/BW/opt/CRN。真实ordinary pinned CPU Tensor[1,750,43573,2]F32物理mV/mM/无grad/非inference/私有输出，首例A/B的view保活、双向写隔离及释放owner通过，270次CPU返回逐例finite/owned/equal门真。RTX4090/4threads/TF32off/link_tauF64：GPU450 mean179.468549/P95180.121194/max182.663736ms；CPU rawRAM→同步owned普通pinned Tensor270 mean197.210618/P95199.736780/max202.494248ms，全部测次≤300。CPU计时含pin输入copy/H2D/严格同字节GPU归一化/freshencoder+750/D2H及sync，排disk/PTload/warm/check；没有第二CPU深拷贝，NumPy视图OWNDATA=false。仅支持该硬件/窗口/新Tensor接口的已注册热时延项，旧NumPy自有数组390/623ms分列保留，不把全部收益唯一归因copy或宣称冷启动、任意硬件/长期准确/完整目标完成；可与同冻结输出9600/9629联合描述，原事件限制不变。三CSV实际交付现memory_physics，本机OS逐SHA核同server原文件。

9683纯stdlib完整范围构建实际COMPLETED0/1s，19门真、无main/Torch/PT/数据，TEXT SHA与随后GPU一致。9684固定B joint96/own87c实际COMPLETED0/51s（10:48:01→52，49.278467s），83checks/56输入末hash/data末stat真，1次ownPT/12次fields0:251且只u/ca、0futureGT/BW/opt/noPhysics或训练入口导入。12例各1250步至3000ms、60窗finite/域/宽界全过；12个native500 exact，raw500逆转换微差单列，首同Q500克隆full750与3×250/6×125 completeQ exact、物理场规范差0，Q500不变。仅达到固定87c全90生产前的范围/接续前置；首020/s15后四窗预测−20mV上穿0，末窗V约−78.80..−78.31mV，不能据范围通过声称波持续、未来10或trueq。后继只准备固定权重全90先冻结再独立评分材料，未提交/未预报精度；新SUP热接口证据不与B血缘混写，均experimental。完整报告/终态/源卡和量化SHA见SOURCE_MAP新增条。

9685 producer纯stdlib完整构建实际COMPLETED0/1s（11-09 11:22:15→16），23checks/source末核真；仅剔顶层auth与末exec，完整TEXT编译/物理steps闭包/META在ownload后DATA前/固定90/physicalQ0,18导出和冻结合同通过，main/Torch/PT/data均未执行，非预测或精度结果。root于11:24:56实际提交9686，固定9625 joint96 own87c/原权重与模型、单4090/4CPU64G/10min；输出E/produce，计划022–024全90仅0:251一次初始化、750物理F32预测全部冻结并通过末核/COMPLETED0后才另独立B10评分。此条只记提交，不预写90完成/精度/事件或自动评分；未来标签开发曝光与q先验限制不变，experimental。CPU/GPU源卡及9685报告/终态完整pins见SOURCE_MAP，旧失败/旧B与SUP结果未改。

9686固定B joint96 own87c生产实际COMPLETED0/5:23（11-09 11:24:56→11:30:19），97顶层/442递归bool检查全真、59source/PT/data末核与模型前后同，90物理F32预测全冻、futureGTfalse；首例750与3×250完整Q exact/场差0。9687独立CPU评分实际COMPLETED0/11:04（11:34:18→11:45:22，662.546433s），495checks/90caseintegrity/161来源绑定与末SHA、dataset末stat全真，450case/15summary/67500frame齐。每例750×43573物理F64 RMS/150mV或.0012mM后等权90：V18.3760573723%/Ca15.0774106691%，双10false、逐例双10为0/90；1002–2000为17.1445773223/15.7972140167%，1502–2000为17.2419921583/14.7569777124%。physical−normalized max1.4556e−8 fraction，不用rounding解释主失败。旧aae9/9594的25.2917461356/15.9674301841%另列保留；新过去36改善/12例3k范围pass并不保证未来10。模型/测试数据已开发曝光、固定last96，不是新盲测或本次评分再选模；完整性passed不当科学门通过，experimental/partial-result、full_goalfalse。

原−20mV/2ms网格/20ms逐node一对一事件口径：全750激活GT7181661/pred1868016/TP221634、漏6960027/虚1646382，microF1 .0489816377、recall .0308611058；matched-time4.280516527ms分母221634，first-node467.258316438ms分母720140，两者不混。末1502–2000 GT1935393/pred539942/TP8192、F1 .006618902088/recall .004232732060；GT末窗活跃43中35零预测/37零匹配，无GT上穿47中10例共317494虚报，空GT recall/匹配时间None。末active43场均值27.2182991/22.4550340%，quiet47为8.1147326/7.7140752%；43/47只按GT上穿分组，不断言永久熄灭/flat或唯一因果。冻结dbb源码L273 memory_mode=none，L304–309只用GRU历史特征估计Q500，L335–346及466–484跨步仅携带Q21、无额外h/H；step内部hidden是临时前馈特征，并非跨步隐态。此为代码事实，不能由本次负结果认定缺h/H造成误差；q19仍估计态、在线无CRN。完整源/卡/报告/终态和四量化SHA见SOURCE_MAP；root四quant交付原memory_physics，本机逐SHA核同，无PT/NPZ下载，未追加训练或改旧结果。

### NODE-DIRECT-TEACHER-STATEFUL-KD-001 — 纠正为微调Pure ODE到无PCA可续学生

2026-11-09，internal / experimental。研究者再次明确只做各自微调Pure ODE→不含PCA的可续神经学生；先前SUP SoftInterval/POD＋病例系数流是擅自引入的独立GT代理，其双5和197ms只属于历史对照。复用已有StatefulStudent，不新增模型类或test文件。监督学生只读取train0:251，冻结对应教师从同一历史产生完整750帧V/Ca目标，学生全窗自主滚动、不补后续真值；h/H在学生状态中推进，但本轮没有教师隐态转移蒸馏，不能称完整状态KD。新默认teacher模式保留显式legacy兼容；学生训练不读取train未来GT，不改变教师原监督血缘。

254唯一运行根T=`/data1/mhl/PDE 心脏代码2/archive/方法研究/自由窗口蒸馏/全窗状态学生/direct_teacher_distillation`。H教师d17208abbbe89444788c2466926525c0c84a9a1f3b1daa9df1929ef2ae64ad81，无H56bbf1831e77220847581cfd24bf0fee0713c5e96cd463becec3741ea98134f4，实际路径见服务器文件索引和旧A42；均实核SHA不变。只冻结两个改动entry，models/configs/tests直接链接已有冻结依赖，不复制project。train0024c953928b5ed7f962e8d5c11e53a07786d40841e6cd9f5f5bee7cf32fcde4、forecastc65b34ddf520a0fcf522740c259fec722b8b64a17907fa0a9040ef75504c4762；模型仍原3b4a1e86…，manifest501419cc3da5affc22945857592aab9e51250dda80e02d6d48925768f393a745。独立静审训练/CLI/量化源无阻断。

9692 CPU因测试命名空间导入旧finetune_horizon函数而109项中2项报错；未改正式模型，定点预载正确冻结模块后9694 COMPLETED0/14s，109既有测试和两个新CLI help通过，实际模块SHA对应。报告de153083c731638c69bbc66a3c6462355086ebca86ed05986778a1984d2dd56b、终态effe7a422fc1c6fe5aff1e1399d933d5eb8d270fd4887a82dd9330fea19975c3；首次失败材料不覆盖。

9696/H、9697/noH各16更新/4个互异train病例004/s29、001/s06、012/s24、017/s19，全部end2000；相同2val021/s4、s9，不运行新test90。固定encoder、lr5e-5、seed20261109，teacher目标CPU LRU≤4，4miss/12hit/峰值1395730336B，只生成V/Ca字段。每支4090×1/4CPU64G/15min，实际COMPLETED0/5:58与4:12，保存/加载状态一致、teacher冻结无grad/文件不变、观测读取范围与缓存门均true。只代表此小试，不推断充分训练或600例结果。

每窗250帧，首帧502/1002/1502；沿用原Pure long_horizon.window_metrics：normalized场差转F64后全节点/时间RMS，按病例等权，不平均frame NRMSE。名义量程150mV/0.0012mM，实际F32 Scaler scale另列量化JSON；不是重新从raw物理数组独立评分。下表为2val平均，单位%，GT准确性与teacher保真度分开：

| 分支 | 窗口ms | GT V/Ca | teacher V/Ca |
|---|---|---|---|
| H | 500–1000 | 18.787668 / 20.440509 | 18.543598 / 19.323832 |
| H | 1000–1500 | 22.966166 / 21.948743 | 20.852013 / 17.619224 |
| H | 1500–2000 | 24.996286 / 21.047926 | 17.955779 / 20.412549 |
| noH | 500–1000 | 16.165412 / 18.282222 | 16.089195 / 17.446131 |
| noH | 1000–1500 | 20.734384 / 23.437656 | 18.147513 / 20.109677 |
| noH | 1500–2000 | 21.619893 / 22.082205 | 16.757414 / 16.936154 |

精度仍失败，不能把训练入口正确或下降的部分误差当蒸馏成功。H report4ce72cd9123ba8d9a7d9cba5d64ba241334dfbf8283b2e006779b147e9ddcdff，last.pt60d0c4e94c2264c0ce95b48f3a58115de5abb33826296622532a809f6d5f51a2（8078657B）；noH reporta68091c49f4a10f60aa48d2b94858ca6c8357077710db733dd50bcfe6d157c0d，last.pt424f124aa3cc5035a5c39062eb97e550e1a6d0d0bb29595ff8ae7a0ba57a4e6c（7517201B）。checkpoint只在服务器，索引已更新。

9698 CPU1/1G/1min纯摘已存指标，实际COMPLETED0：6summary/12case，原始metric不重算。唯一量化沿用本机NeuralODE/results/long_horizon/free_window_methods_20261103/stateful_direct_kd_{summary.csv,cases.csv,metrics.json}；与T/{summary.csv,case_metrics.csv,quantitative.json}同SHA b9e825a766bb409d66f4bf2be9b2c26ce40abedeaebf665956cbe66c11d6bd3f /1207115d2fb4c36d9acad3a9dfd83d1d56b408bd0221547254cee8aad5702b81 /e64c99473351bedb6123e99fc2ececff5f3967130c770a92c3ea457d1037bb61。源码、报告、log、NPZ与PT不下载本机。

9699独立GPU部署核查COMPLETED0，源847f70efd5aee04045f36cac3b9e9a5f6a834542ef58044e17dc796c2a909b04，报告f7ea84db576fac5932ff8081bc751bd2c6c13e9df7c4724f5a8974df32f15d91、终态e64f18d798c5bf7030d62292989d3519f07cdf756a5aa37ac440ad2366db9d3e。29门true：两支只加载自己PT、只读同val021/s4的0:251，捕获一次真实初态；4×500ms分块至2500与同初态200宏步连续预测的1000帧和完整packed末态逐值相同，最大差0。新CLI真实导出750帧/全43573节点，无未来GT和teacher权重输入。接口可续成立不代表远期准确：2002–2500 Ca分别最低−.00114646/−.000348128mM，V分别约−177.87..259.26/−386.43..153.45mV，不能称生理稳定；未有>2k真值评分。

同例RTX4090/4线程，CLI完整251帧编码+750帧双场、3次热推理：H GPU .656–.676s、normalized CPU输入至CPU独立输出.898–.932s；noH GPU约.355s、CPU .572–.594s。CPU时间还排除了归一化、模型加载、磁盘和导出，依然不达约300ms。不是全90性能认证，也不能借用POD的197ms。后续仅在此Pure教师→同一可续神经学生链上改进教师状态转移蒸馏与自主误差，不另起低秩代理；当前accuracy/speed/open-horizon-stability均未解决。
补充收尾：9700 CPU纯摘9699软件/速度已有量化并对最小改动的forecast_student.sbatch作bash -n，COMPLETED0/1s；wrapper SHA1d85ffdcfa2f633fdd168faf5bbe897a78c3edb516f48d20a56c3ef94837bc0f，删除整套models/configs/scripts复制，直接调用CODE_ROOT现有entry。源c23f10d4…/实际准入runtime_quantification/admission.sha256与日志只服务器。唯一新增本机纯量化stateful_direct_kd_runtime.json，SHA db934af74049e4f0ef55cb487f8d02e830227f4a641aff88346898ab6971ca04，与T/runtime_quantitative.json逐SHA相同；四量化在服务器展示目录只是T单一产物的符号链接。所有新作业自然结束，旧队列未改；无新精度承诺或后续训练提交。

### FULL750-PURE-STATEFUL-001 — 研究者纠正后的完整750例四路流水线（运行中）

2026-11-09，provided-source / internal，experimental，尚无新精度结果。研究者明确固定600train/60val/90test，带H/无H分别监督、无监督；主验收改为1502–2000ms250帧各场病例等权NRMSE：监督≤7%、无监督≤10%，替代旧监督整窗5%主门。固定分母V150mV/Ca1200nM，三窗并列，不将127例V1、4例16步或其他小试当全量完成。保留全部历史负结果及旧test开发暴露。

实际修改既有train_stateful_student.py加入--full-experiment，复用PureGraphODE及原StatefulStudent，不新增模型类、测试文件、PCA/POD或检索器。每支教师3轮、学生10轮，每轮遍历全部600且保存完整计划/实际完成名单，每轮全60验证。监督从对应d172/56bb教师微调，train未来GT合法；学生用GT＋冻结教师全750帧V/Ca及500ms边界h/H蒸馏。无监督仅复用架构和几何buffer，不载未来监督参数：0–500观测重建、声明的train52初始态字典及离线CRN/JVP残差，教师首轮过去预热后两轮未来物理约束，全60仅102–500ms评分选模；学生对应其自有教师＋过去重建，未来GT不进训练或选模。q19读出仅离线辅助，部署纯NN的V/Ca/h/H持续推进，无CRN/19态求解。

训练全部结束、两个选中模型冻结后分别评分train600/val60/test90；long_horizon.evaluate新增可选physical_scoring，以实际物理F32预测和rawGT的F64差/固定量程核三窗，不改旧默认。另有2500ms完整状态分块/连续一致性与范围记录；>2000ms无可信真值不预称准确。预注册全90的raw CPU251帧→归一化/H2D/新编码/750双场/D2H/物理解码/独立CPU拷贝，1warm+3timed，排除磁盘/PTload；尚未产生时延。

254唯一运行根R=/data1/mhl/PDE 心脏代码2/archive/方法研究/自由窗口蒸馏/全窗状态学生/full750_20261109。仅保存两个改动源，models/configs/tests等其余依赖符号链接旧冻结版本，不复制project或下载PT。entry SHA b1ae8c50f1a5d17d62d4f752b8197355c951b8743cdaaf5130571914ef27ecf6；long_horizon SHA22afd555740ce0e3519b007873ab612f52d79bb17d761399c96dd0daeca57714。registration.json SHA24152b7863ab24d1a441ac04c0fe17468871d4e17869983a240f0861cfdee787；full750.sbatch SHAe469454313f3206677c14b60f6e918e8c9de145fa87b3dcab4199fc646c54c2f；source/dependency/physics SHA清单均在R。

9702 CPU软件计算通过后报告相对路径写错退出1，原脚本/日志保留；9703仅修报告路径后26既有测试＋13检查通过；9704完整109既有测试＋13检查通过，真实600/60/90、集合互斥/末病例、两支前后向、物理JVP梯度与2500ms完整状态接续均true，admission/report.json SHAb652568435a187384620df9c28474576be27a4e9af860c55175d45d4e1e7f6bd。这是软件/覆盖检查，不是正式模型精度。

用户本轮完整实验授权下提交数组9705_[0–3%4]，索引0监督H、1监督noH、2无监督H、3无监督noH；每支单RTX5090/4CPU64G/72h上限，afterok9704，最多并行4。17:51实查0/1/2 RUNNING，3 PENDING/Resources，无监督H已完成真实2/600更新；尚无完整epoch/val/test或新NRMSE，不承诺预算必达门。未取消/改动其他队列、未Git提交。下步先核四支完整训练/验证/测试覆盖与直接结果，按末窗7%/10%门判断，不能拿作业完成或低loss代替验收。

### DISPRO-FUNCTIONAL-KD-001 — 冻结老师功能loss已实现，全量成对对照等待依赖

2026-11-09，研究者明确授权“可不可以试试这个”；等级experimental仅支持软件/梯度实现，不支持精度收益。修改既有train_stateful_student.py（SHA50fade9765a2e93e87d9dada83bd6f3275f6bacf3bf902969705037af32930d1），复用Pure.advance检查学生1000/1500ms完整态h/H的10/50/100ms响应；可见场固定同刻teacher值，目标仅teacher自主轨迹，不回写真实学生。教师参数冻结而输入梯度保留，无新增部署模块/CRN求解。

9792 CPU109既有测试＋23核查过；9793 GPU原“滚动图总可见态梯度=0”检查错误，报告failed留证。真实晚态依赖早态可见场，应保留链式梯度；9795仅将直接输入隔离改用独立叶子态，真实43573节点×750帧两支26核查全过。老师及学生权重/双方状态不变，0optimizer更新，4090约9.059/8.377GB峰值；不记为全量训练、strictB结果或推理速度。完整原始报告SHA/调用输入、数值差分与失败解释唯一指向graph工作台notes/20261106_memory_physics_long_horizon.md §18及SOURCE_MAP。

9796_[0–7%4]正式成对A/B已提交，afterok9705:9795，当前PENDING/Dependency；0–3baseline、4–7functional，组内监督H/noH/无监督H/noH，学生λ0/.1。各复用对应9705最终冻结teacher、不重训；同显式seed/模型/逐病例随机计划，每轮600、10轮、每轮全60、冻后全750学生物理F64评分。原9705未显式重设学生初始化，所以新配对baseline不能伪称原9705学生；须核两臂初态logical SHA相同。无监督禁止监督teacher血缘/未来GT训练选模，三窗与末窗双场监督≤7%/无监督≤10%不变。每项单5090/4CPU64G72h，最多4并行，原9705及其源不改。9797依赖9796全成功后核完整性并汇总既有指标，非独立预测重放；暂无新NRMSE或速度，不预写通过主门。

## TRAJECTORY-STUDENT-FULL600-001 — 原版V1完整数据实验的实现与提交（2026-11-10）

等级experimental，当前只支持code维度的软件准入，prediction/performance尚未评估。研究者明确授权原版TrajectoryStudent完整600/60/90对照；源与协议见SOURCE_MAP同ID及服务器固定轨迹学生/full600_20261110/registration.json。9969 CPU实际112项测试通过，新入口AST可解析、原V1类AST逐值相同、600真值缓存与128既有教师缓存覆盖、d172与旧f64fa学生恢复/SHA核查全过，0 optimizer更新。9967错误测试路径误发现外部tests失败不删，修复的是核查路径，不是改模型迎合测试。9968全流水线在19:16 PENDING Priority，GPU教师一致性、真实学生梯度/重载准入和正式训练尚未执行；不预判14/64轮训练成绩或速度，不将固定2000ms输出说成自主续推。

## ABLATION-CONTROL-001 / V1-TARGET-AUDIT-001（2026-11-10）

等级：proof-draft/experimental/conjecture，分别对应辅助算子推导、源码/作业观察和受控教师提案，均非独立认证。用户已确认正常传播后在t_a瞬时消融；主候选显式Q_M＋学习反应/完整h/H，旧Pure总RHS不能重复叠扩散，细图切边之外要审H粗图/池化的信息捷径。非消融训练结果，未使用test选方法。

完整正文与原文阅读边界唯一指向graph-geometry-research-workspace-main/projects/cardiac-diffusion-design/notes/20261110_instantaneous_ablation.md。直接源、生成器完整SHA及254运行路径见SOURCE_MAP同ID；9985/9988亲和异常留证，9989原生导入重新计时，9986全600GT/现128teacher目标诊断运行中。完整计时、全600数值和新消融AI精度均尚未成立。未更改既有正式权重/作业，未新增750消融数据生成或训练。
### ABLATION-H-ISOLATION-001（2026-11-10，experimental）

9992在旧d172教师单训练例证实细图断开后仍有微小H依赖；9994用区域细分并继承H，使空控制RHS/节点H差0、固定mask四个代数步跨侧V/Ca/H依赖0，学习参数未变。具体数量、1/.1mV扰动、同H关闭反馈控制、FP16→CPU float64限制与所有源/report SHA见SOURCE_MAP同ID及graph工作台11/10消融note§8。此为架构功能原型，不是消融预测准确性、另训无H性能或原40%误差归因。全局最大度归一化的控制局部性、GPU事件成本、CRN配对参考及长期/全量验证仍GAP；未修改正式源码/权重/作业。9993配置键缺失失败原存，9994明确使用已冻源默认12并实测空控制一致性，不隐瞒失败。
### 2026-11-10 控制局部性与原CRN完整成本

ABLATION-H-CONTROL-001：10002单训练例/CPU float64，右侧改变粗图归一化尺度225→219.5，左H导数出现3.83556e−5/ms差，固定参考225后0，空控制RHS0；仅结构检查，非消融准确性/长期或速度。ABLATION-CRN-COST-001：9989完整0–2000ms、43573节点×21变量/100000步V/Ca采样有限，原函数3830.38s、计时段含已存初态读取/图/JIT合计4023.75s；32CPU申请/32线程、非750均值、不含原初态模板构造或写盘。等级experimental；所有完整SHA/范围见cardiac-workspace/projects/cardiac-ep/SOURCE_MAP.md对应条及graph消融note§9–11。10031已核新流式诊断一例12行NRMSE/激活计数与原window_metrics一致（最大百分数差6.95e−12），10034/10035全600仍待完成；不据此写新科学精度或完整训练达标。
### V1-TARGET-AUDIT-001最终量化（experimental，2026-11-10）

10035/10060全600GT未来轨迹投影末窗V/Ca .676689/.313906%；三窗全值已交付，非预测。teacher已有128例同病例配对：GT投影F1 .967355、teacher投影靶 .002128、二者等权中心 .110091；均值靶虽末窗5.245783/4.616937%仍严重改变事件数量/时间。自由系数二次项中心的解释不证明整网络最优解/唯一失败原因；老师列是投影靶，原老师与投影需分开诊断。10006原评分与10035流式全4368行一致性max差8.50e−12百分数、事件计数全同；仅内部一致性复算，不升级agent-verified。全源/report/CSV SHA、65/63事件分层、量程/帧界、未来GT oracle限制与唯一4CSV交付见cardiac-workspace/projects/cardiac-ep/SOURCE_MAP.md同ID及graph消融note§13。9968原V1学习实验仍排队，无新test预测达标。
### 2026-11-18 A53 理想闭环长窗调试（experimental）

带 H 无适配器，训练病例 batch_000/s00 与独立验证病例 batch_020/s00，700 ms 干预，预测全程仅从真实 0–500 ms 初始化。五参数校准使两例的末窗 V/Ca 均下降，终帧原例 20.60/19.29%、独立例 17.29/12.43%，未过严格双10%。两个参考的末窗环外重复上穿节点分别 13164、13077，原模型均为0。三个窗口、单帧、正常组织全60val、选模规则、源码和254直接证据见 SOURCE_MAP.md 的“A53 闭环 2000 ms”记录。

2026-11-19 补充。作业13421/13430直接使用原训练病例闭环长窗作监督，13422/13431冻结后在两例重算。最终三窗及2000 ms见 SOURCE_MAP.md 13430条。两例末窗均值均改善，单帧训练11.70/13.23%、独立16.05/16.70%，与正式门槛和当前双10%目标仍有差距；独立例终帧优于续训的是阶段一13.89/13.36%。仅单例训练加一例验证，当前证据等级 experimental。

2026-11-19 追加监督实验（experimental）。完整650步伴随训练13440/13443使脉冲传播模型在原闭环训练例与独立监测例的末窗和终帧两场均改善，仍未双10。13489终帧专项冻结权重单帧原例10.002722/10.121119%、独立14.669324/10.793930%。全600正常组织末层波前拟合在独立闭环的单帧8.2574/4.8163%，同例末窗25.0344/15.8881%，原例单帧14.2437/14.4309%。完整三窗、跨病例泛化边界、激活诊断和权重见 SOURCE_MAP.md “A53 晚段波前与全量正常组织迁移”。均按固定量程及相同存活域，未验收干预全90。

2026-11-19 闭环终帧训练13501/正式冻结后评分13505。带H、无适配器，事件权重36dfad51…只用batch000/s00闭环训练。原例2000 ms 9.991319/9.983967%首次实测双过，独立batch020/s00 14.366632/10.233786%。两例1502–2000 ms分别12.551593/12.342751%及16.079537/12.835090%，该窗双过1/250与0/250帧，真值再次上穿的环外节点仍均未预测到再次上穿。三窗、分母、证据和模型见SOURCE_MAP。

13532/13533/13534/13537。A53闭环带H、无适配器，700 ms事件后部署23c22f1a…。原训练例末窗11.9261/11.9456%，终帧9.942971/9.996544%；同一权重的独立监测例末窗16.3340/13.0841%，终帧14.948109/11.271528%。原例0.5 ms重放亦双过，Ca为9.999373%。两例末窗仅1/250、0/250帧同时过线；跨病例精度与全90闭环均待验证。三窗基线、资格口径、量程、权重及运行材料见SOURCE_MAP的“A53 终帧独立优化与配对干预”。

11/19 A53。13540–43、13687、13702表明，在700 ms闭环后的细图保留残存邻居总权重，原训练例终帧9.86486/9.84463%，独立监测例15.01542/11.15154%。13721 单独调整H三组时间常数时，按训练例末窗及严格终帧门保留原值。另一路600例正常组织短段迁移在独立闭环终帧退到23.78372/17.87133%（13619）。全748新增同条件参考已获授权，13614_0未通过始末源码哈希；冻结源并补算，首批8个其他病例已于13:57前通过原门。13711预注册仅从6个新增干预训练例取长段梯度、另6个开发训练例冻结后测量。正式六候选的全600/60/90链独立保留。各三窗、量程与证据见SOURCE_MAP的“A53 闭环末窗监督与新病例”。

11/19 A53闭环13712–13805。同批训练开发中，1a323e仅s01–06训练选步；s13–18无调参。相对d172，末窗15.832/12.347→12.379/11.559%，2000 ms 19.046/17.123→12.477/13.463%，双过0/6→2/6；前两窗两场误差均升。较直接父72bcd上穿F1从0.1173至0.0783，真重复52531节点、预测1。原三窗/新图/冻结模型及逐例证据见SOURCE_MAP（13805）。14:50新增真值25 train/4 val/4 test已发布，13764已完成20/600个同中心梯度，含6个同签名复用。全60选模和90test未完成。

11/19 A53，13840–13845。相同网格、不同初值的第二个完整训练开发批（30例），冻结1a323e较原d172三窗V/Ca为4.234/4.017→4.481/5.104、10.269/9.968→10.956/11.089、16.417/12.425→14.548/13.469%；严格2000ms由18.676/16.668→12.714/14.278%，双过0→8/30；环外真重复上穿184093，预测27→1。13924确认750个全态初值不同，坐标相同。证据R/batch001_transfer/paired30.json（13e6d0cf）及SOURCE_MAP。仅代表跨闭环训练批开发检验。
