# Research Workspace 研究工作区

[English](README.md) · **简体中文**

Research Workspace 是一个基于 Codex 的自主研究框架。研究者定义研究问题、评价标准和执行边界。Codex 根据每轮获得的证据，自主选择并运行下一项实验，评估其结果，无需研究者逐轮输入提示。项目日志记录每项决策及其证据依据，便于复核研究过程，并在后续会话中接续工作。

[快速开始](#快速开始) · [多轮研究](#一轮结束后怎样继续研究) · [对话用法](#在对话中使用) · [Slurm](#在集群上运行实验) · [论文写作](#用已核实的结果写论文)

## 快速开始

先克隆仓库，再用你的编程 agent 打开仓库根目录。创建项目需要 Python。要自动运行研究轮次，还需要已登录的 Codex CLI，以及具体实验所需的数据和依赖。

```console
git clone https://github.com/hollylewis977-ui/Research-Workspace.git
cd Research-Workspace
```

### 新建项目

在仓库根目录执行以下命令，创建一个比较次日河流流量预测方法的项目。

```console
python research-workspace/tools/cardiac_workspace.py new-project river-flow --question "Which method best predicts next-day river flow?"
```

命令会在 `research-workspace/projects/river-flow/` 下创建四份文件。

| 文件 | 记录什么 |
| --- | --- |
| `problem.md` | 研究问题、适用范围，以及什么结果算达到目标。 |
| `SOURCE_MAP.md` | 实际代码仓库、输入数据、配置和复现命令的位置。 |
| `claim-map.md` | 哪些结论已有证据支持，哪些仍待验证。 |
| `CURRENT_STATE.md` | 按日期追加的研究记录。读最后一条即可找到最近的结果和下一步。 |

接下来，在 `SOURCE_MAP.md` 中填入已有代码仓库的位置。如果从零开始，可以在工作区仓库旁创建同名的项目代码仓库。训练和评估入口放在 `scripts/`，模型放在 `models/`，实验配置放在 `configs/`，测试放在 `tests/`，可复用的结果放在 `results/`。需要自动运行时，再为项目添加工作区和队列配置。[项目设置说明](research-workspace/AGENTS.md#start-a-project)

### 查看队列

从仓库根目录执行以下命令查看队列。公开示例的初始任务列表为空。

```console
cd research-workspace
python tools/research_queue.py --config environments/novartis/queue.json list
```

## 一轮研究怎样进行

```mermaid
flowchart TD
    A["提出问题或重新打开项目"] --> B["阅读项目说明、来源索引和最近一条研究记录"]
    B --> C{"这一轮如何开展？"}
    C -->|"交互"| D["在当前对话中完成任务"]
    C -->|"自动"| E["Codex 按任务配置完成一轮工作"]
    D --> F["保存结果和证据"]
    E --> F
    F --> G["对照验收条件检查结果"]
    G --> H["把结果、证据链接和下一步追加到项目记录"]
    H -->|"继续研究"| B
```

项目说明定义什么算取得进展，来源索引给出核查所需的代码、输入和命令。证据可以是测试日志、预测文件，或其他足以支持结论的产物。一条研究记录应当让读者看清这次改了什么，以及为什么接下来值得做那一步。

## 一轮结束后怎样继续研究

每轮结束时，Codex 会交回结果。下一次调用有独立的上下文，通过项目记录和证据承接前一轮的工作。

```mermaid
flowchart TD
    A["Codex 返回结果、证据链接和下一步"] --> B{"结果通过运行器检查了吗？"}
    B -->|"通过"| C["将结果追加到 CURRENT_STATE.md"]
    B -->|"未通过"| D["保留本次尝试以供检查"]
    C --> E{"任务满足继续运行的条件吗？"}
    E -->|"满足"| F["根据任务、近期记录和下一步生成新的任务说明"]
    F --> G["再次调用 Codex"]
    G --> H["读取证据，选择一个具体问题继续验证"]
    H --> A
    E -->|"结束或暂停"| I["记录完成情况、阻碍或预算限制"]
```

1. **交回可复核的结果。** Codex 保存原始证据，说明本轮改动、对照基线或验收条件、实际结果和建议的下一步。即使成绩下降，也要写清哪种做法在什么条件下表现较差。
2. **核验并写入项目记录。** 运行器核对轮次编号、任务说明的哈希值、验收条目和引用的证据文件，然后把完成时间、结果摘要、下一步和结果链接追加到 `CURRENT_STATE.md`。需要进一步审查的结论仍在项目中标明。
3. **为下次调用准备上下文。** 运行器读取原始任务、项目说明、来源索引、结论记录、当前任务状态和近期研究记录的节选。需要比较较早的实验时，Codex 可以沿链接查回原始证据。
4. **根据证据选择下一步。** Codex 将结果与原目标比较，决定是复现某次发现、定位性能下降的原因、修正假设，还是进行下一组对照。比较不同方案时应保持评价条件一致，并记录研究范围的调整。
5. **判断继续、等待还是结束。** `continue` 表示任务在预算允许时可以再跑一轮。`waiting` 会记下外部依赖，例如 Slurm 作业编号，以便稍后检查。完成任务需要达到既定验收条件；遇到阻碍、连续多轮没有进展或预算耗尽，也可能暂停或结束。

这些文件构成了项目记忆。想了解每次调用具体读取哪些信息、如何处理交回的结果，可以查阅[队列运行说明](research-workspace/agents/core/queue-core.md)。

## 在对话中使用

用 agent 打开仓库后，请它先读 [AGENTS.md](AGENTS.md)，再告诉它项目名、这次要解决的问题和影响评价的约束。可以直接这样提问：

- “创建一个河流流量预测项目，对比两种次日预测方法。留出一个月做测试，用平均绝对误差评估。”
- “检查 river-flow 最近一轮的结果。核对数据划分，与基线比较，并给出证据链接。”
- “从 river-flow 最后一条研究记录继续，沿用同一划分，运行下一组对照实验。”

有了研究问题和来源索引，就可以在对话中开始工作。需要在对话之外运行多轮实验时，再添加队列配置。

## 主要功能

- **接续研究。** 阅读最后一条带日期的记录，打开证据，继续其中写明的下一步。
- **运行实验。** 连接项目的代码仓库，在配置中指定命令、数据位置、验收条件和资源限制。
- **核验结果。** 根据原始任务和实际证据审查结论。
- **安排多轮工作。** 通过工作区队列查看、运行、暂停或恢复任务。

## 项目日志

[心脏项目](research-workspace/projects/cardiac-ep/CURRENT_STATE.md)和 [Novartis](research-workspace/projects/novartis/CURRENT_STATE.md) 展示同一份空白日志格式。把[模板](research-workspace/templates/CURRENT_STATE.md)复制到自己的私有项目中，先写研究问题和起始状态，再按日期逐轮追加结论、证据链接和下一步。

## 在集群上运行实验

在获准使用的集群上，可以让 agent 根据[标准 Slurm 模板](research-workspace/slurm/job.sbatch)编写作业脚本。工作区指南说明了如何通过 SSH 提交、跟踪作业、取回结果，再把证据和下一步写入项目记录。[Slurm 操作流程与流程图](research-workspace/README.md#slurm-workflow)

## 怎样记录可核查的结果

每条记录写明日期、运行编号或结果名称、比较对象、评价条件和证据链接。报告提升或下降时，一起给出变化幅度和对应的评估方式，让读者能找到同一次比较。

如果结果暂时不足以下结论，就记录输入、观察到的现象，以及能解开疑问的最小后续实验。把测量明细留在证据文件中，项目记录里保留判断和链接，方便从头阅读。

## 用已核实的结果写论文

起草结果段时，先在 `claim-map.md` 选定要写的结论，沿项目记录找到原始测量，再核对比较对象和评价条件。把证据放在对应结论旁边，标明哪些结果属于探索性分析，并交代研究设计限制了哪些推论。[研究写作指南](research-workspace/agents/instructions/paper-writing.md)

## 仓库结构

```text
.
├── AGENTS.md                agent 入口和项目选择规则
├── CODEX.md                 开发偏好
└── research-workspace/
    ├── agents/              研究和核验流程
    ├── environments/        工作区和队列配置
    ├── examples/            操作示例
    ├── problems/            任务定义和验收条件
    ├── projects/            项目说明、来源索引、结论和研究记录
    ├── slurm/               标准 Slurm 作业模板
    ├── templates/           项目和任务模板
    └── tools/               创建项目、运行、恢复和检查工具
```

运行产物放在项目的产物目录，通过项目记录引用。可通过[结果目录说明](results/README.md)查找项目配置和运行记录的位置。临床原始输入、患者级记录、运行器原始事件、实时状态和仓库备份保存在原工作区。

## 开发检查

仓库在 Windows 和 Linux 上检查源文件清单并运行工作区测试。从仓库根目录执行以下命令。

```console
cd research-workspace
python tools/update_manifest.py check
python -m unittest discover -s tools/tests
```

## 可选工具与许可

工作区另附数学研究与写作工具。[工具索引](research-workspace/archive/math-framework/README.md)

Research Workspace 使用 MIT 许可证，随附组件保留各自的上游声明。[许可证](LICENSE)
