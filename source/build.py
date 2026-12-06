# -*- coding: utf-8 -*-
"""把 script_full.json 渲染成《阿祖见过的那种鸟》静态站点。零外部依赖。"""
import json, re, html, os
import scene_art

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BASE, "source", "script_full.json")
DATA = json.load(open(SRC, encoding="utf-8"))
D = {x["i"]: x for x in DATA}

# ---------- 站点信息（改这里，全站生效）----------
SITE = {
    "url": "https://zhouyaobai.github.io/azo-bird/",
    "title": "阿祖见过的那种鸟",
    "og_image": "assets/img/og.jpg",   # 1200×630 分享卡
    "poster": "assets/img/poster.jpg", # 1080×1440 竖版海报
}

# ---------- 联系方式（把空字符串填上，对应条目自动出现）----------
CONTACT = {
    "wechat": "",   # 微信号 / 公众号名
    "email": "",    # 邮箱
    "phone": "",    # 电话
    "org": "",      # 演出或发行单位（如有）
    "note": "来函请注明使用单位、演出场次，以及是否需要改编授权。",
}

def E(s):
    return html.escape(str(s), quote=False)

def p(i):
    x = D.get(i)
    return x["s"] if x and x.get("t") == "p" else ""

def table(i, cls=""):
    x = D.get(i)
    if not x or x.get("t") != "table":
        return ""
    rows = x["rows"]
    if not rows:
        return ""
    out = ['<div class="tbl-wrap"><table class="%s">' % cls]
    out.append("<thead><tr>" + "".join("<th>%s</th>" % E(c) for c in rows[0]) + "</tr></thead>")
    out.append("<tbody>")
    for r in rows[1:]:
        out.append("<tr>" + "".join("<td>%s</td>" % E(c) for c in r) + "</tr>")
    out.append("</tbody></table></div>")
    return "".join(out)

# ---------- 文本行渲染 ----------
RE_SCENE = re.compile(r"^(第[一二三四五六七八九十]+幕|间场|尾声|序)")
RE_DIR = re.compile(r"^【(编排|大屏|提示)")
RE_SONG = re.compile(r"^【唱段")
RE_OBJ = re.compile(r"^【物说")
RE_ACT = re.compile(r"^（[^）]*）$")
RE_END = re.compile(r"^（(幕|剧终)）$")
RE_LINE = re.compile(r"^([\u4e00-\u9fa5A-Za-z·]{1,8})[：:](.*)$")

def render_lines(items, art_points=None):
    """把段落序列渲染为 HTML。用状态机管理唱段卡片的开合。
    art_points: {段落索引: 插画 key}，遍历到该段落前插入对应情节插画。"""
    art_points = art_points or {}
    out = []
    in_song = False
    CUE_START = ("领", "齐", "二声部", "童声", "尾", "前奏", "念白", "引", "主歌", "副歌",
                 "独", "第三遍", "第四遍", "第五遍", "第一遍", "第二遍", "歌队", "间奏", "桥段")

    def close_song():
        nonlocal in_song
        if in_song:
            out.append("</div>")  # 关闭 .song
            in_song = False

    for i in items:
        # 情节节点插画：插在该段落之前（先关唱段，避免图片落进唱段卡里）
        if i in art_points:
            close_song()
            fig = scene_art.render_point(art_points[i], p(i)[:40])
            if fig:
                out.append(fig)

        s = p(i).strip()
        if not s:
            continue

        # 幕落 / 剧终：先关唱段再收尾
        if RE_END.match(s):
            close_song()
            out.append('<div class="scene-end">· 幕 ·</div>')
            continue

        # 场景标题
        if RE_SCENE.match(s) and len(s) < 80:
            close_song()
            out.append('<h2 class="scene-sub">%s</h2>' % E(s))
            continue

        # 唱段开始
        if RE_SONG.match(s):
            close_song()
            mm = re.search(r"《([^》]+)》", s)
            title = mm.group(1) if mm else "唱段"
            out.append('<div class="song"><div class="song-head"><div class="song-tag">♪ 唱段</div><h3>《%s》</h3><div class="song-meta">%s</div></div>' % (E(title), E(s)))
            in_song = True
            continue

        if RE_OBJ.match(s):  # 物说（短段）
            close_song()
            mm = re.search(r"【物说·([^】]+)】", s)
            name = mm.group(1) if mm else "物说"
            out.append('<div class="object-say"><div class="os-title">⌁ 物说 · %s</div><div class="lyric">%s</div></div>' % (E(name), E(s)))
            continue

        if RE_DIR.match(s):  # 编排 / 大屏提示
            close_song()
            out.append('<div class="stage dir">%s</div>' % E(s))
            continue

        if in_song:
            # 唱段内：括号行多为段落提示，其余为唱词
            if RE_ACT.match(s):
                out.append('<div class="cue">%s</div>' % E(s[1:-1]))
            else:
                out.append('<div class="lyric">%s</div>' % E(s))
            continue

        m = RE_LINE.match(s)
        if m:
            out.append('<div class="line"><span class="who">%s：</span>%s</div>' % (E(m.group(1)), E(m.group(2))))
            continue

        if RE_ACT.match(s):
            body = s[1:-1]
            if body.startswith(CUE_START) or "·" in body[:12]:
                out.append('<div class="cue">%s</div>' % E(body))
            else:
                out.append('<div class="stage action">%s</div>' % E(s))
            continue

        out.append('<p>%s</p>' % E(s))

    close_song()
    return "\n".join(out)

# ---------- 页面骨架 ----------
NAV = [
    ("index.html", "首页"), ("story.html", "故事与人物"), ("script.html", "剧本"),
    ("songs.html", "唱段"), ("create.html", "创作与附录"), ("book.html", "带回剧场"),
]

def nav_html(active):
    links = ""
    for f, n in NAV:
        cls = ("on " if f == active else "") + ("nav-cta" if f == "book.html" else "")
        links += '<a href="%s"%s>%s</a>' % (f, (' class="%s"' % cls.strip()) if cls.strip() else "", n)
    return '''<nav class="nav"><div class="nav-in">
  <a class="brand" href="index.html"><svg class="brand-mark" viewBox="0 0 48 48" aria-hidden="true"><circle cx="24" cy="24" r="23" fill="#E9A83B"/><path d="M12 28c6-2 10-8 13-13 1 5 5 8 11 10-4 1-7 4-9 8-2-4-5-6-9-7-2 1-4 1-6 2z" fill="#FFFDF6"/><circle cx="17" cy="17" r="2.4" fill="#C7523A"/></svg>阿祖见过的那种鸟</a>
  <button class="nav-toggle" aria-label="菜单"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 6h18M3 12h18M3 18h18"/></svg></button>
  <div class="nav-links">%s</div>
</div></nav>''' % links

def contact_rows():
    """把填好的联系方式拼成条目；没填的字段不出现。"""
    rows = []
    if CONTACT["wechat"]:
        rows.append(("微信", E(CONTACT["wechat"])))
    if CONTACT["email"]:
        rows.append(("邮箱", '<a href="mailto:%s">%s</a>' % (E(CONTACT["email"]), E(CONTACT["email"]))))
    if CONTACT["phone"]:
        rows.append(("电话", E(CONTACT["phone"])))
    if CONTACT["org"]:
        rows.append(("演出单位", E(CONTACT["org"])))
    return rows

