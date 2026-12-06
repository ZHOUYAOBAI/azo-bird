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
| `book.html` | 带回剧场：三个时长档、A/B 两版、演员编制、道具、换装、灯光音效、授权与联系 |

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

## 联系方式

`source/build.py` 顶部的 `CONTACT` 是全站联系方式的唯一真源，填了哪几项，页脚与
`book.html` 的联系卡片就出现哪几项；一项都不填时，两处都退回「作者 GitHub 主页」。

```python
CONTACT = {
    "wechat": "",   # 微信号 / 公众号名
    "email": "",    # 邮箱
    "phone": "",    # 电话
    "org": "",      # 演出或发行单位（如有）
    "note": "来函请注明使用单位、演出场次，以及是否需要改编授权。",
}
```

## 分享卡与海报

| 文件 | 尺寸 | 用途 |
|---|---|---|
| `assets/img/og.jpg` | 1200×630 | 微信、微博、飞书等分享缩略图（`og:image`） |
| `assets/img/poster.jpg` | 1080×1440 | 竖版海报，可打印张贴 |
| `assets/img/qr.png` | 420×420 | 剧本站二维码（海报右下角） |

源文件是 `source/og.html` 与 `source/poster.html`——用站点同一套 token 写的独立页面。
改完用浏览器按 1200×630 / 1080×1440 截图，另存为上面的文件名即可。

## 动效

`assets/js/main.js` 里零依赖实现：滚动进度条、首屏入场、数据条数字滚动、剧照灯箱、
卡片微倾斜、按钮涟漪、返回顶部进度环。播放器在播放时按钮会变成跳动的音柱。
全部动效都尊重 `prefers-reduced-motion`。

## 部署

推送到 `main` 分支后，在 GitHub 仓库 Settings → Pages 选择 "Deploy from a branch" → `main` / root 即可。
