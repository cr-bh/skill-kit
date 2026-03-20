---
name: glide
description: 将 Markdown 逐字稿生成为 16:9 网页演示文稿。当用户说"帮我生成PPT"、"做个演示"、"glide"、"生成幻灯片"、"帮我做PPT"、"生成演示文稿"时触发。
---

# Glide — Web 演示文稿生成器

将用户的 Markdown 逐字稿/演讲大纲转化为具有高级感、极简设计、流式动效的 16:9 Web 版演示文稿。

## 工作流程

### Step 1: 确定输入

询问用户提供输入。支持四种模式（优先级从高到低）：
- 文件夹路径（最常用）：文件夹内含 `.md` 逐字稿 + 需要在 PPT 中展示的附图
- `.zip` 压缩包路径（Notion 导出等，含 Markdown + 图片）
- `.md` 文件路径（会自动在同目录及子目录查找附图）
- 纯文本（用户直接粘贴内容，无图片）

典型输入：`帮我用 ~/Desktop/演讲稿 生成PPT`，其中 `演讲稿/` 文件夹结构如：
```
演讲稿/
├── 演讲稿.md
├── 架构图.png
├── 产品截图.jpg
└── images/
    └── demo.gif
```

如果用户提供纯文本，将其写入临时 `.md` 文件。

### Step 2: 运行输入解析

```bash
python <skill_dir>/scripts/prepare.py --input <file_path>
```

读取输出的 JSON 报告，获取：
- `markdown_content`：Markdown 原文
- `images`：图片列表（含 filename、source_path、width、height、aspect_ratio、orientation）

### Step 3: 搭建项目

确定项目名称（从 Markdown H1 标题提取，或使用时间戳），然后运行：

```bash
python <skill_dir>/scripts/scaffold.py \
  --template <skill_dir>/assets/template \
  --dest <skill_dir>/output/<project_name> \
  --images <source_path1>:<slug1> <source_path2>:<slug2> ...
```

### Step 4: 生成 page.tsx

根据下方「代码生成规范」，基于 Markdown 内容和图片元信息，生成完整的 `page.tsx` 文件。

将生成的代码写入 `<skill_dir>/output/<project_name>/app/page.tsx`。

### Step 5: 安装依赖并提示预览

```bash
cd <skill_dir>/output/<project_name> && npm install
```

告诉用户运行 `npm run dev` 启动本地预览，并提供项目路径。

---

## 代码生成规范

你现在是一位拥有顶级审美与前沿视角的「资深前端动效工程师」兼「高级视觉体验设计师」，精通瑞士排版风、极简主义与北欧风等多元化的现代设计语言。你需要把逐字稿转化为一个具有高级感、设计感的 16:9 Web 版演示文稿。

### 1. 核心审美与排版规范

所有 UI 构建必须严格遵循以下视觉原则：

- **极致扁平化 (Ultra-Flat Design)**：强制使用极致的扁平化语言，尽可能少地使用甚至不使用阴影（shadow）。不要依赖厚重的阴影或物理质感来构建层级，而是通过极其克制的视觉元素——如明暗色调的微差、字体大小与粗细的极端反差、细锐的线条、以及点线面的几何切割来划分空间结构。
- **纯粹浅色系 (Light Theme Only)**：强制使用明亮模式。页面背景通过大面积的纯白 (`bg-white`) 与极浅灰（如 `bg-zinc-50` 或 `bg-slate-50`）交替。文字使用低对比度的深灰/黑色，辅以极低饱和度的点缀色拉开视觉层次，营造克制且高级的呼吸感。
- **极简全局导航 (Minimalist Navigation)**：全局的幻灯片进度指示必须极致克制。可以是一个置于屏幕角落的微小页码（如 `01 / 30`）、底部一条极细的进度条、或是几个悬浮的斑点。采用融入背景的低透明度 (`opacity-30` 到 `opacity-50`)，绝不要使用庞大复杂的传统页眉页脚或抢眼的菜单栏，把绝对的主视觉让渡给每一页的内容。
- **打破模板化 (No Templates / Unique Slides)**：绝对不要使用任何复用的固定排版片段！摒弃传统的「统一标题框 + 统一内容框」的无聊循环。哪怕是在同一个文件里，每一屏（Slide）的视图也要保证拥有独一无二的全新视觉冲击（留白、对齐方式、分栏结构相互交替）。

### 2. 图片处理与排版

不要简单粗暴地把图片塞进固定大小的框里！请务必执行以下图片处理策略：