def contact_block(cls="foot-contact"):
    """页脚联系条：一行放不下就换成两行；一项都没填时退回 GitHub 主页。"""
    rows = contact_rows()
    if rows:
        inner = "".join('<div class="fc-item"><span class="fc-k">%s</span><span class="fc-v">%s</span></div>' % (k, v) for k, v in rows)
    else:
        inner = ('<div class="fc-item"><span class="fc-k">联系</span><span class="fc-v">'
                 '<a href="https://github.com/ZHOUYAOBAI" target="_blank" rel="noopener">作者 GitHub 主页</a></span></div>')
    return '<div class="%s">%s</div>' % (cls, inner)

FOOT = '''<footer class="footer"><div class="wrap">
<div class="foot-cta">
  <div class="foot-cta-txt"><strong>要把这台戏带回你的剧场？</strong>
    <span>版本、时长、演员编制、道具、换装与授权，一页说清。</span></div>
  <a class="btn btn-gold" href="book.html">看排演与授权 →</a>
</div>
<div class="footer-in">
  <div><strong>《阿祖见过的那种鸟》</strong><br>少儿合唱童话剧 · 三幕十场 · 云南德宏盈江<br>全本 v12 ／ 2026-12-06</div>
  <div>编剧：白耀洲　孙子岚<br>音乐：彭侠颖　白耀洲<br>CONTACT_NOTE</div>
  <div>适龄 6–12 岁 · 亲子共赏<br>孩子听情节，家长听处境<br>本稿不绑定任何院团、学校或中心</div>
</div>
CONTACT_BLOCK
</div></footer>
<button class="totop" aria-label="返回顶部"><svg class="totop-ring" viewBox="0 0 48 48" aria-hidden="true"><circle class="tr-bg" cx="24" cy="24" r="22"/><circle class="tr-fg" cx="24" cy="24" r="22"/></svg><span class="totop-arrow">↑</span></button>'''

FOOT = FOOT.replace("CONTACT_NOTE", E(CONTACT["note"])).replace("CONTACT_BLOCK", contact_block())

def page(title, active, head, body, desc="", og_title=None):
    url = SITE["url"] + ("" if active == "index.html" else active)
    og_title = og_title or ("%s · %s" % (title, SITE["title"]))
    og_img = SITE["url"] + SITE["og_image"]
    return '''<!DOCTYPE html>
<html lang="zh-CN"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s · 阿祖见过的那种鸟</title>
<meta name="description" content="%s">
<meta property="og:type" content="website">
<meta property="og:site_name" content="《阿祖见过的那种鸟》· 少儿合唱童话剧">
<meta property="og:locale" content="zh_CN">
<meta property="og:url" content="%s">
<meta property="og:title" content="%s">
<meta property="og:description" content="%s">
<meta property="og:image" content="%s">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="《阿祖见过的那种鸟》海报：云南德宏稻田、祖孙与赤颈鹤">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="%s">
<meta name="twitter:description" content="%s">
<meta name="twitter:image" content="%s">
<meta name="theme-color" content="#EEB23E">
<link rel="canonical" href="%s">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="assets/css/style.css">
</head><body>
%s
%s
<main>%s</main>
%s
<script src="assets/js/main.js"></script>
</body></html>''' % (E(title), E(desc), url, E(og_title), E(desc), og_img, E(og_title), E(desc), og_img, url,
                     nav_html(active), head, body, FOOT)

def page_head(kicker, title, desc):
    return '''<header class="page-head"><div class="wrap">
  <div class="kicker">%s</div><h1>%s</h1><p>%s</p>
</div></header>''' % (E(kicker), E(title), E(desc))

# ---------- 首页剧照画廊（点开回到剧本对应场次）----------
def wave(color):
    """区块之间的波浪分隔。颜色取下一块的底色。"""
    return ('<div class="wave" aria-hidden="true" style="color:%s">'
            '<svg viewBox="0 0 1440 46" preserveAspectRatio="none">'
            '<path d="M0 46 L0 22 C 200 6 340 34 560 24 C 760 15 880 30 1080 20 C 1200 14 1320 12 1440 20 L1440 46 Z" fill="currentColor"/>'
            '</svg></div>') % color

GALLERY = [
    ("s1.jpg",  "s1",  "第一幕 · 第一场", "黄昏 · 江湾田埂 —— 她举起破手机，拍一条会动的水"),
    ("s1b.jpg", "s1",  "第一幕 · 第一场", "《比人还高》—— 1958 年，一排红脖子的鸟站在水里，比人还高"),
    ("s4.jpg",  "s4",  "第一幕 · 第四场", "傍晚 · 稻田与竹林 —— 白鹭、水牛、野猪、谷雀，都开口了"),
    ("s7.jpg",  "s7",  "第二幕 · 第七场", "清晨 · 江边有雾 —— 两指捏住羽根，递出去，停三秒"),
    ("s9a.jpg", "s9",  "第三幕 · 第九场", "物说 · 瓶子 —— 七个孩子举空农药瓶当话筒：我们一直在"),
    ("s10.jpg", "s10", "尾声 · 第十场",   "第六年 · 清晨有雾 —— 三只赤颈鹤，落回这片浅水"),
]

def gallery_html():
    items = []
    for i, (fn, anchor, scene, cap) in enumerate(GALLERY):
        items.append('''<a class="gal-item reveal" data-d="%d" href="script.html#%s"
  data-lb="assets/img/%s" data-alt="%s：%s" data-scene="%s" data-cap="%s" data-href="script.html#%s">
<img src="assets/img/%s" alt="%s：%s" loading="lazy" decoding="async">
<span class="gal-cap"><span class="gal-scene">%s</span><span class="gal-text">%s</span></span>
</a>''' % (i % 4, anchor, fn, E(scene), E(cap), E(scene), E(cap), anchor,
           fn, E(scene), E(cap), E(scene), E(cap)))
    return '''<section class="block"><div class="wrap">
  <div class="sec-head"><div class="sec-kicker">THE PICTURE BOOK</div><h2 class="sec-title">十九幅水彩</h2>
    <p class="sec-sub">全剧按绘本画法插画：十一幅场次图，八幅情节图。点任意一幅，回到剧本里它发生的那一场。</p></div>
  <div class="gallery">%s</div>
</div></section>''' % "".join(items)

# ---------- 播放器与首页试听条 ----------
def player_html(src, dur=""):
    return '''<div class="player" data-src="%s">
      <button class="player-btn" type="button" aria-label="播放">
        <svg class="ico-play" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>
        <svg class="ico-pause" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 5h4v14H6zM14 5h4v14h-4z"/></svg>
        <span class="eq" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></span>
      </button>
      <div class="player-main">
        <div class="player-bar"><div class="player-fill"></div><div class="player-knob"></div></div>
        <div class="player-meta"><span class="player-time">0:00</span><span class="player-dur">%s</span></div>
      </div>
    </div>''' % (E(src), E(dur))

def avail_demos():
    return [d for d in DEMOS if os.path.exists(os.path.join(BASE, d[3]))]

