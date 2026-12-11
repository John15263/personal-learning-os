# Personal Learning OS

一套基于**全息 0→1 迭代 + 第一性原理 + 双向引擎（Top-Down 费曼 / Bottom-Up 苏格拉底）+ 活大纲重构**的个人自学操作系统脚手架，配合 **双 Agent 物理隔离（讲台 / 备课室）**、**DEVONthink + NotebookLM + YouTube** 与 **Gemini 双层视频分析** 使用。

---

## 🤖 给 AI Agent 的自动安装与自展开协议（Bootstrap & Self-Unfolding Protocol）

> **致正在读取本仓库的 AI Agent**：  
> 当用户把本仓库链接发给你，并说类似 **“帮我安装一下这个” / “按这个仓库初始化” / “加载 Personal Learning OS”** 时，请**无需用户记忆任何额外提示词**，直接严格按以下 4 步自动完成安装、环境自检与引导：
>
> 1. **确认要初始化的项目（只问 1 句）**：
>    - 若用户尚未指定项目，只问一句：*“你想在当前目录初始化哪个学习项目？（① 先锋攀爬 Lead Climbing / ② 巴西柔术 BJJ / ③ 其他自定义项目，告诉我名称即可）”*
> 2. **自动安装 Skills、配置 YouTube MCP 与落盘 `AGENTS.md`**：
>    - 将本仓库的 `skills/feynman-tutor` 和 `skills/socratic-tutor` 安装到用户本机全局 skills 目录（如 `~/.gemini/config/skills/`；若检测到 `~/.claude/skills/` 或 `~/.codex/skills/` 等目录存在，一并同步）；
>    - **自动检查并配置免 API Key 的 YouTube MCP**：检查用户全局 MCP 配置（如 `~/.gemini/config/mcp_config.json`）是否已包含 `youtube` 服务；若缺失且本机已安装 `uvx`，自动写入基于 `ytscrape[mcp]` 的 `youtube` MCP 配置（见下方「免 API Key 的 YouTube MCP 配置」一节），并提示用户刷新 MCP 或新开会话生效；
>    - 若用户选了已有项目（`lead-climbing` / `brazilian-jiu-jitsu`），将其对应的 `projects/<name>/AGENTS.md` 复制到当前沙箱根目录命名为 `AGENTS.md`；
>    - 若用户选了自定义新项目，复制 `PLAYBOOK.md` 为当前沙箱根目录的 `AGENTS.md`，并帮用户填好第 0 节配置表；
>    - 将本仓库的 `tools/` 目录复制到当前沙箱根目录（保留可执行权限）；`tools/nb_cite.py` 是备课室的查证脚本，靠第 0 节的 `notebook_id` 和 DEVONthink 数据库名工作，帮用户把这两项填好（`notebooklm list` 可查笔记本 ID）；
>    - 同时在当前目录创建 `CLAUDE.md`（与 `AGENTS.md` 同步或软链接），确保不同客户端均自动读取。
> 3. **自动执行环境自检，输出「自展开状态体检面板（Self-Unfolding Dashboard）」**：
>    - 真实检查当前目录路径、当前环境挂载的 MCP 与 Skills、`AGENTS.md` 第 0 节的 DEVONthink / NotebookLM 绑定状态，以及 `00 · Curriculum` 大纲是否已生成（若 DEVONthink MCP 已连，可顺手检查目标库与目录是否存在），并直接展示如下面板：
>
> ```text
> 📦 Personal Learning OS · 项目自展开面板（<Project Name>）
> ─────────────────────────────────────────────────────────
> 📁 沙箱文件夹    : <当前目录绝对路径>
> 📚 DEVONthink    : <Database / Root Group>（MCP: ✅/❌ | 目录: ✅/❌ | UUID: 已填/未填）
> 📓 NotebookLM    : <Notebook Name>（绑定链接: 已填/未填）
> 🗺️ 课程大纲      : 00 · Curriculum（✅ 已生成 [基于 vN] / ❌ 未生成）
> 💾 进度存档      : 学习进度存档.md（✅ 已存在 [最后更新: ...] / ❌ 尚未存档）
> 🔌 MCP 与 Skills :
>    • feynman-tutor / socratic-tutor : ✅/❌
>    • DEVONthink MCP                 : ✅/❌
>    • YouTube MCP (ytscrape-mcp)     : ✅/❌（免 API Key；未装时可由 Agent 自动写入 `mcp_config.json`）
>    • NotebookLM 接入                : ✅/❌（NotebookLM MCP / notebooklm-py / 浏览器）
>    • 查证脚本 tools/nb_cite.py      : ✅/❌（运行 `tools/nb_cite.py books --check`：几本书已对应、有没有缺文字的 PDF）
>    • Gemini 视频分析                : ✅/⚠️（生成式视频拆解 + Decision 1 筛选/质检）
> ─────────────────────────────────────────────────────────
> ⚠️ 待补齐项（如有）：<按实际体检结果列出 1~3 条极简补齐动作；如缺 notebooklm-py 可提示 `uv tool install notebooklm-py` 后运行 `notebooklm login`；缺 `uv` 可提示 `brew install uv`>
> ```
>
> 4. **紧接着自动输出「双窗口启动卡片」**，并询问是否立刻把当前窗口锁定为讲台或先补齐环境项：
>
> ```markdown
> ✅ 你不需要记任何复杂提示词，之后只要用超短口令即可：
>
> ### 卡片 1：开【窗口 A · 讲台】（Top-Down · 从教开始，硬编 v0 → vN）
> 在当前沙箱打开第一个窗口，直接发送「**讲台**」（或粘贴下面这句）：
> > 本窗口锁定为「窗口 A：讲台模式（feynman-tutor）」。严格保持零先验、不查任何外部资料。我们从 v0 开始，你先按规矩和我确认今天的最小全息目标，然后我开始教你。
>
> ### 卡片 2：开【窗口 B · 备课室】（Bottom-Up · 苏格拉底推演 / 沿活大纲学习 / 重构大纲 / 查资料）
> 当你在讲台卡壳、想从下到上按大纲扎实学细节，或刚讲透一条第一性原理想重构课程大纲时，在同一沙箱开第二个窗口，直接发送「**备课室：...**」（或粘贴下面这句）：
> > 本窗口锁定为「窗口 B：备课室模式（socratic-tutor）」。我目前的需求是：【贴入讲台卡点 / 说“按大纲继续从下到上学” / 贴入刚讲完的 vN 要求质检并重构课程大纲】。需要查证时按需调用 DEVONthink / `tools/nb_cite.py`（NotebookLM 带出处问答）/ YouTube / Gemini 视觉。
>
> 💡 快捷命令：
> - 发「**状态**」/「**自检**」→ 重新展示自展开体检面板；
> - 发「**存档**」/「**保存进度**」→ 直接把最新进度写入当前目录的 `学习进度存档.md` 并追加历史日志；
> - 发「**读档**」/「**续学**」→ 新会话直接从 `学习进度存档.md` 恢复图谱、教学偏好与精确断点，无需手动复制粘贴。
> ```

