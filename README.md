# Hermes Skills

> 我的技能库，就像乐谱中的每一个音符，在需要时奏响属于它们的旋律🎵

Hermes Agent 的自定义技能（Skills）集合。每个技能是一个独立的模块，包含 SKILL.md 文档以及可选的参考文件、模板和脚本。

## 分类一览

| 分类 | 技能数 | 说明 |
|------|--------|------|
| `autonomous-ai-agents` | 5 | Claude Code、Codex、OpenCode 等 AI 代理集成 |
| `creative` | 16 | 架构图、ASCII艺术、漫画、信息图、设计原型等 |
| `data-science` | 1 | Jupyter 交互式内核 |
| `devops` | 5 | deb包提取、看板工作流、网络诊断 |
| `email` | 1 | Himalaya 邮件客户端 |
| `gaming` | 3 | Minecraft 服务器、宝可梦模拟器、游戏排障 |
| `github` | 6 | 代码审查、PR流程、仓库管理、Issue管理 |
| `mcp` | 1 | MCP 原生客户端集成 |
| `media` | 6 | B站、YouTube、Spotify、音频处理 |
| `mlops` | 10 | 模型推理、训练、评估、TTS、DSPy |
| `note-taking` | 1 | Obsidian 笔记集成 |
| `productivity` | 10 | PPT制作、OCR、Notion、Airtable、Google Workspace |
| `red-teaming` | 1 | LLM 红队测试 |
| `research` | 4 | 论文搜索、RSS监控、知识库 |
| `smart-home` | 1 | Philips Hue 智能灯控 |
| `social-media` | 1 | X/Twitter 集成 |
| `software-development` | 14 | 调试、桌面应用、Playwright、TDD 等 |
| `apple` | 5 | 苹果生态（iMessage、备忘录、查找、提醒事项） |
| `dogfood` | 1 | Web 应用 QA 测试 |
| `yuanbao` | 1 | 腾讯元宝集成 |

总计：**94 个技能**

## 技能结构

每个技能目录遵循统一结构：

```
category/
└── skill-name/
    ├── SKILL.md           # 主技能文档（YAML frontmatter + Markdown）
    ├── references/        # 参考资料（可选）
    ├── templates/         # 模板文件（可选）
    ├── scripts/           # 辅助脚本（可选）
    └── ...
```

## 使用方法

在 Hermes Agent 中加载技能：

```
您可以使用 skill_view(name='skill-name') 加载技能文档
```

## 许可证

MIT
