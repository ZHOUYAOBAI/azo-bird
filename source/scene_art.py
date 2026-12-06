# -*- coding: utf-8 -*-
"""按剧本情节嵌入的绘本插画（AI 水彩绘本风 · 云南德宏盈江傣族/景颇族地域）。
场景图 11 幅 + 情节点图 8 幅，裁净水印、统一暖调画风。
被 build.py 调用：
  render(sid, caption)      -> 场次开头插画 HTML
  render_point(key, cap)    -> 正文情节节点插画 HTML
赤颈鹤按真实特征绘制：灰蓝体羽、灰绿头顶无红顶、上颈橙红裸皮、红长腿。
"""

import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG_DIR = os.path.join(BASE, "assets", "img")

# 每场开头的插画：文件名 + 一句图注副题（点出这一场的情节核心）
ART = {
    "s1":  ("s1.jpg",  "黄昏 · 江湾田埂 —— 她举起破手机，拍一条会动的水"),
    "s2":  ("s2.jpg",  "正午 · 自家的田 —— 稻穗在指间一粒粒数清"),
    "s3":  ("s3.jpg",  "午后 · 蝉很吵 —— 十个粉笔格，一格一天，数四十年"),
    "s4":  ("s4.jpg",  "傍晚 · 稻田与竹林 —— 白鹭、水牛、野猪、谷雀，都开口了"),
    "s5":  ("s5.jpg",  "夜 · 月亮很亮 —— 一只手电，三个雨衣，等一个咔嗒声"),
    "s6":  ("s6.jpg",  "深夜到清晨 · 野猪拱田 —— 天从青到白，倒下的稻隔在父子中间"),
    "s7":  ("s7.jpg",  "清晨 · 江边有雾 —— 两指捏住羽根，递出去，停三秒"),
    "s8":  ("s8.jpg",  "正午 · 村口 —— 十二个人围成半圆，她站在田中央"),
    "s9":  ("s9.jpg",  "日出到第十五天 · 留茬三十公分 —— 割、抱、放，一遍一遍"),
    "si":  ("si.jpg",  "六年 · 一尺宽的光 —— 竹凳还在，旧外套搭在凳背上"),
    "s10": ("s10.jpg", "第六年 · 清晨有雾 —— 三只赤颈鹤，落回这片浅水"),
}

# 正文情节节点插画（嵌在对应段落前）
POINTS = {
    "s1a":  ("s1a.jpg",  "物说 · 水 —— 四个孩子抖蓝布，阿祖摸出竹筒吹了两声"),
    "s1b":  ("s1b.jpg",  "《比人还高》—— 1958 年，一排红脖子的鸟站在水里，比人还高"),
    "s2a":  ("s2a.jpg",  "一亩一千二 —— 坤叔拇指弹纸，岩帅蹲着数稻粒"),
    "s3a":  ("s3a.jpg",  "数四十年 & 物说 · 泥鳅 —— 跳格子，掰手指，泥鳅从指缝里滑走"),
    "s8a":  ("s8a.jpg",  "《不收》—— 玛波敲起象脚鼓，一句领一句答，跺一次脚"),
    "s9a":  ("s9a.jpg",  "物说 · 瓶子 —— 七个孩子举空农药瓶当话筒：我们一直在"),
    "s9b":  ("s9b.jpg",  "红外照片 —— 一张糊影，一串脚印，专家说：疑似"),
    "s10a": ("s10a.jpg", "他们一个一个回来 —— 最后一个孩子，把「赤颈鹤」举得最高"),
}


def _fig(fn, sub, caption, point=False):
    rel = "assets/img/" + fn
    if not os.path.exists(os.path.join(IMG_DIR, fn)):
        return ""
    cls = "scene-art scene-art-point" if point else "scene-art"
    return ('<figure class="%s">'
            '<div class="scene-art-canvas"><img src="%s" alt="%s" loading="eager" decoding="async"></div>'
            '<figcaption class="sc-cap"><span class="sc-cap-mark">&#10087;</span>'
            '<span class="sc-cap-text">%s</span></figcaption>'
            '</figure>' % (cls, rel, (caption + " · " + sub).replace('"', ''), sub))


def render(sid, caption):
    """场次开头的插画 HTML。"""
    art = ART.get(sid)
    if not art:
        return ""
    return _fig(art[0], art[1], caption)


def render_point(key, caption=""):
    """正文情节节点的插画 HTML。"""
    art = POINTS.get(key)
    if not art:
        return ""
    return _fig(art[0], art[1], caption or key, point=True)
