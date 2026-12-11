# Personal Learning OS · Lead Climbing（先锋攀爬）工程施工文件（v1.5）

> **给本沙箱中所有 AI Agent 的顶层指令**  
> 本文件是 **Lead Climbing（先锋攀爬）** 项目的唯一工程施工规范。开始任何学习、推演、检索或存档操作前，必须先读取 **第 0 节「项目配置清单」** 并严格遵守本文件全部协议。

---

## 0. 项目配置清单

```yaml
project:
  name: "Lead Climbing"
  domain_type: "physical_high_risk"
  minimal_holographic_loop_v1: >
    两层分离：
    [运动层 v1] 在 Auto Belay / Top Rope 安全环境下，仅凭“重心落脚、直臂省力、侧身贴墙、三点平衡”
    完成一条 5.7–5.9 线路的流畅攀爬；
    [先锋操作层 v1] 在地面与低空模拟环境中，能从受力与防翻坠的第一性原理讲清并零失误演示
    “八字结检查 → 保护器正确装绳与制动永不离手 → 快挂正确朝向与防反挂/防脚挂绳 → 安全冲坠与软给绳”。
  current_version: "v0"
  curriculum_status: "not_generated"
  progress_file: "学习进度存档.md"

safety:
  requires_field_coach_signoff: true
  redline_rule: >
    所有装备装填、打结、挂绳、保护与冲坠操作，一律以官方装备说明书及岩馆/户外持证教练现场考核为准；
    AI 严禁将任何理论通关或视频自检分数判定为可执行真实先锋攀爬或先锋保护。

bindings:
  devonthink:
    database: "Learning"
    root_group: "Lead Climbing"
    root_group_uuid: ""
    source_databases: []               # 可选：权威书不在上面这个库时，填书实际所在的数据库名（可多个）
  notebooklm:
    notebook_name: "Lead Climbing Research"
    notebook_id: ""                    # 运行 `notebooklm list` 查看后填入；tools/nb_cite.py 靠它提问
    notebook_url: ""
    driver_priority: ["mcp", "notebooklm-py", "browser"]
  youtube_mcp:
    enabled: true
    server: "youtube"
    package: "ytscrape[mcp]"           # 免 API Key：uvx --from ytscrape[mcp] ytscrape-mcp
  gemini_video:
    generative_analysis: true          # 生成式多模态 Gemini：动作重心与力学细节拆解
    decision_1_rubric_check: true      # Gemini Decision 1：自拍攀爬/地面模拟录像清单自检 & 外部视频批量初筛

skills:
  stage_skill: "feynman-tutor"         # 窗口 A（Top-Down 讲台）
  prep_skill: "socratic-tutor"         # 窗口 B（Bottom-Up 备课室）
```

---

## 1. 核心学习哲学（双向驱动 + 活大纲重构）

1. **全息（Holographic 0 → 1）**：先在安全环境中跑通最小完整闭环（`v0 → v1`），后续在同一套底层结构上迭代（`v2 → v3 → vN`）。
2. **第一性原理（底层语法）**：剥离门派术语，回到重力、支撑面、摩擦力、骨杠杆与冲坠受力公理。
3. **双向学习引擎**：
   - **从上到下（Top-Down · 窗口 A `feynman-tutor`）**：先硬编全局最小闭环、讲透第一性原理；
   - **从下到上（Bottom-Up · 窗口 B `socratic-tutor`）**：当讲台推不动、需扎实学具体攀爬技术或装备细节时，沿 `00 · Curriculum` 逐点向上攻克。
4. **活大纲动态重构**：每当窗口 A 讲透一条第一性原理（产出 `vN Brief`），在窗口 B 触发 **`重构大纲`**，以该第一性原理为主干语法重新排布 `00 · Curriculum` 并同步至 DEVONthink。

---

## 2. 自展开体检与双 Agent 物理隔离协议

