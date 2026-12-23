# Swiss-Grid Layouts & Production Pitfalls

## 1. Seven Verified Magazine Grid Patterns

1. **`.mood-editorial`**: Left tall moodboard (`flex: 1`) + right stacked detail image (`4:3`) and sand curation note card. Both columns align flush at the bottom.
2. **`.layout-architect-split` / `.reverse`**: `0.78fr 1.22fr` asymmetric split pairing a `4:5` or `4:3` render with a `.arch-panel` containing architectural copy and a hairline `.spec-list`.
3. **`.layout-editorial-3col`**: `1fr 1fr 0.92fr` equal-height row pairing two `3:4` detail verticals with a dark textured `.curator-card` (`CURATION NOTES`).
4. **`.layout-asymmetric-wide`**: `1.35fr 0.9fr` pair with unified desktop `height: clamp(320px, 34vw, 460px)` so wide and narrow frames share exact top/bottom edges.
5. **`.layout-swiss-triptych`**: Native CSS Grid (`grid-template-columns: 0.85fr 1.15fr; grid-template-rows: 1fr 1fr`) where `.swiss-tall` spans `grid-row: 1 / 3` (`flex: 1; min-height: 0`), matching two stacked `16:9` renders on the right with zero blank gaps.
6. **`.layout-filmstrip`**: `1.15fr 1fr 1fr` 3-panel horizontal sequence with unified desktop `height: clamp(280px, 28vw, 390px)`.
7. **`.suite-grid` & `.suite-card`**: 2-column elevated cards (`16:10` image + structured `.suite-card-body`).

## 2. Orientation & Mode-to-Layout Matching

Use `orientation` from `assets_manifest.json` (`wide` ratio ≥ 1.65, `landscape` 1.15–1.65, `square` 0.85–1.15, `portrait` < 0.85):

| Incoming Image Mix | Recommended Grid Pattern | Best Presentation Modes |
| --- | --- | --- |
| 1 `portrait` + 2 `wide`/`landscape` | `.layout-swiss-triptych` | 效果图汇报 / 综合提案 |
| 1 `portrait` + 1 `landscape` + curatorial note | `.mood-editorial` | 参考意向 / 情绪板 / 概念PPT |
| 2 `portrait` + 1 note card | `.layout-editorial-3col` | 参考意向 / 局部特写 |
| 1 `wide` + 1 `square`/`portrait` | `.layout-asymmetric-wide` | 效果图汇报 / 概念PPT |
| 3 similar-tone `landscape`/`square` | `.layout-filmstrip` | 情绪板序列 / 空间动线 |
| 1 hero `landscape`/`portrait` + detailed specs | `.layout-architect-split` / `.reverse` | 概念PPT / 效果图单空间讲解 |
| Even count of `landscape` space cards (2/4/6) | `.suite-grid` | 空间总览 / 方案比选 |

## 3. Production Pitfalls & Guards

- **Mobile Text Readability**:
  - Never rely on low-contrast muted stone colors (`#B0A896`) on dark textured backgrounds without a darkening overlay (`linear-gradient(rgba(28, 21, 17, 0.72), rgba(28, 21, 17, 0.78))`).
  - Under `@media (hover: none), (pointer: coarse), (max-width: 820px)`, force `[data-reveal], .split-char { opacity: 1 !important; transform: none !important; transition: none !important; }` so fast mobile scrolling never leaves invisible text, and bump body copy to `15px`.
- **`file://` Offline Safety**:
  - Never use `mask-image: url(...)` on local assets (blocked by `origin: null` CORS). Use inline SVGs or `<img>` for studio logos.
- **Favicon 404 Prevention**:
  - Always include `<link rel="icon" href="data:image/svg+xml,...">` in `<head>` so local HTTP checks never log a `/favicon.ico` 404.
- **Fast-Scroll / Anchor-Jump Reveal Trap**:
  - Always attach a passive `scroll` + `resize` **viewport-scan fallback** (`el.getBoundingClientRect().top < window.innerHeight * 1.05`) so fast scrolling or `#anchor` jumps never leave text stuck at `opacity: 0`.
- **Loader Curtain & Headless Verification**:
  - Guard the opening loader curtain with an 800ms hard fail-safe timeout and support `?noloader=1` in URL query params.
  - Prefer **Node + CDP (`--remote-debugging-port`)** with `?noloader=1` rather than raw `chrome --headless --screenshot` for dual-viewport verification.
