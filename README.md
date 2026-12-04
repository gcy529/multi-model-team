# Multi-Model Team

A curated collection of **skills** for [QwenPaw](https://github.com/agentscope-ai/qwenpaw) and other AI coding assistants — ready to be installed and used out of the box.

Each skill is a self-contained knowledge pack that gives your AI assistant deep, accurate context and a reusable workflow. Instead of reinventing the wheel, your assistant can consult these skills to work in a structured, verifiable way.

---

## Quickstart

Copy the skill into your assistant's skills directory.

### QwenPaw

```bash
git clone https://github.com/gcy529/multi-model-team.git
cp -r multi-model-team/skills/multi_model_team_orchestrator-zh ~/.qwenpaw/skills/
```

### Claude Code

```bash
git clone https://github.com/gcy529/multi-model-team.git
mkdir -p ~/.claude/skills/
cp -r multi-model-team/skills/multi_model_team_orchestrator-zh ~/.claude/skills/
```

---

## Skills

| Skill | Path | Description |
|-------|------|-------------|
| multi_model_team_orchestrator | `skills/multi_model_team_orchestrator-{zh,en,zh-TW}` | 在单个会话中按「角色卡」组织可配置的多模型团队协作。默认含主持人 / 写代码 / 测试 / 审核四张卡，可增删任意角色卡；各角色按前序产出逐级推进，经质量门禁后由主持人汇总回传；角色模型一律走框架模型路由，不硬编码。 |

### multi_model_team_orchestrator

用「角色卡」定义团队：每张卡声明职责、输入、输出格式与模型路由偏好；
主持人按卡序推进，产出逐级传递，门禁把关后汇总交付。

- 简体：[`skills/multi_model_team_orchestrator-zh/SKILL.md`](./skills/multi_model_team_orchestrator-zh/SKILL.md)
- English：[`skills/multi_model_team_orchestrator-en/SKILL.md`](./skills/multi_model_team_orchestrator-en/SKILL.md)
- 繁體：[`skills/multi_model_team_orchestrator-zh-TW/SKILL.md`](./skills/multi_model_team_orchestrator-zh-TW/SKILL.md)

---

## About

Maintained by **gcy529**.

- 🖥️ **CDesk** — 老车机 / 电视 / 盒子的安卓桌面：壁纸、天气、局域网传输、网速显示、影音壳，Android 4.1+，遥控器 / 触屏均可，官网 <https://gcy5.cn.mt/>
- 📮 微信公众号：**韭菜超先生**（防欠费 / 防坑视角的 AI 工具横评与踩坑记录）
- 🚗 **极速狂飙** — 手机竖屏可离线装的伪 3D H5 赛车

---

## License

Skills are provided as knowledge packs for use with AI assistants.