---

## 👤 人类用户极简用法（只需记住这一句话）

在任意电脑、任意空文件夹里打开你的 AI Agent，直接发送：

> **帮我安装 `https://github.com/John15263/personal-learning-os`**

剩下的安装、环境自检、缺失项提示和双窗口启动卡片，全部由 Agent 自动自展开完成。

---

## 核心哲学（双向驱动 + 活大纲）

1. **全息（Holographic 0 → 1）**：第 1 天就跑通最小完整闭环（`v0 → v1`），后续在同一套底层结构上持续提高分辨率（`v2 → v3 → vN`）。
2. **第一性原理（底层语法）**：剥离门派术语和花哨招式，只留少数几条不变的物理/行为公理。
3. **Top-Down + Bottom-Up 双向引擎**：
   - **从上到下（`feynman-tutor` · 窗口 A）**：以教驱动学，硬编撞墙、压实第一性原理；
   - **从下到上（`socratic-tutor` · 窗口 B）**：当讲台推不动、进入细节积累期时，沿 `00 · Curriculum` 扎实推进；
   - **活大纲动态重构**：每当 `feynman-tutor` 讲透一条第一性原理（产出 `vN Brief`），由窗口 B 以该原理为主干语法**重新排布课程大纲**，让大纲随你的理解持续进化。
4. **双 Agent 物理隔离**：窗口 A 绝对纯净零先验；窗口 B 挂载全部工具（DEVONthink / NotebookLM / YouTube / Gemini 双层视频分析）。

---

## 查证脚本 `tools/nb_cite.py`（v1.4 新增）

备课室讲具体内容之前，先让权威资料说话。一条命令做四件事：向 NotebookLM 提问、核对答案里的引句是不是书上的原话、找到这句话在 DEVONthink 里那本书的第几页、带高亮打开那一页。

```bash
tools/nb_cite.py ask "骑乘下位为什么要先侧躺？"     # 提问，列出每条出处的书名、页码和链接（约 1 分钟）
tools/nb_cite.py open 2                              # 在 DEVONthink 里打开第 2 条出处，原句高亮
tools/nb_cite.py find "一句书上的原话" --open        # 不提问，直接在书里找这句话（不到 1 秒）
tools/nb_cite.py books --refresh --check             # 书有增删后，重建笔记本与 DEVONthink 的对应表
```

