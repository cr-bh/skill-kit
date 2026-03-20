# 产品需求文档 (PRD)：Project Glide — 智能 Web 演示文稿生成器

> 版本：1.2 | 更新日期：2026-03-16 | 状态：Phase 1 MVP 完成，积累反馈中

## 1. 产品概述

- **产品名称**：Project Glide
- **产品定位**：面向高审美知识工作者的 AI 演示文稿工具，将 Markdown 图文逐字稿一键转化为具备极简设计、流式动效的 16:9 Web 演示文稿。
- **当前形态**：Claude Code Skill（集成于 rui-kit 工具箱），本地自动化，终端触发。

### 1.1 核心痛点

| # | 痛点 | 现状 |
|---|------|------|
| 1 | AI PPT 工具质量差 | Gamma/Tome 等产出排版僵化、模板痕迹重、内容"假大空"，无法用于严肃分享 |
| 2 | 手动制作成本高 | 高质量动效 PPT 耗时巨大，尤其是非标图片处理和页面过渡 |
| 3 | 工作流碎片化 | Notion 导出 → 复制 Prompt → 喂 Agent → 搬运图片 → 搭建项目，大量重复手动操作 |

### 1.2 产品愿景

通过"人机共创大纲 + AI 自动化前端渲染"，让每一份演示文稿都具备苹果发布会级别的丝滑与高级感。

## 2. 目标用户与场景

- **核心用户**：AI 产品经理、开发者、技术布道师、设计师——对视觉表达有高要求，习惯用 Markdown 沉淀内容。
- **典型场景**：技术架构分享、产品路演、年终总结、设计方案汇报。

## 3. 演进路线图

### Phase 1: MVP — Claude Code Skill（已完成）

- **目标**：跑通端到端数据流，消除手动搬砖。
- **产品形态**：rui-kit 中的 Claude Code Skill。用户在终端说"帮我生成PPT"，Claude 自动完成：输入解析 → 项目搭建 → 代码生成 → 本地预览。
- **典型用法**：`帮我用 ~/Desktop/演讲稿 这个文件夹生成PPT`——文件夹内含 `.md` 逐字稿和需要在 PPT 中展示的附图。
- **AI 引擎模式**：Claude 既是执行者也是生成者。用户在 Claude Code 终端对话，Claude 读取 SKILL.md 中的生成规范后直接写代码——整个过程发生在当前对话中，不需要额外的 API 调用或 API Key。
- **技术实现**：
  - Python 脚本处理输入解析（Pillow 图片尺寸检测）和项目搭建（模板复制）
  - 生成产物为独立 Next.js 项目，`npm run dev` 本地预览
- **成功指标**：端到端生成可运行项目、首次编译通过率、手工干预次数

### Phase 1.5: 多风格支持（待开发）

- **目标**：在 Skill 层面支持多套视觉风格，用户生成时可指定。
- **产品形态**：仍为 Claude Code Skill，无需额外基础设施。
- **核心功能**：在 SKILL.md 中定义多套风格规范，触发时通过关键词切换，例如：`帮我生成一个 dark 风格的 PPT`。
- **候选风格**（参考 knowledge-card 模式）：

| 风格 | 说明 |
|------|------|
| `minimal`（默认） | 白底/浅灰底，极致扁平，无阴影，当前已实现 |
| `dark` | 深色底（zinc-900），浅色文字，适合技术/夜间场景 |
| `editorial` | 杂志排版风，大字号衬线字体，强烈的黑白对比 |
| `vibrant` | 低饱和度彩色点缀，适合产品/创意类分享 |

- **触发方式**：`帮我用 dark 风格生成PPT` / `glide --style dark`

### Phase 2: Web SaaS 1.0（规划中）

- **目标**：产品化、图形化，支持外部用户。
- **产品形态**：Web 应用，左右分栏布局。
- **AI 引擎模式**：Web 应用作为执行者，后端程序化调用 LLM API（Claude API 等）作为生成者。用户在浏览器中操作，后端将用户输入 + 系统 Prompt 发送给 LLM API，接收生成的代码后通过 WebContainer 实时编译预览。需要 API Key 和后端服务。
- **核心功能**：
  - 左侧：Markdown 逐字稿编辑器（Block 拖拽）
  - 右侧：16:9 实时渲染画布（WebContainer / 服务端沙箱编译 Next.js）
  - 一键导出静态网站部署包
- **新增模块**：
  - Studio UI（演播室交互界面）
  - Copilot Editor（自然语言局部重绘：框选 → 对话修改 → 热更新）

### Phase 3: 商业化（远期）

- **核心功能**：一键托管发布（专属 URL）、高级动效库（付费解锁）、企业知识库接入、模板生态。
- **北极星指标**：成功发布/分享的 Web PPT 链接数量。

## 4. Phase 1 MVP 功能规格

### 4.1 输入解析模块 (`prepare.py`)

