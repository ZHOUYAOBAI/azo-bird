# 阿祖见过的那种鸟 · 儿童剧剧本网站

少儿合唱童话剧《阿祖见过的那种鸟》官方展示站。三幕十场，加序、间场、尾声。
编剧：白耀洲、孙子岚 ｜ 音乐：彭侠颖、白耀洲。全本 v12 ／ 2026-12-06。

## 线上地址

GitHub Pages：`https://ZHOUYAOBAI.github.io/azo-bird/`

## 站点结构

| 页面 | 内容 |
|---|---|
| `index.html` | 首页：剧名、一句话简介、三条线、双版本 |
| `story.html` | 剧情简介、创作说明、写作参数、人物表与人景 |
| `script.html` | 剧本全文：三幕十场带侧边目录逐场阅读 |
| `songs.html` | 十首唱段的完整唱词、声部编制、台下句 |
| `create.html` | 十三则附录：史实、虚构、编排、灯光、生态、Suno 投喂包 |

纯静态站点，零外部依赖（仅 Google Fonts 字体），可直接双击 `index.html` 本地打开。

## 视觉系统

- **tokens.css** 是色彩 / 字体 / 间距 / 圆角的唯一真源，改样式先改这里。
- 配色：稻田金 `#E9A83B` × 秧苗绿 `#4E8C5A` × 天空蓝 `#6FB7C9` × 鹤顶红 `#C7523A`，宣纸米白作底。
- 移动端优先：≤900px 折叠侧边目录、≤640px 汉堡菜单，剧本页支持打印。

## 内容与源文件的关系

- `source/script_full.json` 是从定稿 docx 结构化提取的中间产物，含全部段落与表格。
- `source/build.py` 是站点生成器：`python3 source/build.py` 会重新生成全部五个 HTML 页面。
- 修改剧本后：重新导出 `script_full.json` → 跑 `build.py` → 推送即可。
- 原始 docx 定稿**不入库**（与剧作集其他站点一致的安全约定）。

## 部署

推送到 `main` 分支后，在 GitHub 仓库 Settings → Pages 选择 "Deploy from a branch" → `main` / root 即可。
