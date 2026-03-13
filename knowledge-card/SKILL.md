---
name: knowledge-card
description: 将笔记或文本转化为精美的社交媒体知识卡片图片（小红书/Twitter 风格）。当用户说"做成知识卡片"、"生成卡片"、"knowledge card"时触发。
---

# Knowledge Card Skill

将用户的笔记/文本提取为结构化内容，渲染为一组精美的社交媒体知识卡片 PNG 图片。

一篇笔记会被拆分为多张卡片，每张聚焦一个模块，形成一个可滑动的卡片系列。

## 分卡逻辑（核心）

按以下模块拆分笔记，每个模块生成一张独立卡片：

1. **总览卡**：标题 + 一句话定义 + 要解决什么问题（痛点/背景）
2. **解法框架卡**：整体架构/方法论的高层概览（用 3-4 个要点概括核心模块）
3. **关键模块详解卡**（1-2 张）：挑出最核心/最有价值的模块，展开讲细节
4. **效果/结论卡**：达到了什么效果、关键数据、局限性或未来方向

根据笔记内容灵活调整：简短笔记可以 2-3 张，复杂笔记 4-5 张。每张卡片的 key_points 控制在 3-4 个，每个 point 不超过 20 字符。

## 输出 JSON Schema

```json
{
  "series_title": "string — 系列总标题",
  "style": "string — 整组风格: glass / brutalism / minimal / cyberpunk",
  "cards": [
    {
      "title": "string — 本张卡片标题 (Max 15 字符)",
      "one_liner": "string — 本张核心金句 (Max 30 字符)",
      "style": "string — 可选覆盖，默认继承系列风格",
      "key_points": ["string — 3-4 个要点，每点 < 20 字符，Emoji 开头（minimal 风格会自动过滤 Emoji）"],
      "tags": ["string — 3-5 个标签"],
      "author": "string | null — 可选"
    }
  ]
}
```

## 内容提取指令

你是一位专业的社交媒体编辑（小红书/Twitter）。按以下步骤操作：

1. 读取用户指定的笔记文件（用 Read 工具）
2. 通读全文，梳理逻辑脉络：问题是什么 → 怎么解决 → 效果如何
3. 按「分卡逻辑」将内容拆分为多张卡片，每张聚焦一个模块
4. 对每张卡片，按 JSON Schema 提取结构化内容：
   - title: 有吸引力的模块标题（如"痛点：为什么需要EoH"）
   - one_liner: 该模块的核心洞察
   - key_points: 3-4 个精炼要点，Emoji 开头，严格控制字数
   - tags: 3-5 个标签
5. 将完整的 series JSON 写入临时文件（如 `/tmp/card_series.json`）
6. 调用渲染脚本生成图片

除非用户输入明确是英文，否则内容使用中文。

## 渲染脚本调用

```bash
python <skill_dir>/scripts/render.py --input <json_file> --output <output_dir>
```

参数说明：
- `--input`: JSON 文件路径，或包含多个 .json 文件的目录（批量模式）
- `--style`: 可选，覆盖 JSON 中的 style 字段。可选值: `glass` / `brutalism` / `minimal` / `cyberpunk`
- `--output`: 输出目录，默认 `./output/`

首次使用前需安装依赖：
```bash
pip install -r <skill_dir>/scripts/requirements.txt
playwright install chromium
```

## 完整工作流示例

```
1. 用户: "帮我把这个笔记做成知识卡片" (附带文件路径)
2. 你: 读取笔记文件，通读全文
3. 你: 按分卡逻辑拆分为 4 张卡片的 series JSON，写入 /tmp/card_series.json
4. 你: 运行 python <skill_dir>/scripts/render.py --input /tmp/card_series.json --output ./output/
5. 你: 告诉用户已生成 4 张卡片，给出路径列表
```

## 支持的风格

| 风格 | 说明 |
|------|------|
| `glass` | 暗色底毛玻璃效果，多层光晕，半透明卡片，蓝紫渐变背景（默认） |
| `brutalism` | 粗野主义，黄色背景，粗黑边框，硬朗阴影 |
| `minimal` | Apple/Stripe 级文档极简风：浅灰底白色悬浮圆角卡片，顶部紫绿渐变发光线，编号圆底序号（自动过滤 Emoji），高信息密度长文排版，底部 tags + "Swipe for more" |
| `cyberpunk` | 深紫蓝渐变底，扫描线 + 网格纹理，紫/青/粉三色系霓虹，标题渐变色 |
