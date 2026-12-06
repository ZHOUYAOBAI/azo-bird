# -*- coding: utf-8 -*-
"""把 script_full.json 渲染成《阿祖见过的那种鸟》静态站点。零外部依赖。"""
import json, re, html, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BASE, "source", "script_full.json")
DATA = json.load(open(SRC, encoding="utf-8"))
D = {x["i"]: x for x in DATA}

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

def render_lines(items):
    """把段落序列渲染为 HTML。用状态机管理唱段卡片的开合。"""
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
    ("songs.html", "唱段"), ("create.html", "创作与附录"),
]

def nav_html(active):
    links = "".join(
        '<a href="%s"%s>%s</a>' % (f, ' class="on"' if f == active else "", n)
        for f, n in NAV
    )
    return '''<nav class="nav"><div class="nav-in">
  <a class="brand" href="index.html"><svg class="brand-mark" viewBox="0 0 48 48" aria-hidden="true"><circle cx="24" cy="24" r="23" fill="#E9A83B"/><path d="M12 28c6-2 10-8 13-13 1 5 5 8 11 10-4 1-7 4-9 8-2-4-5-6-9-7-2 1-4 1-6 2z" fill="#FFFDF6"/><circle cx="17" cy="17" r="2.4" fill="#C7523A"/></svg>阿祖见过的那种鸟</a>
  <button class="nav-toggle" aria-label="菜单"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 6h18M3 12h18M3 18h18"/></svg></button>
  <div class="nav-links">%s</div>
</div></nav>''' % links

FOOT = '''<footer class="footer"><div class="wrap footer-in">
  <div><strong>《阿祖见过的那种鸟》</strong><br>少儿合唱童话剧 · 三幕十场 · 云南德宏盈江<br>全本 v12 ／ 2026-12-06</div>
  <div>编剧：白耀洲　孙子岚<br>音乐：彭侠颖　白耀洲<br><a href="https://github.com/ZHOUYAOBAI" target="_blank" rel="noopener">ZHOUYAOBAI @ GitHub</a></div>
  <div>适龄 6–12 岁 · 亲子共赏<br>孩子听情节，家长听处境<br>本稿不绑定任何院团、学校或中心</div>
</div></footer>
<button class="totop" aria-label="返回顶部">↑</button>'''

def page(title, active, head, body, desc=""):
    return '''<!DOCTYPE html>
<html lang="zh-CN"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s · 阿祖见过的那种鸟</title>
<meta name="description" content="%s">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="assets/css/style.css">
</head><body>
%s
%s
<main>%s</main>
%s
<script src="assets/js/main.js"></script>
</body></html>''' % (E(title), E(desc), nav_html(active), head, body, FOOT)

def page_head(kicker, title, desc):
    return '''<header class="page-head"><div class="wrap">
  <div class="kicker">%s</div><h1>%s</h1><p>%s</p>
</div></header>''' % (E(kicker), E(title), E(desc))

