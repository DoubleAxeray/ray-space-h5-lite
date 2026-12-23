# ray-space-h5-lite

> 室内与建筑设计方案 H5 交互汇报生成器（开源免费版 · MIT License）
> Author: **RAYMOND王** (`RAYMONDAIX@outlook.com`)

将任意设计视觉素材（**前期概念 PPT/PDF、参考意向/情绪板、效果图文件夹、纯图片 ZIP 压缩包**）一键转换为**零依赖交互式 H5 网页工程 + 单文件离线打包 HTML**。

## 核心特性（Lite 开源版）

- **全素材通用解包**：支持 `.zip`（兼容 Windows 中文文件夹名）、嵌套文件夹、`.pptx`（提取图片与每页文案）、`.pdf`（提取内嵌 JPEG）及单图混合输入。
- **4 种汇报模式自动适配**：前期概念方案 / 参考意向情绪板 / 效果图汇报 / 综合全案提案。
- **瑞士网格杂志排版**：7 套响应式网格自动匹配横竖图比例，桌面 `1440×900` 与移动 `390×844` 双视口清晰可读。
- **滚轮缩放灯箱**：100%–400% 指针中心缩放、拖拽平移、双击复位、键盘翻页、移动端双指捏合。
- **双份产物交付**：同时输出「标准 H5 网页工程文件夹」与「单文件离线 HTML」，默认直接生成在源效果图/素材目录下。

## Lite 开源版 vs Pro 专业版

| 功能 | Lite（本开源版 · MIT） | Pro（专有完整版） |
| --- | :---: | :---: |
| 通用素材解包（ZIP / 文件夹 / PPTX / PDF） | ✅ | ✅ |
| 4 种汇报模式自动适配 + 7 套瑞士网格 | ✅ | ✅ |
| 滚轮缩放灯箱 + 移动端双指捏合 | ✅ | ✅ |
| 双份交付（标准工程目录 + 单文件离线 HTML） | ✅ | ✅ |
| 真实材质小样提取 + 点击色块切换配色实景图 | — | ✅ |
| 4 合 1 锚定批注工具箱（画笔 / 半透高亮马克笔 / 文字 / 橡皮擦 + PNG/JSON 导出） | — | ✅ |

> 如需 Pro 专业版授权，请联系：`RAYMONDAIX@outlook.com`

## 安装方式

将本仓库克隆或下载后放入你的 AI Agent（Antigravity / WorkBuddy / Claude Code / Cursor 等）的 `skills/ray-space-h5-lite/` 目录即可：

```bash
git clone https://github.com/DoubleAxeray/ray-space-h5-lite.git
pip install Pillow
```

## License

[MIT License](./LICENSE) © 2026 RAYMOND王 `<RAYMONDAIX@outlook.com>`