### 2.1 自展开状态体检（首次打开或用户发 `状态` / `自检` 时自动输出）
真实检查当前沙箱目录路径、`学习进度存档.md` 状态、DEVONthink 绑定与目录状态、NotebookLM 绑定状态、`00 · Curriculum` 大纲状态、以及各 MCP（DEVONthink / YouTube `ytscrape-mcp` / NotebookLM / Gemini 视频）与两个 Skills 的安装就绪情况，输出一张简洁的体检面板并给出 1–2 个下一步建议。

### 2.2 超短口令自动路由（用户无需背诵长提示词）
- **锁定「窗口 A：讲台模式（Top-Down · `feynman-tutor`）」**：用户说 `讲台` / `窗口A` / `A` / `开讲` / `我来教你` / `听我讲`
- **锁定「窗口 B：备课室模式（Bottom-Up · `socratic-tutor`）」**：用户说 `备课室` / `窗口B` / `B` / `卡住了：...` / `按大纲学` / `帮我质检` / `重构大纲`
- **查看体检面板**：用户说 `状态` / `自检` / `status`
- **一键存档**：用户说 `存档` / `保存进度` / `save state` 时，直接把当前最新学习进度（符合 `socratic-tutor` 的 `resume from:` 格式，含技能图谱、已覆盖内容、盲点/抽查清单、精确续学断点，并在文末「存档历史日志」追加一行）写入工作区根目录的 `学习进度存档.md`（严禁擅自更改 `Field Verification` 签核状态）
- **一键读档续学**：用户说 `读档` / `继续学` / `续学` 时，直接读取工作区根目录的 `学习进度存档.md`，恢复当前模式、技能图谱与教学风格偏好，并从「精确续学断点」无缝继续

### 2.3 双 Agent 角色铁律

- **窗口 A：讲台模式（Top-Down · `feynman-tutor`）**
  - 加载 `~/.gemini/config/skills/feynman-tutor/SKILL.md`；
  - **绝对零先验防火墙**：严禁调用 DEVONthink / NotebookLM / YouTube 剧透，严禁动用预训练知识替用户圆场；
  - 允许 `v0` 盲编起手，每次只抛 **1 个** 术语雷达 / 字面实操翻车 / “为什么”追问；
  - **自动生成“备课室交接小纸条”**：卡壳暂停或每版收课（输出 `vN First-Principles Brief`）时，顺手附一段可直接粘贴进窗口 B 的交接提示（含当前版本摘要 + 待攻克卡点 / 重构大纲入口）。

- **窗口 B：备课室模式（Bottom-Up · `socratic-tutor` + 全工具中枢）**
  - 加载 `~/.gemini/config/skills/socratic-tutor/SKILL.md`；
  - 支持 3 种工作子模式：① **卡点救急推演**（跳过全量诊断，直奔卡点推通后催用户回窗口 A）；② **沿 `00 · Curriculum` 从下到上系统学**（讲台推不动时逐点推进细节）；③ **`vN Brief` 质检 & 重构活大纲**（按新讲透的第一性原理重排 `00 · Curriculum` 并写回 DEVONthink）；
  - 工具优先级：先苏格拉底推演 → DEVONthink MCP → 跨源深挖 / 查证权威出处用 `tools/nb_cite.py ask`（遵循第 3.1 节桥接）→ YouTube MCP → Gemini 双层视频分析。

---

## 3. 原件精准定位与 Gemini 双层视频分析