# ============================================================
# 首页
# ============================================================
HERO_ART = '''<svg viewBox="0 0 460 420" role="img" aria-label="稻田、老人与孩子、远处飞来的鹤">
  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#DDF0F2"/><stop offset="1" stop-color="#FDF6E4"/></linearGradient>
    <linearGradient id="field" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E9C96E"/><stop offset="1" stop-color="#D9A63C"/></linearGradient>
  </defs>
  <circle cx="228" cy="150" r="92" fill="#F7DB9E" opacity=".75"/>
  <circle cx="228" cy="150" r="70" fill="#F6CD77" opacity=".85"/>
  <path d="M0 300 Q60 280 120 292 T240 288 T360 296 T460 286 L460 420 L0 420Z" fill="url(#field)"/>
  <path d="M0 332 Q90 318 180 330 T360 326 T460 332 L460 420 L0 420Z" fill="#C99632" opacity=".55"/>
  <g stroke="#B88422" stroke-width="2" opacity=".6">
    <path d="M30 420 Q35 360 30 320 M70 420 Q75 358 70 316 M110 420 Q116 360 110 322 M150 420 Q156 356 150 318 M190 420 Q196 362 190 324 M230 420 Q236 356 230 316 M270 420 Q276 360 270 320 M310 420 Q316 354 310 318 M350 420 Q356 362 350 324 M390 420 Q396 358 390 320 M430 420 Q436 360 430 318"/>
  </g>
  <!-- 三根竹竿 -->
  <g stroke="#8A6A3A" stroke-width="3"><path d="M300 300 L300 196 M330 302 L330 190 M360 300 L360 198"/></g>
  <!-- 竹凳 -->
  <g><rect x="76" y="300" width="58" height="7" rx="3" fill="#8A6A3A"/><path d="M82 307 L80 330 M128 307 L130 330" stroke="#8A6A3A" stroke-width="4"/></g>
  <!-- 阿祖（坐） -->
  <g><ellipse cx="104" cy="278" rx="16" ry="20" fill="#4E8C5A"/><circle cx="104" cy="254" r="12" fill="#F2D9B8"/><path d="M92 250 Q104 238 116 250 L116 246 Q104 234 92 246Z" fill="#E8E4DA"/><path d="M100 294 L98 300 M110 294 L112 300" stroke="#4C5C50" stroke-width="5"/></g>
  <!-- 玉罕（站，举手机） -->
  <g><ellipse cx="196" cy="282" rx="15" ry="22" fill="#C7523A"/><circle cx="196" cy="252" r="11" fill="#F2D9B8"/><path d="M184 250 Q196 234 208 250 L210 262 Q200 256 184 258Z" fill="#26332C"/><path d="M190 276 L182 258 M202 276 L212 260" stroke="#F2D9B8" stroke-width="6" stroke-linecap="round"/><rect x="206" y="250" width="12" height="17" rx="2" fill="#26332C"/><path d="M190 304 L186 326 M202 304 L206 326" stroke="#4C5C50" stroke-width="6"/></g>
  <!-- 鹤（远景三只） -->
  <g fill="#FFFDF6" stroke="#C7523A" stroke-width="2.4">
    <path d="M256 164 q7-18 14 0 q7-14 12 2 q10 4 4 12 q-18 6-30 0 q-8-6 0-14z"/>
    <path d="M316 128 q5-14 11 0 q6-11 10 2 q8 3 3 10 q-14 5-24 0 q-6-5 0-12z"/>
    <path d="M372 176 q5-13 10 0 q5-10 9 2 q7 3 2 9 q-13 4-22 0 q-6-4 0-11z"/>
  </g>
  <g fill="#C7523A"><circle cx="270" cy="158" r="3"/><circle cx="326" cy="124" r="2.6"/><circle cx="380" cy="173" r="2.6"/></g>
  <!-- 稻穗前景 -->
  <g stroke="#B88422" stroke-width="2.5" fill="none"><path d="M18 420 Q16 372 22 344 M442 420 Q446 370 438 340"/></g>
  <g fill="#E9A83B"><ellipse cx="18" cy="360" rx="3" ry="7"/><ellipse cx="26" cy="372" rx="3" ry="7"/><ellipse cx="442" cy="356" rx="3" ry="7"/><ellipse cx="434" cy="368" rx="3" ry="7"/></g>
</svg>'''

