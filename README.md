# rui-kit

Claude Code skill 仓库。每个子目录是一个独立的 Claude Code skill。

## Skills

### knowledge-card

将笔记或文本转化为精美的社交媒体知识卡片图片（小红书/Twitter 风格）。

- 一篇笔记自动拆分为多张卡片（总览卡、解法框架卡、模块详解卡、结论卡）
- 支持 4 种视觉风格：`glass` / `brutalism` / `minimal` / `cyberpunk`
- 输出为 PNG 图片，可直接发布到社交媒体

**触发词**：「做成知识卡片」、「生成卡片」、「knowledge card」

**示例**：
```
帮我把这篇文章做成知识卡片，风格用 glass
```

---

### glide

将 Markdown 逐字稿/演讲大纲生成为具有高级感、极简设计、流式动效的 16:9 Web 演示文稿。

- 支持输入：文件夹（Markdown + 图片）、`.zip`、`.md` 文件、纯文本
- 技术栈：Next.js + Tailwind CSS v4 + Framer Motion
- 每张幻灯片独立设计，键盘/点击翻页，内置入场动效
- 自动识别图片比例，定制排版（全屏通栏、不对称分栏、错落网格等）

**触发词**：「帮我生成PPT」、「做个演示」、「glide」、「生成幻灯片」

**示例**：
```
帮我用 ~/Desktop/演讲稿 生成PPT
```

---

### dami

为「贵竹王」大米品牌生成完整的小红书帖子，包含标题、正文、生图 Prompt 和标签。

- 品牌人设：米厂老板 / 源头厂家，说话实在、不吹不夸
- 产地：江西奉新，奉新永祥精制米厂
- 一次输出：标题 + 正文 + 生图 Prompt + 标签

**触发词**：「帮我写小红书文案」、「今天发什么」、「大米文案」、「写一篇大米帖子」

**示例**：
```
今天发什么，主题是新米上市
```

---

## 安装

### 1. 克隆仓库

```bash
git clone https://github.com/cr-bh/skill-kit.git ~/skill-kit
```

### 2. 注册 skill（符号链接到 Claude Code）

```bash
ln -s ~/skill-kit/knowledge-card ~/.claude/skills/knowledge-card
ln -s ~/skill-kit/glide ~/.claude/skills/glide
ln -s ~/skill-kit/dami ~/.claude/skills/dami
```

### 3. 安装依赖

```bash
# knowledge-card
pip install -r ~/skill-kit/knowledge-card/scripts/requirements.txt
playwright install chromium

# glide
pip install -r ~/skill-kit/glide/scripts/requirements.txt
```

### 4. 验证安装

重启 Claude Code，说「做成知识卡片」或「帮我生成PPT」即可触发对应 skill。
