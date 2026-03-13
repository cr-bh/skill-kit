# rui-kit

Claude Code skill 仓库。每个子目录是一个独立的 Claude Code skill。

## Skills

| Skill | 说明 |
|-------|------|
| `knowledge-card` | 将笔记/文本转化为社交媒体知识卡片图片 |

## 使用方式

将 skill 目录符号链接到 `~/.claude/skills/`：

```bash
ln -s /Users/ariel/rui-kit/knowledge-card ~/.claude/skills/knowledge-card
```

然后在 Claude Code 中说"帮我把笔记做成知识卡片"即可触发。

## 首次安装

```bash
pip install -r knowledge-card/scripts/requirements.txt
playwright install chromium
```