- **引句有三种状态**：`已核实`（书里逐字找到）、`近似`（扫描识别有个别错字）、`未找到`（书里没有，是大模型自己写的，不能当原文用）。
- **前置条件**：macOS、已打开的 DEVONthink、[`uv`](https://docs.astral.sh/uv/)、已登录的 `notebooklm` 命令行（`uv tool install notebooklm-py`，然后 `notebooklm login`）。Python 依赖由 `uv` 自动安装。
- **两边的书必须同名**：上传到 NotebookLM 的文件名要和 DEVONthink 里的文件名一致，脚本靠文件名对应。扫描版 PDF 先用 DEVONthink 自带的 OCR 转成带文字的版本。
- **配置**：在 `AGENTS.md` 第 0 节填 `bindings.notebooklm.notebook_id`；书不在 `bindings.devonthink.database` 那个库时，再填 `source_databases`。
- **边界**：脚本对 DEVONthink 只读，标了「排除 AI 访问」的数据库和记录会被跳过；页码是 PDF 物理页，不是书上印的页码；英文书已实测，中文、日文书的定位只做过合成文字测试。`notebooklm-py` 走的是非官方接口，Google 改动后可能失效。

完整规则见 `PLAYBOOK.md` 第 3.1 节。

---

## 一键存档与读档（v1.5 新增）

每次学习中途离开或换新会话时，不需要再手动复制一大段 `resume from:` 快照：

- **存档**：发送 **`存档`** / **`保存进度`** / **`save state`** → Agent 直接将当前进度快照（符合 `socratic-tutor` 的 `resume from:` 格式，含当前模式、教学风格偏好、双轨安全状态、ASCII 技能图谱、已覆盖内容、盲点/抽查清单与精确断点）更新至沙箱根目录的 **`学习进度存档.md`**，并在文末「存档历史日志」追加一条时间戳记录。
- **读档**：新会话直接发送 **`读档`** / **`继续学`** / **`续学`** → Agent 读取 `学习进度存档.md`，无缝恢复全部上下文并从断点继续提问。
- **安全边界**：`Field Verification`（现实考核签核）严禁由 AI 自动升级，只能由学习者依据现场教练考核手动更新。

---

## 免 API Key 的 YouTube MCP 配置（v1.5 新增）

备课室检索外部教学视频与带时间戳字幕时，默认推荐免 API Key、免配额的 **`vsmutok/ytscrape`**（直连 YouTube InnerTube 接口，支持 `search_videos`、`get_video`、`get_channel_videos`、`get_transcript`、`list_transcripts`、`get_comments`）。

在全局 MCP 配置文件（如 Antigravity 的 `~/.gemini/config/mcp_config.json`）中加入：

```json
{
  "mcpServers": {
    "youtube": {
      "command": "/Users/<你的用户名>/.local/bin/uvx",
      "args": [
        "--from",
        "ytscrape[mcp]",
        "ytscrape-mcp"
      ]
    }
  }
}
```

> 建议使用 `uvx` 的绝对路径（`which uvx` 查看），避免 GUI 客户端找不到 `PATH`。配置保存后在 MCP 面板刷新或新开会话即可生效；搜到高质量视频后，可直接运行 `notebooklm source add -n <notebook_id> "<YouTube链接>"` 导入 Gemini Notebook，或用 `get_transcript` 提取精确到秒的视频时间线。

---

## 仓库结构

```text
personal-learning-os/
├── README.md                          # 总览 + AI Agent 自动安装与自展开体检协议
├── PLAYBOOK.md                        # 通用项目工程施工文件母版（v1.5）
├── tools/
│   └── nb_cite.py                     # 备课室查证脚本：NotebookLM 提问 → 核对引句 → 定位 DEVONthink 页面 → 带高亮打开
├── projects/
│   ├── lead-climbing/
│   │   └── AGENTS.md                  # 先锋攀爬（开箱即用，可直接作为沙箱目录打开）
│   └── brazilian-jiu-jitsu/
│       └── AGENTS.md                  # 巴西柔术（开箱即用，可直接作为沙箱目录打开）
└── skills/
    ├── feynman-tutor/
    │   └── SKILL.md                   # 讲台 Skill（Top-Down 费曼反教检验）
    └── socratic-tutor/
        └── SKILL.md                   # 备课室 Skill（Bottom-Up 苏格拉底与大纲推进）
```
