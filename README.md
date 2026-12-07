# Personal Learning OS

一套基于**全息 0→1 迭代 + 第一性原理 + 费曼技巧 + 苏格拉底教学法**的个人自学操作系统脚手架，配合 **双 Agent 物理隔离（讲台 / 备课室）** 与 **DEVONthink + NotebookLM + YouTube + Gemini 视觉** 使用。

---

## 核心哲学（四位一体）

1. **全息（Holographic 0 → 1）**：第 1 天就跑通一个最小但五脏俱全的闭环（`v0 → v1`），后续在同一套底层结构上持续迭代分辨率（`v2 → v3 → vN`）。
2. **第一性原理（底层语法）**：剥离术语和花哨招式，只留少数几条不变的物理/行为公理。
3. **以教驱动学（Teaching-Driven Learning）**：一切学习从**教**开始——先上讲台硬编 `v0` 撞墙，暴露真实缺口，再按需去推演与查证。
4. **双 Agent 物理隔离**：
   - **窗口 A（讲台 · `feynman-tutor`）**：绝对纯净的零先验小白，不接任何外部工具，逼你用自己的话把最小全息闭环讲透；
   - **窗口 B（备课室 · `socratic-tutor` + 全工具中枢）**：挂载 DEVONthink MCP / NotebookLM / YouTube MCP / Gemini 视觉，只在你在讲台卡壳时帮你聚焦推演、精准跳回原书那一页或原视频那一帧。

---

## 仓库结构

```text
personal-learning-os/
├── README.md                          # 本说明文件
├── PLAYBOOK.md                        # 通用项目工程施工文件母版（v1.0）
├── projects/
│   ├── lead-climbing/
│   │   └── AGENTS.md                  # 先锋攀爬（开箱即用，可直接作为沙箱目录打开）
│   └── brazilian-jiu-jitsu/
│       └── AGENTS.md                  # 巴西柔术（开箱即用，可直接作为沙箱目录打开）
└── skills/
    ├── feynman-tutor/
    │   └── SKILL.md                   # 讲台 Skill（费曼反教检验）
    └── socratic-tutor/
        └── SKILL.md                   # 备课室 Skill（苏格拉底引导）
```

---

## 快速上手（30 秒开跑）

### 1. 安装两个配套 Skill（如本机尚未安装）
```bash
mkdir -p ~/.gemini/config/skills
cp -R skills/feynman-tutor skills/socratic-tutor ~/.gemini/config/skills/
```
*(若使用 Claude Code / Codex，可同步软链或复制到对应客户端的 skills 目录。)*

### 2. 启动已有项目（先锋攀爬 / 巴西柔术）
直接把 `projects/lead-climbing/` 或 `projects/brazilian-jiu-jitsu/` 作为沙箱目录打开：
- **开窗口 A（讲台）**：说一句“这是讲台窗口，我来教你 v0” → 直接硬编开讲，讲到卡壳为止；
- **开窗口 B（备课室）**：把刚被问倒的卡点带过来 → 苏格拉底推演 + NotebookLM 语义定位 + DEVONthink MCP 精准跳页/跳帧 → 想通后立刻回窗口 A 继续讲。

### 3. 启动任意新项目（钢琴、日语、哲学等）
1. 新建项目目录（例如 `projects/piano/`）；
2. 复制根目录的 `PLAYBOOK.md` 为 `projects/piano/AGENTS.md`（若用 Claude Code 可加软链 `ln -s AGENTS.md CLAUDE.md`）；
3. 只修改顶部 **第 0 节「项目配置清单」**，其余第 1–5 节保持不变，即可直接开工。