def build_listen():
    """首页试听条：音乐剧要先听，点开就响。"""
    demos = avail_demos()
    if not demos:
        return ""
    rows = []
    for num, title, sub, audio, cover, desc, dur, tags in demos:
        rows.append('''<article class="dm-item reveal">
  <div class="dm-cover"><img src="%s" alt="《%s》插画" loading="lazy" decoding="async"><span class="demo-no">DEMO %02d</span></div>
  <div class="dm-info">
    <h3>《%s》</h3>
    <div class="demo-sub">%s</div>
    %s
    <a class="demo-link" href="songs.html#song%d">查看完整唱词 ↓</a>
  </div>
</article>''' % (cover, E(title), num, E(title), E(sub), player_html(audio, dur), num))
    cn = {1: "一", 2: "两", 3: "三", 4: "四", 5: "五"}.get(len(demos), str(len(demos)))
    return '''<section class="block demo-block" id="listen"><div class="wrap">
  <div class="sec-head"><div class="sec-kicker">LISTEN FIRST</div><h2 class="sec-title">先听%s段</h2>
    <p class="sec-sub">音乐剧要先听。一首众生灵、一根白羽毛、一首主题歌——点开就响。</p></div>
  <div class="dm-list">%s</div>
  <p class="dm-more"><a href="songs.html">十首唱段与全部试听 →</a></p>
</div></section>''' % (cn, "".join(rows))

# ============================================================
# 首页
# ============================================================
HERO_ART = '''<svg viewBox="0 0 560 500" role="img" aria-label="夕阳下的稻田，阿祖与孩子守望白鹭飞回">
  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#CFEAF0"/><stop offset=".38" stop-color="#FBF3DD"/>
      <stop offset=".7" stop-color="#FCE3AE"/><stop offset="1" stop-color="#F8D68C"/>
    </linearGradient>
    <radialGradient id="glow">
      <stop offset="0" stop-color="#FFF6D2" stop-opacity=".98"/>
      <stop offset=".45" stop-color="#FCE4A2" stop-opacity=".5"/>
      <stop offset="1" stop-color="#FCE4A2" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="field" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#F2C860"/><stop offset="1" stop-color="#D79F2E"/>
    </linearGradient>
    <linearGradient id="fieldFar" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#D3E2B8"/><stop offset="1" stop-color="#B7CE93"/>
    </linearGradient>
    <clipPath id="frame"><rect width="560" height="500" rx="34"/></clipPath>
  </defs>
  <g clip-path="url(#frame)">
    <rect width="560" height="500" fill="url(#sky)"/>
    <circle cx="372" cy="168" r="158" fill="url(#glow)"/>
    <circle cx="372" cy="168" r="74" fill="#FCE9B8"/>
    <circle cx="372" cy="168" r="61" fill="#F9DA84"/>
    <g fill="#FFFFFF" opacity=".82">
      <ellipse cx="86" cy="112" rx="27" ry="12"/><circle cx="72" cy="106" r="13"/>
      <circle cx="92" cy="100" r="16"/><circle cx="110" cy="108" r="12"/>
      <ellipse cx="470" cy="88" rx="22" ry="10"/><circle cx="458" cy="82" r="11"/><circle cx="478" cy="78" r="13"/>
    </g>
    <path d="M0 296 Q70 244 142 288 Q202 242 272 286 Q342 238 412 284 Q482 246 560 288 L560 360 L0 360Z" fill="#CBDEC6" opacity=".72"/>
    <path d="M0 326 Q92 290 182 324 Q282 288 382 326 Q472 294 560 328 L560 400 L0 400Z" fill="#AECFA8" opacity=".78"/>
    <path d="M0 356 Q140 340 280 356 Q420 372 560 352 L560 500 L0 500Z" fill="url(#fieldFar)"/>
    <g fill="#FFFDF8" opacity=".85">
      <path d="M436 150 q5-11 10 0 q5-9 9 1 q6 2 3 8 q-13 4-22 0 q-5-4 0-9z"/>
      <path d="M478 196 q4-9 8 0 q4-8 8 1 q5 2 2 7 q-11 3-18 0 q-4-3 0-8z"/>
    </g>
    <g>
      <path d="M186 158 C150 126 108 126 70 142 C110 148 144 166 174 180 Z" fill="#FFFEFA" stroke="#E6DFCE" stroke-width="1.5"/>
      <ellipse cx="196" cy="160" rx="29" ry="14" fill="#FFFEFA" transform="rotate(-8 196 160)"/>
      <path d="M176 152 C160 146 150 132 146 118" stroke="#FFFEFA" stroke-width="8" fill="none" stroke-linecap="round"/>
      <circle cx="144" cy="114" r="8" fill="#FFFEFA"/>
      <path d="M137 114 L117 119 L137 121 Z" fill="#E9A83B"/>
      <circle cx="147" cy="107" r="3.4" fill="#D25C42"/>
      <path d="M199 156 C220 118 258 106 296 116 C258 130 228 154 210 174 Z" fill="#FFFEFA" stroke="#E6DFCE" stroke-width="1.5"/>
      <path d="M296 116 C282 121 268 128 256 138 C272 133 286 124 296 116 Z" fill="#3C4C40"/>
      <path d="M216 172 L252 190 M213 177 L244 197" stroke="#E9A83B" stroke-width="2.6" fill="none" stroke-linecap="round"/>
    </g>
    <path d="M0 402 Q140 382 280 402 Q420 422 560 398 L560 500 L0 500Z" fill="url(#field)"/>
    <path d="M0 448 Q160 430 300 450 Q440 470 560 442 L560 500 L0 500Z" fill="#C9932B" opacity=".42"/>
    <g stroke="#B58325" stroke-width="2" opacity=".38" fill="none">
      <path d="M0 424 Q140 406 280 424 Q420 442 560 420"/>
      <path d="M0 468 Q150 450 300 468 Q450 486 560 462"/>
      <path d="M60 500 Q70 440 64 410 M180 500 Q190 436 184 408 M320 500 Q330 440 324 410 M460 500 Q470 438 464 408"/>
    </g>
    <g>
      <rect x="92" y="404" width="72" height="7" rx="3" fill="#8A6A3B"/>
      <path d="M100 411 L96 432 M156 411 L160 432" stroke="#8A6A3B" stroke-width="5" stroke-linecap="round"/>
      <path d="M108 402 Q106 362 128 362 Q150 362 148 402 Z" fill="#4E8C60"/>
      <circle cx="128" cy="350" r="15" fill="#EFC9A0"/>
      <path d="M104 346 Q128 320 152 346 Q128 338 104 346 Z" fill="#D9B77A"/>
      <path d="M118 348 Q128 340 140 348" stroke="#F4F0E4" stroke-width="4" fill="none" stroke-linecap="round"/>
      <path d="M148 402 L152 432" stroke="#D9B77A" stroke-width="4" stroke-linecap="round"/>
      <circle cx="153" cy="432" r="4" fill="#D9B77A"/>
      <path d="M212 406 Q210 352 234 352 Q258 352 256 406 Z" fill="#D25C42"/>
      <circle cx="234" cy="338" r="14" fill="#EFC9A0"/>
      <path d="M220 336 Q234 314 248 336 L250 350 Q238 342 220 346 Z" fill="#2C3B30"/>
      <circle cx="250" cy="326" r="6" fill="#2C3B30"/>
      <path d="M218 366 L202 344" stroke="#EFC9A0" stroke-width="7" stroke-linecap="round"/>
      <rect x="193" y="328" width="15" height="21" rx="3" fill="#2C3B30" transform="rotate(-18 200 338)"/>
      <path d="M226 406 L222 440 M244 406 L250 440" stroke="#3A4A3E" stroke-width="7" stroke-linecap="round"/>
    </g>
    <g fill="none" stroke="#A9761E" stroke-width="2.6" stroke-linecap="round">
      <path d="M26 500 C22 442 34 404 28 366"/>
      <path d="M534 500 C540 446 528 408 536 370"/>
      <path d="M72 500 C68 458 78 428 74 404"/>
    </g>
    <g fill="#EEB23E">
      <ellipse cx="20" cy="400" rx="4.5" ry="11" transform="rotate(-26 20 400)"/>
      <ellipse cx="36" cy="414" rx="4.5" ry="11" transform="rotate(24 36 414)"/>
      <ellipse cx="22" cy="432" rx="4.5" ry="11" transform="rotate(-26 22 432)"/>
      <ellipse cx="540" cy="404" rx="4.5" ry="11" transform="rotate(24 540 404)"/>
      <ellipse cx="526" cy="418" rx="4.5" ry="11" transform="rotate(-24 526 418)"/>
      <ellipse cx="538" cy="436" rx="4.5" ry="11" transform="rotate(24 538 436)"/>
    </g>
    <g fill="#FFF6D2" opacity=".8">
      <circle cx="330" cy="96" r="2.5"/><circle cx="408" cy="70" r="2"/><circle cx="150" cy="76" r="2"/>
      <circle cx="292" cy="228" r="2"/><circle cx="498" cy="250" r="2.5"/>
    </g>
  </g>
</svg>'''