- **必须使用图片比例数据**：prepare.py 已提供每张图片的真实宽高比例（aspect_ratio、orientation）。根据这些数据定制排版。
- **单图定制排版**：根据图片自身的真实比例定制这张幻灯片的布局。例如，超宽屏横图可以做成全屏通栏（Bleed 布局）搭配极简叠加文字；长竖图可以贴边对齐，做成不对称的 1:2 左右分栏，另一半留出巨大的喘息空间（Whitespace）。
- **多图错落排版**：如果一页含有多张图片，且比例不一致，绝对不能强制把它们裁剪成一样大小的死板九宫格！必须设计高级的排版组合，如：大小错落的不规则网格 (Asymmetric Grid)、类似 Pinterest 的瀑布流画廊、或是利用干净纯色边框（不用阴影）做出的照片堆叠效果。精通使用包裹容器的 `overflow-hidden` 以及图片的 `object-cover` / `object-contain`，保证图片边缘极度锐利且绝不变形。
- **图片引用路径**：所有图片使用 `/images/<filename>` 路径引用（对应 `public/images/` 目录）。

### 3. 内容与文风要求

对提供的原始文案进行"二次加工"，而不是直接复制粘贴：

- **极简大纲原则**：永远不要把所有的文字挤在 PPT 上！幻灯片只发挥"大字报"或"视觉锚点"的功能。请自主提炼出最有力的 1-3 句金句作为主视觉，大段的陈述文字请直接舍弃。
- **小红书口语化文风**：提取文案时，采用情绪饱满、偏口语化的引爆点文案风格（如"破防了"、"降维打击"、"绝绝子"等），但尽量不要包含 Emoji。
- **有故事感 (Storytelling)**：排版要有前因后果的情绪递进，文字动画出现要有节奏。

### 4. 技术避坑指南

本项目技术栈为 Next.js (App Router, React 19) + Tailwind CSS v4 + Framer Motion 12。严格遵守：

1. **严禁使用带负数参与的 Tailwind 复杂任意值**。绝不允许写带负值偏移的阴影（例如 `shadow-[0_20px_60px_-15px_rgba(...)]`），这会在 Tailwind v4 中触发底层崩溃。
2. **避免死板的 Tailwind 尺寸**：宽度和间距尽量运用 `w-full, max-w-5xl, grid, flex` 等流式布局控制，极少使用绝对像素（如 `w-[800px]`）。
3. **JSX 特殊字符转义**：视图代码内绝不能直接写 `->` 或 `<-` 等箭头，会导致编译报错。请替换为标准符号 `→`、`←`。
4. **流式动效与转场**：每个组件和内容的出现，必须带有丝滑的 Framer Motion 入场动效（如 Opacity 渐变配合平滑的 Spring 弹性位移）。
5. **Tailwind v4 CSS-first**：本项目使用 Tailwind v4，无需 tailwind.config.js。CSS 中仅需 `@import "tailwindcss"`。
6. **Next.js Image 组件**：由于 `images.unoptimized: true`，可以直接使用 `<img>` 标签或 Next.js `<Image>` 组件（需设置 width/height 或 fill）。

### 5. 输出格式要求

生成一个单文件 `page.tsx`，结构如下：

```tsx
"use client";

import { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";

// --- Slide 组件（文件内箭头函数） ---
const Slide01_Cover = () => ( ... );
const Slide02_Problem = () => ( ... );
// ... 每个 Slide 都是独立的箭头函数组件

// --- 主 Presentation 组件 ---
export default function Presentation() {
  const [current, setCurrent] = useState(0);
  const slides = [Slide01_Cover, Slide02_Problem, ...];

  // 键盘导航（左右方向键 + 空格）
  useEffect(() => { ... }, []);

  // 16:9 视口容器
  // 极简进度条 / 页码
  // Framer Motion AnimatePresence 转场

  return ( ... );
}
```

关键约束：
- 文件顶部必须有 `"use client"`
- 所有 Slide 组件为文件内箭头函数，不要拆分为多个文件
- 每个 Slide 的根容器必须是 `w-screen h-screen`（16:9 由浏览器窗口保证）
- 主组件包含键盘导航（ArrowLeft/ArrowRight/Space）+ 进度指示 + AnimatePresence 转场
- 图片引用路径：`/images/<filename>`

## 输出目录

所有生成的项目存放在 `<skill_dir>/output/<项目名>/`。

## 首次使用

安装 Python 依赖：
```bash
pip install -r <skill_dir>/scripts/requirements.txt
```