def build_index():
    st = '''<div class="stats"><div class="stat"><div class="n">3<small> 幕</small></div><div class="l">十场 · 加序与尾声</div></div>
<div class="stat"><div class="n">10<small> 首</small></div><div class="l">原创童声作品</div></div>
<div class="stat"><div class="n">46–56<small> 人</small></div><div class="l">A 本全儿童版</div></div>
<div class="stat"><div class="n">72<small> 分钟</small></div><div class="l">完整版首演</div></div></div>'''

    hero = '''<section class="hero"><div class="hero-in">
  <div>
    <div class="eyebrow">少儿合唱童话剧 · 云南德宏盈江</div>
    <h1>阿祖见过的<br><span class="mark">那种鸟</span></h1>
    <p class="lede">老人的一根羽毛被鉴定成白鹭的，全村都说他编了一辈子。<br>他的曾孙女不信，<strong>用一季稻田，去等一种四十年没人见过的鸟。</strong></p>
    <div class="hero-cta"><a class="btn btn-primary" href="story.html">走进这个故事 →</a><a class="btn btn-ghost" href="script.html">阅读剧本</a></div>
  </div>
  <div class="hero-art">%s</div>
</div></section>''' % HERO_ART

    three = '''<section class="block"><div class="wrap">
  <div class="sec-head"><div class="sec-kicker">THE THREE THREADS</div><h2 class="sec-title">一部剧，三条线</h2><p class="sec-sub">孩子听情节，家长听处境。三条线并行，谁都不掉队。</p></div>
  <div class="grid grid-3">
    <div class="card line-card"><div class="icon-badge"><svg viewBox="0 0 24 24" fill="none" stroke="#C9861B" stroke-width="2"><circle cx="12" cy="7" r="3.5"/><path d="M5 21v-3a7 7 0 0114 0v3"/></svg></div><div class="num">01 · 行动线</div><h3>孩子是主角</h3><p>要拍、要录、要守、要算账、要留下这一季稻——全剧每一步都由孩子走。老人只提供一句话，大人只提供困难。</p></div>
    <div class="card line-card"><div class="icon-badge green"><svg viewBox="0 0 24 24" fill="none" stroke="#4E8C5A" stroke-width="2"><path d="M12 21V9M12 9C7 9 5 6 5 3c5 0 7 3 7 6zM12 13c5 0 7-3 7-6-5 0-7 3-7 6z"/></svg></div><div class="num">02 · 因果线</div><h3>田里的名单</h3><p>不是口号，是一条能数的链子：水浅了，蛙就没了；蛙没了，虫就多了；虫多了，白鹭还留得住，鹤留不住。全剧出现七次。</p></div>
    <div class="card line-card"><div class="icon-badge sky"><svg viewBox="0 0 24 24" fill="none" stroke="#3E8FA6" stroke-width="2"><path d="M4 12c3-4 5 4 8 0s5 4 8 0M4 17c3-4 5 4 8 0s5 4 8 0"/></svg></div><div class="num">03 · 趣味线</div><h3>物会说话</h3><p>水、泥鳅、瓶子、稻子全都自己开口，全由孩子演。孩子演东西比演人放得开，观众也最容易笑。</p></div>
  </div>
</div></section>'''

    green = '''<section class="block green"><div class="wrap">
  <div class="sec-head"><div class="sec-kicker">THE STORY</div><h2 class="sec-title">一个关于"我见过"的故事</h2></div>
  <p class="quote">"羽毛是白鹭的，我见过的是红脖子的。<br><span class="em">这两件事都在。</span>你们要哪一个，我不管，我两个都有。"</p>
  <div class="quote-by">—— 阿祖，八十四岁</div>
  <div style="text-align:center;margin-top:var(--s12)"><a class="btn btn-primary" style="background:var(--gold);color:#26332C" href="story.html">读完整的故事 →</a></div>
</div></section>'''

    versions = '''<section class="block tint"><div class="wrap">
  <div class="sec-head"><div class="sec-kicker">TWO VERSIONS · ONE SCRIPT</div><h2 class="sec-title">两个版本，同一剧本</h2><p class="sec-sub">两条线、十首歌、所有场次、所有编排，两版完全一致。排完一版，另一版只需换六个人和两周排练。</p></div>
  <div class="version">
    <div class="v a"><div class="tag">A 本 · 全儿童版</div><h3>所有角色都由孩子扮演</h3><p>八十四岁的阿祖、六十一岁的爷爷、四十五岁的收购商、一棵树、一片水、一场雾——全是孩子。46–56 人。不求模仿得像，求演得真。</p></div>
    <div class="v b"><div class="tag">B 本 · 成人同台版</div><h3>老人与成人由成人演员扮演</h3><p>阿祖、岩相、岩帅、村主任、坤叔、老董六角改由成人扮演（各 1 人），孩子仍演孩子、动物与自然。约 40 人。不重写剧本，只换六个位置。</p></div>
  </div>
</div></section>'''

    cta = '''<section class="block"><div class="wrap" style="text-align:center">
  <div class="sec-kicker">EXPLORE</div><h2 class="sec-title">接下来看什么</h2>
  <div class="grid grid-4" style="margin-top:var(--s10)">
    <a class="card" href="story.html"><h3>故事与人物</h3><p>剧情梗概、人物小传、写作参数</p></a>
    <a class="card" href="script.html"><h3>剧本全文</h3><p>三幕十场，带目录逐场阅读</p></a>
    <a class="card" href="songs.html"><h3>十首唱段</h3><p>完整唱词、声部编制、台下句</p></a>
    <a class="card" href="create.html"><h3>创作与附录</h3><p>史实、编排、灯光、生态线索</p></a>
  </div>
</div></section>'''

    body = hero + st + three + green + versions + cta
    return page("首页", "index.html", "", body, "少儿合唱童话剧《阿祖见过的那种鸟》官方站：用一季稻田，等一种四十年没人见过的鸟。")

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

    scene_html = []
    for name, sid, lo, hi in SCENES:
        title = p(lo)
        items = [i for i in range(lo, hi + 1) if i in D]
        body_items = [i for i in items if i != lo]
        scene_html.append('''<article class="scene" id="%s"><div class="scene-head"><div class="act-label">%s</div><h2>%s</h2></div>
%s
</article>''' % (sid, E(name), E(title), render_lines(body_items)))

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
        items.append('''<article class="song-item" id="song%d"><div class="idx">%02d</div><div>
<h3>《%s》</h3><div class="meta">%s ｜ %s ｜ %s%s</div>
%s
<div class="lyrics-box">%s</div>
<details class="more"><summary>编制与合唱手段</summary><pre>声部编制：%s
合唱手段：%s
拍／速：%s　韵：%s</pre></details>
</div></article>''' % (num, num, E(title), E(voice), E(beat), E(rhyme), E(row[2] if len(row) > 2 else ""), aud, "\n".join(lyr), E(voice), E(method), E(beat), E(rhyme)))

    body = page_head("THE SONGS", "十首唱段", "10 首原创童声作品。其中第 4 首为可分可合的《生灵组曲》，内含八个生灵段。")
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

for fn, content in [
    ("index.html", build_index()),
    ("story.html", build_story()),
    ("script.html", build_script()),
    ("songs.html", build_songs()),
    ("create.html", build_create()),
]:
    path = os.path.join(BASE, fn)
    open(path, "w", encoding="utf-8").write(content)
    print("built", fn, len(content), "bytes")