def build_index():
    st = '''<div class="stats"><div class="stat"><div class="n">3<small> 幕</small></div><div class="l">十场 · 加序与尾声</div></div>
<div class="stat"><div class="n">10<small> 首</small></div><div class="l">原创童声作品</div></div>
<div class="stat"><div class="n">46–56<small> 人</small></div><div class="l">A 本全儿童版</div></div>
<div class="stat"><div class="n">72<small> 分钟</small></div><div class="l">完整版首演</div></div></div>'''

    hero = '''<section class="hero hero-cover">
  <div class="hero-cover-art"><img src="assets/img/hero.jpg" alt="云南德宏傣家竹楼与夕阳稻田，祖孙剪影与归来的赤颈鹤" loading="eager" decoding="async"></div>
  <div class="hero-cover-shade"></div>
  <div class="hero-flyers" aria-hidden="true">
    <span class="flyer f1"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M2 13c3-6 7-6 10 0 3-6 7-6 10 0"/></svg></span>
    <span class="flyer f2"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M2 13c3-6 7-6 10 0 3-6 7-6 10 0"/></svg></span>
    <span class="flyer f3"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M2 13c3-6 7-6 10 0 3-6 7-6 10 0"/></svg></span>
  </div>
  <div class="wrap hero-cover-in">
    <div class="eyebrow"><svg class="bird" viewBox="0 0 24 24" fill="#D25C42" aria-hidden="true"><path d="M2 13q5-7 10 0 5-7 10 0-6 2-10 0-4 2-10 0z"/></svg>少儿合唱童话剧 · 云南德宏盈江</div>
    <h1>阿祖见过的<br><span class="mark">那种鸟</span></h1>
    <p class="lede">老人的一根羽毛被鉴定成白鹭的，全村都说他编了一辈子。<br>他的曾孙女不信，<strong>用一季稻田，去等一种四十年没人见过的鸟。</strong></p>
    <div class="hero-cta"><a class="btn btn-primary" href="story.html">走进这个故事 →</a><a class="btn btn-ghost" href="script.html">阅读剧本</a><span class="hero-note">编剧 白耀洲 · 孙子岚 ／ 音乐 彭侠颖 · 白耀洲</span></div>
  </div>
  <div class="hero-scroll" aria-hidden="true"><span class="hs-line"></span>往下看</div>
</section>'''

    three = '''<section class="block"><div class="wrap">
  <div class="sec-head"><div class="sec-kicker">THE THREE THREADS</div><h2 class="sec-title">一部剧，三条线</h2><p class="sec-sub">孩子听情节，家长听处境。三条线并行，谁都不掉队。</p></div>
  <div class="grid grid-3">
    <div class="card line-card"><div class="icon-badge"><svg viewBox="0 0 24 24" fill="none" stroke="#C9861B" stroke-width="2"><circle cx="12" cy="7" r="3.5"/><path d="M5 21v-3a7 7 0 0114 0v3"/></svg></div><div class="num">01 · 行动线</div><h3>孩子是主角</h3><p>要拍、要录、要守、要算账、要留下这一季稻——全剧每一步都由孩子走。老人只提供一句话，大人只提供困难。</p></div>
    <div class="card line-card"><div class="icon-badge green"><svg viewBox="0 0 24 24" fill="none" stroke="#4E8C5A" stroke-width="2"><path d="M12 21V9M12 9C7 9 5 6 5 3c5 0 7 3 7 6zM12 13c5 0 7-3 7-6-5 0-7 3-7 6z"/></svg></div><div class="num">02 · 因果线</div><h3>田里的名单</h3><p>不是口号，是一条能数的链子：水浅了，蛙就没了；蛙没了，虫就多了；虫多了，白鹭还留得住，赤颈鹤留不住。全剧出现七次。</p></div>
    <div class="card line-card"><div class="icon-badge sky"><svg viewBox="0 0 24 24" fill="none" stroke="#3E8FA6" stroke-width="2"><path d="M4 12c3-4 5 4 8 0s5 4 8 0M4 17c3-4 5 4 8 0s5 4 8 0"/></svg></div><div class="num">03 · 趣味线</div><h3>物会说话</h3><p>水、泥鳅、瓶子、稻子全都自己开口，全由孩子演。孩子演东西比演人放得开，观众也最容易笑。</p></div>
  </div>
</div></section>'''

    green = '''<section class="block green"><div class="wrap">
  <div class="sec-head"><div class="sec-kicker">THE STORY</div><h2 class="sec-title">一个关于"我见过"的故事</h2></div>
  <p class="quote"><span class="q-l">"羽毛是白鹭的，我见过的是红脖子的。</span><span class="q-l"><span class="em">这两件事都在。</span>你们要哪一个，我不管，我两个都有。"</span></p>
  <div class="quote-by">—— 阿祖，八十四岁</div>
  <div style="text-align:center;margin-top:var(--s12)"><a class="btn btn-primary" style="background:var(--gold);color:#26332C" href="story.html">读完整的故事 →</a></div>
</div></section>'''

    versions = '''<section class="block tint">%s<div class="wrap">
  <div class="sec-head"><div class="sec-kicker">TWO VERSIONS · ONE SCRIPT</div><h2 class="sec-title">两个版本，同一剧本</h2><p class="sec-sub">两条线、十首歌、所有场次、所有编排，两版完全一致。排完一版，另一版只需换六个人和两周排练。</p></div>
  <div class="version">
    <div class="v a"><div class="tag">A 本 · 全儿童版</div><h3>所有角色都由孩子扮演</h3><p>八十四岁的阿祖、六十一岁的爷爷、四十五岁的收购商、一棵树、一片水、一场雾——全是孩子。46–56 人。不求模仿得像，求演得真。</p></div>
    <div class="v b"><div class="tag">B 本 · 成人同台版</div><h3>老人与成人由成人演员扮演</h3><p>阿祖、岩相、岩帅、村主任、坤叔、老董六角改由成人扮演（各 1 人），孩子仍演孩子、动物与自然。约 40 人。不重写剧本，只换六个位置。</p></div>
  </div>
</div></section>''' % wave("#FBF4E3")

    cta = '''<section class="block"><div class="wrap" style="text-align:center">
  <div class="sec-kicker">EXPLORE</div><h2 class="sec-title">接下来看什么</h2>
  <div class="grid explore-grid" style="margin-top:var(--s10)">
    <a class="card" href="story.html"><h3>故事与人物</h3><p>剧情梗概、人物小传、写作参数</p></a>
    <a class="card" href="script.html"><h3>剧本全文</h3><p>三幕十场，带目录逐场阅读</p></a>
    <a class="card" href="songs.html"><h3>十首唱段</h3><p>完整唱词、声部编制、台下句</p></a>
    <a class="card" href="create.html"><h3>创作与附录</h3><p>史实、编排、灯光、生态线索</p></a>
    <a class="card card-cta" href="book.html"><h3>带回剧场</h3><p>版本、编制、道具、授权与联系</p></a>
  </div>
</div></section>'''

    band = '''<section class="block band-cta">%s<div class="wrap"><div class="band-cta-in">
  <div class="band-cta-txt">
    <div class="sec-kicker">BRING IT HOME</div>
    <h2 class="sec-title">这台戏，可以是你们的</h2>
    <p class="sec-sub">少年宫、学校、儿童剧团、专业院团——两种演出版本、三个时长档、一套能照着做的排练方法书。该说明白的，都写在同一页上。</p>
  </div>
  <div class="band-cta-btns">
    <a class="btn btn-primary" href="book.html">带回我的剧场 →</a>
    <a class="btn btn-ghost" href="script.html">先读剧本</a>
  </div>
</div></div></section>''' % wave("#2E6642")

    body = hero + st + three + green + versions + build_listen() + gallery_html() + band + cta
    return page("首页", "index.html", "", body,
                "少儿合唱童话剧《阿祖见过的那种鸟》官方站：用一季稻田，等一种四十年没人见过的鸟。",
                og_title="阿祖见过的那种鸟 · 少儿合唱童话剧")