| 输入格式 | 处理方式 |
|----------|----------|
| 文件夹路径 | 扫描文件夹，定位 `.md` 文件作为逐字稿，收集同目录及子目录中所有图片作为 PPT 附图 |
| `.zip`（Notion 导出） | 解压后按文件夹逻辑处理 |
| `.md` 文件 | 直接读取，在同目录及 `images/`、`assets/`、`img/` 子目录查找附图 |
| 纯文本 | Skill 层写入临时 `.md` 文件后走 `.md` 流程 |

典型输入结构（文件夹模式）：
```
~/Desktop/演讲稿/
├── 演讲稿.md          # 逐字稿/大纲
├── 架构图.png          # 需要在 PPT 中展示的附图
├── 产品截图.jpg
└── images/
    └── demo.gif
```

输出 JSON 报告：
- `markdown_content`：Markdown 原文
- `images[]`：每张图片的 slugified 文件名、原始路径、宽高、宽高比、方向（landscape/portrait/square）

关键处理：
- Pillow 读取真实像素尺寸（不依赖文件名或 EXIF 猜测）
- 中文/空格文件名自动 slugify 为 ASCII 安全名，维护原名映射

### 4.2 项目搭建模块 (`scaffold.py`)

- 复制预置 Next.js 模板到 `output/<项目名>/`
- 将所有图片复制到 `public/images/`（使用 slug 文件名）
- 项目名从 Markdown H1 标题提取，fallback 为时间戳

### 4.3 代码生成（Claude 直接执行）

Claude 根据 SKILL.md 中的生成规范，基于 Markdown 内容 + 图片元信息，生成单文件 `page.tsx`。

生成规范核心要点（详见 SKILL.md）：
- 极致扁平化设计，纯浅色系，无阴影
- 每页 Slide 布局独一无二，打破模板化
- 图片根据真实比例定制排版（Bleed / 不对称分栏 / 错落网格）
- 内容二次加工：提炼 1-3 句金句，小红书口语化文风
- Framer Motion Spring 弹性转场动效
- 键盘导航 + 极简进度指示

### 4.4 预置模板

Next.js 15 + React 19 + Tailwind CSS v4 + Framer Motion 12 + TypeScript 5 项目骨架：
- Tailwind v4 CSS-first（无 tailwind.config.js，仅 `@import "tailwindcss"`）
- Inter + Noto Sans SC 字体（next/font/google 按需加载）
- `images.unoptimized: true`（本地图片无需优化服务）
- `npm install` 后即可 `npm run dev`

## 5. 技术选型

| 层级 | Phase 1 (MVP) | Phase 2+ (SaaS) |
|------|---------------|-----------------|
| AI 引擎 | Claude 自身（Skill 内直接生成，无 API 调用） | 后端调用 LLM API（Claude API 等，需 API Key） |
| 交互方式 | 终端对话触发 | 浏览器 Web UI |
| 输入处理 | Python + Pillow（本地文件/文件夹） | 同左 + 文件上传 + 云端图床 CDN |
| 生成产物 | Next.js 15 + React 19 + Tailwind v4 + Framer Motion 12 | 同左 |
| 项目搭建 | 预置模板复制（确定性、无交互） | WebContainer / 服务端沙箱 |
| 预览 | 本地 `npm run dev` | 内嵌 iframe 实时渲染 |

### 技术避坑清单（硬编码于生成规范）

1. 禁止 Tailwind 负值任意值阴影（v4 底层崩溃）
2. 避免固定像素尺寸，使用流式布局
3. JSX 中 `->` / `<-` 必须转义为 `→` / `←`
4. 所有元素入场必须绑定 Framer Motion 动效

## 6. 关键设计决策

| 决策 | 选择 | 理由 |
|------|------|------|
| 生成产物 | 单个 `page.tsx` | 简单可靠，避免跨文件 import 管理 |
| 输出位置 | `glide/output/<项目名>/` | 集中管理，不污染其他目录 |
| 项目搭建 | 预置模板 | 即时、确定性、无交互提示（vs `create-next-app`） |
| 图片处理 | Python Pillow | 可靠的尺寸检测（vs Claude 直接解析不够稳定） |
| Tailwind | v4 CSS-first | 减少模板文件，符合最新实践 |
| 中文字体 | next/font/google Noto Sans SC | 按需加载，避免大字体文件阻塞 |
| 组件拆分 | 单文件内箭头函数 | 原 Prompt 的多文件方案改为单文件，降低生成复杂度 |

## 7. 成功指标

### Phase 1 MVP

| 指标 | 目标 |
|------|------|
| 端到端可运行 | 生成项目 `npm run dev` 首次编译通过 |
| 手工干预次数 | 平均 ≤ 1 次（理想为 0） |
| 视觉质量 | 每页布局不重复，图片比例正确，动效流畅 |

### Phase 2+ SaaS

| 指标 | 说明 |
|------|------|
| Aha Moment | 用户首次看到静态文本变为流式动效画面 |
| 北极星 | 成功发布/分享的 Web PPT 数量 |
| 产品健康度 | 单页重新生成率（衡量 AI 初次排版成功率） |
