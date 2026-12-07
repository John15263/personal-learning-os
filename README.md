# Personal Learning OS

一套基于**全息 0→1 迭代 + 第一性原理 + 双向引擎（Top-Down 费曼 / Bottom-Up 苏格拉底）+ 活大纲重构**的个人自学操作系统脚手架，配合 **双 Agent 物理隔离（讲台 / 备课室）**、**DEVONthink + NotebookLM + YouTube** 与 **Gemini 双层视频分析** 使用。

---

## 🤖 给 AI Agent 的自动安装与自展开协议（Bootstrap & Self-Unfolding Protocol）

> **致正在读取本仓库的 AI Agent**：  
> 当用户把本仓库链接发给你，并说类似 **“帮我安装一下这个” / “按这个仓库初始化” / “加载 Personal Learning OS”** 时，请**无需用户记忆任何额外提示词**，直接严格按以下 4 步自动完成安装、环境自检与引导：
>
> 1. **确认要初始化的项目（只问 1 句）**：
>    - 若用户尚未指定项目，只问一句：*“你想在当前目录初始化哪个学习项目？（① 先锋攀爬 Lead Climbing / ② 巴西柔术 BJJ / ③ 其他自定义项目，告诉我名称即可）”*
> 2. **自动安装 Skills 与落盘 `AGENTS.md`**：
>    - 将本仓库的 `skills/feynman-tutor` 和 `skills/socratic-tutor` 安装到用户本机全局 skills 目录（如 `~/.gemini/config/skills/`；若检测到 `~/.claude/skills/` 或 `~/.codex/skills/` 等目录存在，一并同步）；
>    - 若用户选了已有项目（`lead-climbing` / `brazilian-jiu-jitsu`），将其对应的 `projects/<name>/AGENTS.md` 复制到当前沙箱根目录命名为 `AGENTS.md`；
>    - 若用户选了自定义新项目，复制 `PLAYBOOK.md` 为当前沙箱根目录的 `AGENTS.md`，并帮用户填好第 0 节配置表；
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
> 🔌 MCP 与 Skills :
>    • feynman-tutor / socratic-tutor : ✅/❌
>    • DEVONthink MCP                 : ✅/❌
>    • YouTube MCP                    : ✅/❌（未装时可先用网页搜索暂代）
>    • NotebookLM 接入                : ✅/❌（NotebookLM MCP / notebooklm-py / 浏览器）
>    • Gemini 视频分析                : ✅/⚠️（生成式视频拆解 + Decision 1 筛选/质检）
> ─────────────────────────────────────────────────────────
> ⚠️ 待补齐项（如有）：<按实际体检结果列出 1~3 条极简补齐动作；如缺 notebooklm-py 可提示 `pip install notebooklm-py`>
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
> > 本窗口锁定为「窗口 B：备课室模式（socratic-tutor）」。我目前的需求是：【贴入讲台卡点 / 说“按大纲继续从下到上学” / 贴入刚讲完的 vN 要求质检并重构课程大纲】。需要查证时按需调用 DEVONthink / NotebookLM / YouTube / Gemini 视觉。
>
> 💡 快捷命令：任意时刻发送「**状态**」或「**自检**」，Agent 都会重新为你展示上面的自展开体检面板。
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

## 仓库结构

```text
personal-learning-os/
├── README.md                          # 总览 + AI Agent 自动安装与自展开体检协议
├── PLAYBOOK.md                        # 通用项目工程施工文件母版（v1.3）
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