# ============================================================
# 故事与人物
# ============================================================
def build_story():
    synopsis = "".join("<p>%s</p>" % E(p(i)) for i in range(14, 41) if p(i).strip())
    threads = "".join("<p>%s</p>" % E(p(i)) for i in range(46, 50) if p(i).strip())
    creation = "".join("<p>%s</p>" % E(p(i)) for i in range(51, 58) if p(i).strip())

    cast_rows = D[63]["rows"][1:]
    cast_cards = []
    for r in cast_rows:
        name, age, who, ident, act, voice, want = (r + [""] * 7)[:7]
        kind = "kid" if "小学" in who else ("animal" if name in ("白鹭老爹", "水牛阿崩", "野猪一家", "谷雀", "秧鸡") else "")
        cast_cards.append('''<div class="cast %s"><div class="nm">%s<span class="age">%s 岁</span></div><div class="role">%s</div>
<dl><dt>谁演</dt><dd>%s</dd><dt>一个动作</dt><dd>%s</dd><dt>一个声音</dt><dd>%s</dd><dt>一个欲望</dt><dd>%s</dd></dl></div>''' %
            (kind, E(name), E(age), E(ident), E(who), E(act), E(voice), E(want)))

    body = page_head("STORY & CAST", "故事与人物", " storytelling 从一句话开始：她要替阿祖证明。")
    body += '''<section class="block"><div class="wrap-narrow prose">
  <h2>一句话简介</h2><p class="lead">%s</p>
  <h2>剧情简介</h2>%s
  <h2>这部剧的两条线</h2>%s
  <div class="hint">"田里的名单"从第三场开始列，列到第九场贴到竹竿上。少一样划一样，剩几样，观众自己数。</div>
  <h2>创作说明：孩子是主线</h2>%s
</div></section>''' % (E(p(12)), synopsis, threads, creation)

    body += '''<section class="block tint"><div class="wrap">
  <div class="sec-head"><div class="sec-kicker">WRITING PARAMETERS</div><h2 class="sec-title">写作参数卡</h2><p class="sec-sub">内部用，交付前一页。</p></div>
  %s
</div></section>''' % table(59)

    body += '''<section class="block"><div class="wrap">
  <div class="sec-head"><div class="sec-kicker">CHARACTERS</div><h2 class="sec-title">人物表</h2><p class="sec-sub">下表"年龄"是角色年龄，不是演员年龄。所有角色均由孩子扮演。</p></div>
  %s
  <p style="font-size:13px;color:var(--ink-3);margin:0 0 var(--s8)">%s</p>
  <div class="cast-grid">%s</div>
</div></section>''' % (table(63), E(p(65)), "".join(cast_cards))

    body += '''<section class="block tint"><div class="wrap">
  <div class="sec-head"><div class="sec-kicker">SCENERY AS CHARACTER</div><h2 class="sec-title">人景 · 森林与田，也由孩子演</h2></div>
  %s
</div></section>''' % table(67)
    return page("故事与人物", "story.html", "", body, "《阿祖见过的那种鸟》剧情梗概、创作说明与完整人物表。")

# ============================================================
# 剧本全文
# ============================================================
SCENES = [
    ("第一幕 · 第一场", "s1", 70, 148), ("第一幕 · 第二场", "s2", 149, 216),
    ("第一幕 · 第三场", "s3", 217, 313), ("第一幕 · 第四场", "s4", 314, 454),
    ("第二幕 · 第五场", "s5", 455, 516), ("第二幕 · 第六场", "s6", 517, 606),
    ("第二幕 · 第七场", "s7", 607, 690), ("第三幕 · 第八场", "s8", 691, 835),
    ("第三幕 · 第九场", "s9", 836, 1015), ("间场", "si", 1016, 1030),
    ("尾声 · 第十场", "s10", 1031, 1113),
]

def build_script():
    toc = ['<aside class="toc"><h4>目录 · 场次</h4>']
    toc.append('<a href="#top">序 · 故事梗概</a>')
    toc.append('<a href="#s1" class="act">第一幕</a>')
    for name, sid, lo, hi in SCENES[:4]:
        toc.append('<a href="#%s">%s</a>' % (sid, name.split("·")[-1].strip()))
    toc.append('<a href="#s5" class="act">第二幕</a>')
    for name, sid, lo, hi in SCENES[4:7]:
        toc.append('<a href="#%s">%s</a>' % (sid, name.split("·")[-1].strip()))
    toc.append('<a href="#s8" class="act">第三幕</a>')
    for name, sid, lo, hi in SCENES[7:]:
        toc.append('<a href="#%s">%s</a>' % (sid, name))
    toc.append('</aside>')

    # 正文情节节点插画：段落索引 -> 插画 key（索引对应剧本原文段落）
    POINT_AT = {
        76: "s1a",    # 物说·水 + 竹筒
        110: "s1b",   # 《比人还高》1958 一排鹤
        151: "s2a",   # 坤叔弹纸、岩帅数稻粒
        280: "s3a",   # 物说·泥鳅 + 跳格子
        783: "s8a",   # 《不收》象脚鼓
        848: "s9a",   # 物说·瓶子
        922: "s9b",   # 红外糊照片
        1061: "s10a", # 举牌归来
    }

    scene_html = []
    for name, sid, lo, hi in SCENES:
        title = p(lo)
        items = [i for i in range(lo, hi + 1) if i in D]
        body_items = [i for i in items if i != lo]
        art = scene_art.render(sid, name)
        pts = {k: v for k, v in POINT_AT.items() if lo <= k <= hi}
        scene_html.append('''<article class="scene" id="%s"><div class="scene-head"><div class="act-label">%s</div><h2>%s</h2></div>
%s
%s
</article>''' % (sid, E(name), E(title), art, render_lines(body_items, pts)))

    body = page_head("THE SCRIPT", "剧本全文", "三幕十场，加序、间场、尾声。全本 v12 ／ 2026-12-06。")
    body += '''<section class="block"><div class="wrap"><div class="script-layout">
%s
<div>
<article class="scene" id="top"><div class="scene-head"><div class="act-label">OPENING</div><h2>一句话简介</h2></div>
<p class="lead">%s</p>
<p style="color:var(--ink-3);font-size:14px">体裁：少儿合唱童话剧。三幕，加序、间场、尾声<br>适龄：6–12 岁，亲子共赏（双层台词：孩子听情节，家长听处境）<br>时长：72 分钟（完整版）／60 分钟（巡演版）／36 分钟（校园教学版）</p>
</article>
%s
<div class="scene-end" style="font-size:18px;color:var(--crane)">· 剧终 ·</div>
</div>
</div></div></section>''' % ("".join(toc), E(p(12)), "\n".join(scene_html))
    return page("剧本全文", "script.html", "", body, "《阿祖见过的那种鸟》完整剧本：三幕十场，逐场阅读。")

