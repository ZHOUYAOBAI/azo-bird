# -*- coding: utf-8 -*-
"""按剧本情节嵌入的绘本插画（AI 水彩绘本风）。
11 场各一幅专属插画，裁净水印、统一暖调画风，配入场 / 视差动效。
被 build.py 调用：render(scene_id, caption) -> HTML 片段。
"""

import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG_DIR = os.path.join(BASE, "assets", "img")

# 每场插画的文件名与一句图注副题（点出这一场的情节核心）
ART = {
    "s1":  ("s1.jpg",  "黄昏 · 江湾田埂 —— 她举起破手机，拍一条会动的水"),
    "s2":  ("s2.jpg",  "正午 · 自家的田 —— 一亩一千二，稻穗在指间一粒粒数清"),
    "s3":  ("s3.jpg",  "午后 · 蝉很吵 —— 十个粉笔格，一格一天，数四十年"),
    "s4":  ("s4.jpg",  "傍晚 · 稻田与竹林 —— 白鹭、水牛、野猪、谷雀，都开口了"),
    "s5":  ("s5.jpg",  "夜 · 月亮很亮 —— 一只手电，三个雨衣，等一个咔嗒声"),
    "s6":  ("s6.jpg",  "深夜到清晨 · 野猪拱田 —— 天从青到白，倒下的稻隔在父子中间"),
    "s7":  ("s7.jpg",  "清晨 · 江边有雾 —— 两指捏住羽根，递出去，停三秒"),
    "s8":  ("s8.jpg",  "正午 · 村口 —— 十二个人围成半圆，她站在田中央"),
    "s9":  ("s9.jpg",  "日出到第十五天 · 留茬三十公分 —— 割、抱、放，一遍一遍"),
    "si":  ("si.jpg",  "六年 · 一尺宽的光 —— 竹凳还在，旧外套搭在凳背上"),
    "s10": ("s10.jpg", "第六年 · 清晨有雾 —— 三只红顶的鸟，落回这片浅水"),
}


def render(sid, caption):
    """返回一幅带图注的绘本插画 HTML 片段。"""
    art = ART.get(sid)
    if not art:
        return ""
    fn, sub = art
    path = os.path.join(IMG_DIR, fn).replace("\\", "/")
    rel = "assets/img/" + fn
    if not os.path.exists(path):
        return ""
    return ('<figure class="scene-art reveal">'
            '<div class="scene-art-canvas"><img src="%s" alt="%s" loading="lazy" decoding="async"></div>'
            '<figcaption class="sc-cap"><span class="sc-cap-mark">&#10087;</span>'
            '<span class="sc-cap-text">%s</span></figcaption>'
            '</figure>' % (rel, (caption + " · " + sub).replace('"', ''), sub))
