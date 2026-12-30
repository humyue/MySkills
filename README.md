# MySkills · 技能仓库

![MySkills 封面](assets/cover-notion.jpg)

本仓库存放我所有的自定义技能（Skills），每个技能用于增强 Claude、Codex、Antigravity 等 AI 智能体在特定场景下的专业能力。

## 技能列表

| 技能名称 | 简介 | 入口文档 |
| --- | --- | --- |
| `codex-pet-creator` | 纯 SVG 程序化定制与交付 Codex 桌面宠物（`.codex-pets` 包，支持 V1/V2、3 方案对比选型、全帧合成、目视质检与交互式预览） | [SKILL.md](skills/codex-pet-creator/SKILL.md) |

*更多技能持续添加中……*

## 目录结构

```text
MySkills/
├── assets/                     # README 封面与展示素材
├── skills/                     # 当前维护的自定义技能目录
│   └── codex-pet-creator/      # Codex 桌面宠物纯 SVG 定制技能
├── expired/                    # 已归档或停用的历史技能
└── README.md
```

## 使用方式

### 方式一：复制 Prompt 让智能体自动安装（推荐）

直接复制下方提示词发给 Claude Code、Codex、Antigravity 等 AI 智能体，将 `<技能名称>` 替换为你想安装的技能名（如 `codex-pet-creator`，或改为“全部技能”）：

```text
请帮我从 GitHub 仓库 https://github.com/humyue/MySkills 安装技能 `<技能名称>`（如需全部安装则安装 `skills/` 下的全部技能）：
1. 获取该仓库 `skills/<技能名称>` 目录下的完整文件（保留原有目录结构，如 `SKILL.md`、`references/`、`resources/`、`scripts/` 等）。
2. 自动识别你当前环境对应的本地技能目录（例如 `~/.codex/skills/`、`~/.claude/skills/`、`~/.gemini/config/skills/` 或当前项目的 `.agents/skills/`），将技能文件夹完整安装进去。
3. 如目标目录已存在同名技能，先向我确认是否覆盖后再操作。
4. 安装完成后校验 `SKILL.md` 是否可正常读取、清理拉取过程产生的临时文件，并告诉我安装路径以及如何触发该技能。
```

### 方式二：手动安装

将 `skills/` 下对应技能目录手动复制到你的 AI 智能体技能目录（例如 `~/.codex/skills/`、`~/.claude/skills/`、`~/.gemini/config/skills/` 或 `.agents/skills/`）即可按需触发使用。

## License

MIT