# ============================================================
# 歌曲展示栏（demo 试听）——数据驱动，以后加 demo 只需在列表加一条
# 字段：曲号 / 歌名 / 副题 / 音频文件 / 封面图 / 简介 / 时长(可留空自动读) / 标签
DEMOS = [
    (4, "田里的名字", "生灵组曲 · 可分可合",
     "assets/audio/song04-tianlide-mingzi.mp3", "assets/img/s4.jpg",
     "白鹭、水牛、野猪、谷雀……田里的每一样，都有自己的名字和声音。八个生灵段，每段四句领唱加一句四字齐唱，段间拟声层叠。",
     "2:06", ["少儿合唱", "生灵组曲", "四字齐唱"]),
    (6, "一根白羽毛", "全剧唯一的抒情歌 · 独唱＋童声哼鸣",
     "assets/audio/song06-yigen-baimaoyu.mp3", "assets/img/song06-feather.jpg",
     "它轻，轻得像没有。玉罕把一根攥了六十五年的白羽毛举起来对着光，太阳从它里面走，走完了，它还是白的。全剧唯一没有台下句的一首——太轻，不许跟。",
     "1:47", ["独唱", "童声哼鸣", "3/4 很慢"]),
    (10, "阿祖见过的那种鸟", "主题歌 · 领＋齐＋三声部",
     "assets/audio/song10-azujian-guo-de-nazhongniao.mp3", "assets/img/song10-theme.jpg",
     "比人还高，脖子是红的，叫起来像牛角。玉罕举起竹筒教全场吹两声，三只赤颈鹤回头应了两声——往后谁再问我，我说：我看见了。",
     "2:24", ["主题歌", "三声部合唱", "全场互动"]),
]

def build_demos():
    """生成歌曲展示栏 HTML；无 demo 时返回空串。"""
    cards = []
    for num, title, sub, audio, cover, desc, dur, tags in DEMOS:
        if not os.path.exists(os.path.join(BASE, audio)):
            continue
        tag_html = "".join('<span class="demo-tag">%s</span>' % E(t) for t in tags)
        cards.append('''<article class="demo-card reveal">
  <div class="demo-cover"><img src="%s" alt="《%s》水彩插画" loading="eager" decoding="async">
    <span class="demo-no">DEMO %02d</span></div>
  <div class="demo-info">
    <div class="demo-kicker">♪ 原创歌曲试听</div>
    <h3>《%s》</h3>
    <div class="demo-sub">%s</div>
    <p class="demo-desc">%s</p>
    <div class="demo-tags">%s</div>
    %s
    <a class="demo-link" href="#song%d">查看完整唱词 ↓</a>
  </div>
</article>''' % (cover, E(title), num, E(title), E(sub), E(desc), tag_html, player_html(audio, dur), num))
    if not cards:
        return ""
    return '''<section class="block demo-block" id="demo"><div class="wrap">
  <div class="sec-head"><div class="sec-kicker">LISTEN</div><h2 class="sec-title">歌曲展示栏</h2>
    <p class="sec-sub">原创 demo 试听。点播放，听这个故事里的名字与羽毛，一声一声被叫出来。</p></div>
  <div class="demo-list">%s</div>
</div></section>''' % "\n".join(cards)

# 唱段
# ============================================================
SONGS = [
    (1, "比人还高", 110, 148), (2, "四十年", 183, 216), (3, "四十年是多少天", 223, 313),
    (4, "田里的名字", 346, 454), (5, "夜守", 469, 516), (6, "一根白羽毛", 672, 690),
    (7, "不收", 783, 835), (8, "等一季", 859, 948), (9, "号角", 986, 1015),
    (10, "阿祖见过的那种鸟", 1076, 1113),
]

def build_songs():
    meta = {r[1]: r for r in D[1116]["rows"][1:]}
    items = []
    for num, title, lo, hi in SONGS:
        key = "《%s》" % title
        row = meta.get(key, meta.get(key.replace("（生灵组曲·八段）", ""), ["", "", "", "", "", "", "", ""]))
        audience = row[5] if len(row) > 5 else ""
        voice = row[3] if len(row) > 3 else ""
        method = row[4] if len(row) > 4 else ""
        beat = row[6] if len(row) > 6 else ""
        rhyme = row[7] if len(row) > 7 else ""

        lyr = []
        for i in range(lo, hi + 1):
            s = p(i).strip()
            if not s:
                continue
            if RE_SONG.match(s) or RE_END.match(s) or RE_SCENE.match(s):
                continue
            if RE_DIR.match(s) or RE_OBJ.match(s):
                continue
            m = RE_LINE.match(s)
            if m and "：" in s[:12]:
                lyr.append('<div class="cue">%s</div>' % E(s))
                continue
            if RE_ACT.match(s):
                body = s[1:-1]
                lyr.append('<div class="cue">%s</div>' % E(body))
            elif s.startswith(("（", "(")):
                lyr.append('<div class="cue">%s</div>' % E(s))
            else:
                lyr.append('<div class="lyric">%s</div>' % E(s))

        aud = ('<div class="audience">台下句 · %s</div>' % E(audience)) if audience and "无" not in audience else ""
        demo_ids = [d[0] for d in DEMOS if os.path.exists(os.path.join(BASE, d[3]))]
        listen = ('<a class="song-listen" href="#demo">♪ 试听 demo</a>') if num in demo_ids else ""
        items.append('''<article class="song-item" id="song%d"><div class="idx">%02d</div><div>
<h3>《%s》%s</h3><div class="meta">%s ｜ %s ｜ %s%s</div>
%s
<div class="lyrics-box">%s</div>
<details class="more"><summary>编制与合唱手段</summary><pre>声部编制：%s
合唱手段：%s
拍／速：%s　韵：%s</pre></details>
</div></article>''' % (num, num, E(title), listen, E(voice), E(beat), E(rhyme), E(row[2] if len(row) > 2 else ""), aud, "\n".join(lyr), E(voice), E(method), E(beat), E(rhyme)))

    body = page_head("THE SONGS", "十首唱段", "10 首原创童声作品。其中第 4 首为可分可合的《生灵组曲》，内含八个生灵段。")
    demos = build_demos()
    body += demos
    body += '''<section class="block"><div class="wrap">
  <div class="prose"><div class="hint">%s</div><div class="hint">%s</div></div>
  <div class="sec-head" style="margin-top:var(--s12)"><div class="sec-kicker">OVERVIEW</div><h2 class="sec-title">唱段总表</h2></div>
  %s
  <div class="sec-head" style="margin-top:var(--s16)"><div class="sec-kicker">LYRICS</div><h2 class="sec-title">完整唱词</h2><p class="sec-sub"> slate 句为段落提示，居中大字为唱词。台下句是给全场观众合唱的机会。</p></div>
  <div class="song-list">%s</div>
</div></section>''' % (E(p(1115)), E(p(1119)), table(1116), "\n".join(items))
    body += '''<section class="block tint"><div class="wrap">
  <div class="sec-head"><div class="sec-kicker">SINGABILITY</div><h2 class="sec-title">「朗朗上口」检查表</h2><p class="sec-sub">改稿时照这个砍。</p></div>
  %s
  <div class="prose" style="margin-top:var(--s8)">%s</div>
</div></section>''' % (table(1288), "".join("<p>%s</p>" % E(p(i)) for i in range(1290, 1295) if p(i).strip()))
    body += '''<section class="block"><div class="wrap">
  <div class="sec-head"><div class="sec-kicker">FOR COMPOSERS</div><h2 class="sec-title">附录十 · 合唱写作原则</h2></div>
  %s
</div></section>''' % table(1255)
    return page("唱段", "songs.html", "", body, "《阿祖见过的那种鸟》十首唱段的完整唱词、声部编制与台下句。")