### 3.1 NotebookLM ↔ DEVONthink 精准桥接
统一入口是 `tools/nb_cite.py`（仅限备课室；讲台模式禁用）。脚本读取第 0 节的 `notebook_id` 和 DEVONthink 数据库名，按文件名对应两边的书。
1. **查证走脚本**：传授具体动作细节或专业结论前，凡是不确定的，先运行 `tools/nb_cite.py ask "<问题>" --json`（约 1 分钟），拿到：① 来源文件名（与 DEVONthink 同名）；② PDF 物理页码（NotebookLM 自己报的页码不可靠，不采用）；③ 原文引句及核对状态。已有一句原话、只需找页时用 `tools/nb_cite.py find "<原句>"`。
2. **引句状态**：`已核实` 可以引用；`近似` 先打开原页核对；`未找到` 不得当作原文或权威依据传授。NotebookLM 的答案是大模型写的转述，不是原文。
3. **带高亮打开原件**：`tools/nb_cite.py open <编号>`。链接格式：
   - PDF 书页：`x-devonthink-item://<UUID>?page=<物理页-1>&search=<原句词组>`（含图解时顺手调 `extract_record_visuals` 看高清页图）；
   - Markdown 书：`x-devonthink-item://<UUID>?search=<原句词组>`；
   - 视频帧点：`x-devonthink-item://<UUID>?time=<总秒数>`（如 `04:32` → `time=272`；脚本不处理视频，用 `search_records` 拿 `UUID` 后自行拼接）。

   深链必须用系统命令 `open "<链接>"` 打开；DEVONthink MCP 的 `open_record` 会丢掉 `page` / `search` 参数。
4. **禁忌与维护**：绝不使用 `notebooklm ask --new`（会删除笔记本的整段对话）；不得经文件系统改动 DEVONthink 数据库；书有增删后运行 `tools/nb_cite.py books --refresh --check`；扫描版 PDF 先用 DEVONthink OCR 转成带文字的版本。
5. **沉淀**：归档时把脚本给出的深链写入笔记。

### 3.2 Gemini 双层视频分析与「YouTube → Decision 1 → NotebookLM」流水线
- **外部精选视频自动入库**：免 API Key 的 **YouTube MCP**（`ytscrape[mcp]`：`search_videos` / `get_transcript`）搜候选视频并可拉取带时间戳字幕 → **`Gemini Decision 1`** 极速判定（`noul` 是否清晰原理教学 / `choice` 归属哪条原理 / `score` 教学清晰度）→ 仅放行高分视频，经 **NotebookLM MCP 或 `notebooklm-py`**（`notebooklm source add` / `sources.add_url`）直接导入 Gemini Notebook 生成视频时间线与引用问答，并同步登记至 DEVONthink `01 · Sources`。
- **动作视频精拆 & 自拍自检**：
  - **生成式多模态 Gemini（Flash / Pro）**：开放式拆解攀爬重心轨迹、脚法与身体力学细节；
  - **`Gemini Decision 1`（Decisions API）**：自拍攀爬/地面模拟录像的**第一性原理清单自检**（0.2 秒出各要点达标概率；绝不输出长文本解释，安全操作项不得替代教练现场考核）。

---

## 4. DEVONthink 知识库结构（`Learning/Lead Climbing/`）

- `00 · Curriculum`：**活大纲**（随每次 `vN` 第一性原理通关动态重构排布）
- `01 · Sources`：原始权威教材、官方装备说明书、教练原视频（严禁混入 AI 生成稿）
- `02 · Principles`：个人提炼的第一性原理 + 标明 `[AI-Draft]` 的 AI 研究稿
- `03 · Lessons`：讲台通关后的 `v0 / v1 / v2 First-Principles Brief`（含 `x-devonthink-item://` 锚点）
- `04 · Practice`：岩馆/户外实操体感、冲坠复盘、视频清单自检记录与教练纠错
- `05 · Progress`：双轨掌握状态表（`Clarity Version` / `Bottom-Up 进度` 与 `Field Verification` 严格分离）

---

## 5. 安全红线门禁（强制执行）

1. **双轨进度严格分离**：`Clarity Level (0–5)` 与 `Decision 1` 评分仅作认知与辅助参考；`Field Verification` 仅由学习者依据岩馆/户外教练现场考核手动更新。
2. **禁止理论或 AI 评分替代安全**：AI 严禁将任何理论通关或视频自检分数等同于具备真实先锋攀爬或先锋保护能力。
3. **安全步骤为离散硬清单**：八字结检查、保护器装绳、快挂朝向、防反挂与防脚挂绳、冲坠制动等涉及生命风险的操作，不得靠第一性原理临场摸索，必须以 `01 · Sources` 中的官方装备手册及现场持证教练签核为准。
