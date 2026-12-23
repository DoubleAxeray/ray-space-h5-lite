---
name: ray-space-h5-lite
version: "1.0.0"
author: RAYMOND王
email: RAYMONDAIX@outlook.com
license: MIT
description: >-
  Open-source lite edition for converting interior design or architecture visual bundles —
  concept PPT/PDF decks (前期概念PPT), reference & moodboard image packs (参考意向/情绪板),
  rendering presentations (效果图汇报), or raw image folders/ZIPs — into a zero-dependency
  interactive H5 web presentation and standalone offline HTML bundle with Swiss-grid magazine
  layouts, motion choreography, and a wheel-zoom lightbox.
---

# Ray Space H5 — Lite Edition (Open Source / MIT)

> **Author**: `RAYMOND王` (`RAYMONDAIX@outlook.com`) · **License**: MIT (Free & Open Source)

Build a cohesive, zero-dependency, offline-ready H5 presentation from **any** design asset bundle — pure image ZIP/folder, concept PPTX/PDF, reference/moodboard pack, rendering showcase, or mixed proposal deck.

## Onboarding & Usage Intro (安装完成 / 首次引导)

When this skill has just been installed, or when the user invokes `ray-space-h5-lite` without attaching assets yet, output a concise Chinese usage guide covering:
1. **技能简介**：`ray-space-h5-lite`（开源免费版，MIT 协议，作者：`RAYMOND王` / `RAYMONDAIX@outlook.com`）——将设计素材一键转为零依赖交互式 H5 汇报页（瑞士网格杂志排版 + 滚轮缩放灯箱 + 离线单文件打包）。
2. **请提供以下内容**：
   - **导入效果图 / 素材文件夹（必选）**：效果图文件夹、前期概念 PPT/PDF、参考意向/情绪板图包或任意图片 ZIP 压缩包。
   - **导入公司 / 工作室 Logo（如需）**：支持 PNG / SVG，将自动置入开场幕布、页眉与页脚。
   - **项目基础信息（可选）**：项目名称、副标题、设计师/工作室署名或指定汇报模式（不指定则自动识别）。
3. **默认输出说明**：同时交付 **2 份产物**（① 标准 H5 网页工程文件夹；② 单文件离线打包 HTML），如无特殊说明**默认直接输出到源效果图/素材目录下**。

## Auto-Detected Presentation Modes (4种汇报模式自动适配)

1. **前期概念方案 (`concept`)**：概念 PPTX/PDF 或图文混排 → 保留并润色 `slides_text.json` 叙事结构。
2. **参考意向 / 情绪板 (`moodboard`)**：纯参考图包/情绪板 → 按子文件夹或色调分章，采用 `.mood-editorial` / `.layout-editorial-3col` / `.layout-filmstrip` 杂志网格并自动补全策展短句。
3. **效果图汇报 (`renders`)**：空间效果图 → 全屏英雄图 + 空间 Swiss-Grid 多视角排版 + 滚轮缩放灯箱。
4. **综合全案提案 (`full-proposal`)**：平面图 + 意向参考 + 效果图完整串联。

## 6-Step Execution Workflow

1. **Universal Asset Intake & Manifest Generation**
   - Run [extract_assets.py](./scripts/extract_assets.py) on any combination of inputs (`.zip`, nested folders, `.pptx`, `.pdf`, or individual images):
     ```bash
     python scripts/extract_assets.py --input <bundle.zip|folder|deck.pptx|deck.pdf> --out-dir ./assets
     ```
   - Automatically decodes Windows GBK/UTF-8 Chinese filenames inside ZIPs, preserves subfolder names as chapter `group`s, exports clean ASCII filenames (`g01-001.jpg`), extracts PPTX media + slide text (`slides_text.json`), scans PDF JPEG streams, and writes `assets_manifest.json` (`width`, `height`, `ratio`, `orientation`, `dominant_hex`).
   - **Company / Studio Logo (Optional)**: Embed user-supplied `logo.svg` / `logo.png` using inline SVG or `<img>` (never `mask-image: url(...)` for `file://` compatibility).
2. **Establish Palette & Dual-Layer Scene Themes**
   - Synthesize `styles/tokens.css` (`dark`, `light`, `sand` themes) from the deck or `dominant_hex` in `assets_manifest.json`.
   - Ensure high text contrast on all three themes (dark ink `#F7F4EE` / `#DDD6C9`, light/sand ink `#1D1512` / `#4A3B2E`).
3. **Compose Aspect-Matched Swiss-Grid Layouts & Enrich Copy**
   - Match each image's `orientation` (`wide`/`landscape`/`portrait`/`square`) from `assets_manifest.json` to the 7 verified grid patterns in [Layout & Pitfalls Reference](./references/layout-and-pitfalls.md).
   - Expand terse labels or pure-image folders into concise architectural/curatorial copy.
4. **Wire Zero-Dependency Motion & Wheel-Zoom Lightbox**
   - **Favicon 404 Guard**: Include an inline data-URI SVG `<link rel="icon">` in `<head>` so local HTTP verification logs zero 404s.
   - **Motion & Fail-Safe Reveals**: Opening loader curtain (`html.is-ready` with an 800ms hard fail-safe timeout + `?noloader=1` skip flag), CJK+Latin `[data-split]` stagger, `IntersectionObserver` paired with a passive `scroll`/`resize` viewport-scan fallback so fast scrolling never leaves text invisible, adaptive header theme, and scroll progress bar.
   - **Lightbox**: Mouse wheel zoom (`100%`–`400%` around pointer), drag-to-pan, double-click zoom/reset, keyboard `←`/`→`/`Esc`, and mobile two-finger pinch.
5. **Verify Desktop (`1440×900`) & Mobile (`390×844`)**
   - Run `node --check` on JS files.
   - Serve locally over HTTP with `?noloader=1` and verify via Node + Chrome DevTools Protocol (CDP): 0 console errors, 0 failed network requests, exact grid alignment, mobile readability (`opacity: 1`, body `>= 15px`), and `scrollWidth <= innerWidth`.
6. **Deliver Dual Final Outputs (最终必须同时交付两份 H5 产物)**
   - **默认输出路径**：若无特殊说明，生成的两份产物**直接放在源效果图/素材目录下**（若输入为单个 `.zip`/`.pptx`/`.pdf`，则放在源文件同级目录）。
   - **产物 1 — 标准 H5 网页工程文件夹 (`<project>-h5/`)**：完整网页目录（`index.html`、`styles/`、`scripts/`、`assets/`），适合二次修改与部署至 Netlify (`https://app.netlify.com/drop`) / 静态服务器。
   - **产物 2 — 打包好的单文件离线 H5 (`<project>-standalone.html`)**：运行 [bundle_single_html.py](./scripts/bundle_single_html.py) 将全部 CSS、JS、图片内联为单个离线 `.html` 文件。