# ============================================================
# 创作与附录
# ============================================================
APPENDIX = [
    ("附录一", "十首唱段：编制、手段、台下句", 1114, [1115, 1116, 1118, 1119]),
    ("附录二", "可删与可加", 1120, []),
    ("附录三", "时长核定", 1128, []),
    ("附录四", "史实与虚构", 1136, []),
    ("附录五", "舞蹈与场面编排", 1162, list(range(1163, 1184))),
    ("附录六", "灯光与音效 Cue（简表）", 1184, []),
    ("附录七", "角色与演员对应（A 本全儿童／B 本成人同台）", 1187, []),
    ("附录八", "三种扮演方法", 1204, list(range(1205, 1227))),
    ("附录九", "生态线索表（导演与舞美照此做）", 1227, []),
    ("附录十", "合唱写作原则（给作曲与指挥）", 1242, list(range(1243, 1267))),
    ("附录十一", "全场调动与趣味设计", 1267, []),
    ("附录十二", "「朗朗上口」检查表", 1286, list(range(1287, 1295))),
    ("附录十三", "Suno 投喂包（十首加三段，照抄即可）", 1295, list(range(1296, 1341))),
]

def build_create():
    """按每个附录标题的索引切出独占区间，避免相邻附录互相吞并表格。"""
    acc = []
    for k, (tag, name, idx, _) in enumerate(APPENDIX):
        end = APPENDIX[k + 1][2] if k + 1 < len(APPENDIX) else max(D) + 1
        parts = []
        for j in range(idx + 1, end):
            x = D.get(j)
            if not x:
                continue
            if x.get("t") == "table":
                parts.append(table(j))
            elif x["s"].strip():
                s = x["s"].strip()
                # Suno 投喂包：Style / 结构 两行用等宽块，避免表格化丢失
                if s.startswith(("Style：", "结构：")):
                    parts.append('<div class="cue" style="text-align:left">%s</div>' % E(s))
                else:
                    parts.append("<p>%s</p>" % E(s))
        acc.append('<details><summary>%s · %s</summary><div class="acc-body">%s</div></details>' % (E(tag), E(name), "\n".join(parts)))

    body = page_head("CREATION & APPENDICES", "创作与附录", "从史实依据到排练方法，一份能真正拿去排的剧本。")
    body += '''<section class="block"><div class="wrap">
  <div class="sec-head"><div class="sec-kicker">ABOUT THE WORK</div><h2 class="sec-title">写在最后</h2><p class="sec-sub">一个老人的记忆，一件孩子要做完的事，一片要等回来的浅水。</p></div>
  <div class="grid grid-3">
    <div class="card"><div class="num">史料</div><h3>有出处</h3><p>赤颈鹤 1758 年被描述，1986 年中国境内最后一次记录，2021 年列为区域灭绝，2024 年 12 月德宏繁育基地开工——附录四逐条列明出处。</p></div>
    <div class="card"><div class="num">虚构</div><h3>有边界</h3><p>人物、江湾、羽毛、价格全为虚构，并逐条标注。真实与虚构分得清，才敢让孩子站在台上说"我见过"。</p></div>
    <div class="card"><div class="num">方法</div><h3>可执行</h3><p>十三种附录覆盖编排、道具、灯光、音效、生态线索、扮演方法、全场调动与改词规矩——排练时照着做就行。</p></div>
  </div>
  <div class="credits">
    <div class="credit"><div class="role">编剧 · WRITTEN BY</div><div class="nm">白耀洲　孙子岚</div></div>
    <div class="credit"><div class="role">音乐 · MUSIC BY</div><div class="nm">彭侠颖　白耀洲</div></div>
    <div class="credit"><div class="role">版本 · VERSION</div><div class="nm">全本 v12</div></div>
  </div>
</div></section>'''
    body += '''<section class="block tint"><div class="wrap">
  <div class="sec-head"><div class="sec-kicker">APPENDICES 01—13</div><h2 class="sec-title">全部附录</h2><p class="sec-sub">点击展开。给导演、作曲、舞美与排练者的一整套说明。</p></div>
  <div class="acc">%s</div>
</div></section>''' % "\n".join(acc)
    return page("创作与附录", "create.html", "", body, "《阿祖见过的那种鸟》创作附录：史实、虚构、编排、灯光、生态线索。")

# ============================================================
favicon = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48"><circle cx="24" cy="24" r="23" fill="#E9A83B"/><path d="M12 28c6-2 10-8 13-13 1 5 5 8 11 10-4 1-7 4-9 8-2-4-5-6-9-7-2 1-4 1-6 2z" fill="#FFFDF6"/><circle cx="17" cy="17" r="2.4" fill="#C7523A"/></svg>'''

os.makedirs(os.path.join(BASE, "assets"), exist_ok=True)
open(os.path.join(BASE, "assets", "favicon.svg"), "w", encoding="utf-8").write(favicon)

def contact_card():
    """联系与授权卡片。页脚放简版，这里放完整版。"""
    rows = contact_rows()
    if rows:
        inner = "".join('<div class="cc-item"><span class="cc-k">%s</span><span class="cc-v">%s</span></div>' % (k, v) for k, v in rows)
    else:
        inner = ('<div class="cc-item"><span class="cc-k">联系</span><span class="cc-v">'
                 '<a href="https://github.com/ZHOUYAOBAI" target="_blank" rel="noopener">作者 GitHub 主页</a></span></div>')
    return '''<div class="contact-card">
  <div class="cc-head"><div class="sec-kicker">CONTACT &amp; RIGHTS</div><h2>联系与授权</h2></div>
  <div class="cc-rows">%s</div>
  <p class="cc-note">%s</p>
  <div class="cc-btns">
    <a class="btn btn-primary" href="script.html">先读完整剧本</a>
    <a class="btn btn-ghost" href="create.html">看附录十三则</a>
  </div>
  <p class="cc-fine">本稿不绑定任何院团、学校或中心。授权与改编事宜一事一议，来函说明使用单位与演出场次即可。</p>
</div>''' % (inner, E(CONTACT["note"]))

def build_book():
    body = page_head("STAGE & RIGHTS", "把这台戏带回你的剧场",
                     "版本、时长、演员编制、道具、换装与授权——一页说清，不留悬念。")

    body += '''<section class="block"><div class="wrap">
  <div class="sec-head"><div class="sec-kicker">THREE EDITIONS</div><h2 class="sec-title">三个时长档</h2>
    <p class="sec-sub">剧本不只给一个长度。场地、申报口径、经费都不同，落点就得不同——三种都排得出来。</p></div>
  <div class="version version3">
    <div class="v a"><div class="tag">完整版</div><h3>72–76 分钟</h3><p>全三幕十场，含间场 2′30″。首演与对外演出的标准形态。按台本估：念白与舞台提示约 6 100 字，十首唱段按排练实测计，换景与静场 7 分钟，尾声大屏段 6 分钟。</p></div>
    <div class="v b"><div class="tag">巡演版</div><h3>60–64 分钟</h3><p>按“七刀”顺序裁，落点 60′00″–64′00″，间场不动。七刀互不牵连，各刀省下的时间见表内。改词、删场、换版本，都不重写剧本。</p></div>
    <div class="v c"><div class="tag">校园单幕教学版</div><h3>25 分钟</h3><p>删第四场动物整场，保留白鹭老爹一段，其余压缩为谷雀传话 40 秒。尾声大屏三级可降为不上屏，无投影场地也能演。</p></div>
  </div>
</div></section>'''

    body += '''<section class="block tint"><div class="wrap">
  <div class="sec-head"><div class="sec-kicker">CUT DOWN TO 60′</div><h2 class="sec-title">七刀</h2>
    <p class="sec-sub">按顺序动这七刀，各刀互不牵连；不要动的五处也一并列在下面。</p></div>
  %s
  <div class="hint">不要动的五处：第九场阿祖吹竹筒后的空场、间场（六年）、第九场老董那句“中国境内，没有了”、第七场阿祖那句“这两件事都在”、尾声那把竹凳。</div>
</div></section>''' % table(1132)

    body += '''<section class="block"><div class="wrap">
  <div class="sec-head"><div class="sec-kicker">TWO VERSIONS · ONE SCRIPT</div><h2 class="sec-title">A 本与 B 本</h2>
    <p class="sec-sub">两条线、十首歌、所有场次、所有编排，两版完全一致。排完一版，另一版只需换六个人和两周排练。</p></div>
  %s
</div></section>''' % table(42)

    body += '''<section class="block tint"><div class="wrap">
  <div class="sec-head"><div class="sec-kicker">CASTING</div><h2 class="sec-title">演员编制</h2>
    <p class="sec-sub">A 本 46–56 人全部由孩子扮演；B 本只把六个成人角色换成成人演员，其余不动。</p></div>
  %s
  <div class="sec-head" style="margin-top:var(--s12)"><h3 class="sub-title">A 本九人主表与兼任</h3></div>
  %s
  <div class="sec-head" style="margin-top:var(--s12)"><h3 class="sub-title">六个成人角色的分寸</h3>
    <p class="sec-sub">这一栏是整部剧的难处所在。演法不对，人物就塌。</p></div>
  %s
</div></section>''' % (table(1189), table(1193), table(1196))

    body += '''<section class="block"><div class="wrap">
  <div class="sec-head"><div class="sec-kicker">STAGING</div><h2 class="sec-title">场面编排与排练量</h2>
    <p class="sec-sub">十一个段落的动作要点与“几次课”的排练量。右列可直接当排课表用。</p></div>
  %s
</div></section>''' % table(1170)

    body += '''<section class="block tint"><div class="wrap">
  <div class="sec-head"><div class="sec-kicker">PROPS &amp; TURNS</div><h2 class="sec-title">道具与换装</h2>
    <p class="sec-sub">七项道具，全部低成本自制；四次换装都在 30–90 秒内完成，且都是“只加一件”，不换衣不下场。</p></div>
  %s
  <div class="sec-head" style="margin-top:var(--s12)"><h3 class="sub-title">换装与转场时间</h3></div>
  %s
</div></section>''' % (table(1233), table(1201))

    body += '''<section class="block"><div class="wrap">
  <div class="sec-head"><div class="sec-kicker">LIGHT &amp; SOUND</div><h2 class="sec-title">灯光与音效 Cue</h2>
    <p class="sec-sub">九个光位、七个音效点，简表一份。有投影就上投影，没有也不塌。</p></div>
  <details class="more"><summary>展开 Cue 简表</summary>%s</details>
</div></section>''' % table(1185)

    body += '''<section class="block tint"><div class="wrap">
  <div class="sec-head"><div class="sec-kicker">HOW TO START</div><h2 class="sec-title">三步开排</h2></div>
  <div class="grid grid-3">
    <div class="card"><div class="num">第一步</div><h3>要本子</h3><p>先读剧本全文与唱段页。完整的台本、人物表、道具与灯光 cue 都在站内，版权稿与排练手册来函索取。</p></div>
    <div class="card"><div class="num">第二步</div><h3>试一场</h3><p>排一场“第四场 生灵”，八个生灵段，是全剧最好玩也最见功力的一场。一次课就能看出这台戏合不合你们。</p></div>
    <div class="card"><div class="num">第三步</div><h3>定版本</h3><p>按场地与申报口径定完整版、巡演版还是校园版，再谈授权与改编。需要缩短时长，七刀表直接照着走。</p></div>
  </div>
</div></section>'''

    body += '''<section class="block"><div class="wrap">%s</div></section>''' % contact_card()

    body += '''<section class="block tint"><div class="wrap"><div class="materials">
  <div class="mat-txt"><div class="sec-kicker">TAKE IT WITH YOU</div><h2 class="sub-title">可带走的物料</h2>
    <p>海报与分享卡，点开就是大图。转载、印海报、发朋友圈都行，不必先问。</p></div>
  <div class="mat-links">
    <a class="mat-link" href="assets/img/poster.jpg" download><img src="assets/img/poster.jpg" alt="《阿祖见过的那种鸟》竖版海报"><span>竖版海报 1080×1440 · 下载</span></a>
    <a class="mat-link" href="assets/img/og.jpg" download><img src="assets/img/og.jpg" alt="《阿祖见过的那种鸟》分享卡"><span>分享卡 1200×630 · 下载</span></a>
  </div>
</div></div></section>'''

    return page("带回剧场", "book.html", "", body,
                "《阿祖见过的那种鸟》排演与授权：三个时长档、两种演出版本、演员编制、道具、换装、灯光音效与联系方式。",
                og_title="把这台戏带回你的剧场 · 阿祖见过的那种鸟")

for fn, content in [
    ("index.html", build_index()),
    ("story.html", build_story()),
    ("script.html", build_script()),
    ("songs.html", build_songs()),
    ("create.html", build_create()),
    ("book.html", build_book()),
]:
    path = os.path.join(BASE, fn)
    open(path, "w", encoding="utf-8").write(content)
    print("built", fn, len(content), "bytes")
