"""Прыжок косатки у скалистого берега. Координаты рисунка даны в пикселях."""
from functools import lru_cache
from math import cos, sin, tau, pi
from random import Random

import numpy as np
from PIL import Image, ImageDraw

S = 4
W, H = 320, 400
INK = "#09152e"
ICE = "#fff7de"


def xy(x, y):
    return round(x*S), round(y*S)


def ellipse(draw, x, y, a, b, color):
    draw.ellipse([xy(x-a, y-b), xy(x+a, y+b)], fill=color)


def path(first, *curves):
    """Кубические кривые для плавных контуров."""
    pts = [first]
    for a, b, c, d, e, f in curves:
        x, y = pts[-1]
        for n in range(1, 25):
            t = n/24
            u = 1-t
            pts.append((u**3*x + 3*t*u*u*a + 3*t*t*u*c + t**3*e,
                        u**3*y + 3*t*u*u*b + 3*t*t*u*d + t**3*f))
    return pts


@lru_cache(maxsize=1)
def sky(seed):
    rng = Random(seed)
    y, x = np.ogrid[:H*S, :W*S]
    x, y = x / S, y / S
    stops = [0, 74, 162, 248, 249, 295, 400]
    palette = [(57,44,102), (177,70,118), (253,114,92), (255,187,97),
               (75,136,155), (29,100,132), (7,25,56)]
    colors = np.stack([np.interp(y, stops, c) for c in zip(*palette)], axis=-1)
    dist = np.hypot(x-162, y-183)
    colors = colors + np.exp(-(dist/136)**4)[:, :, None]*[22, 29, 4]
    sun = np.stack((np.full_like(y, 255), 254-(y-86)*.33, 197-(y-86)*.53), axis=-1)
    colors = np.where((dist < 98)[:, :, None], sun, colors)
    im = Image.fromarray(colors.clip(0, 255).astype('uint8'))
    draw = ImageDraw.Draw(im)
    for _ in range(43):
        x0, y0 = rng.randrange(W), rng.randrange(4, 93)
        r = rng.uniform(.28, .85)
        ellipse(draw, x0, y0, r, r, "#ffc794")
    for x0, y0, r in [(73, 54, 3), (267, 93, 2.7), (222, 28, 1.9)]:
        draw.polygon([xy(x0+cos(n*pi/4)*r*(.24 if n%2 else 1),
                         y0+sin(n*pi/4)*r*(.24 if n%2 else 1)*1.7)
                      for n in range(8)], fill=ICE)
    for x0, y0, a in [(6,122,63), (34,126,58), (293,140,55), (326,135,69),
                       (50,188,58), (13,184,86), (289,191,79), (301,197,54)]:
        ellipse(draw, x0, y0, a, 1.25, "#ffb280")
    for color, ridge in [
        ("#ba5570", [(0,174),(25,192),(39,190),(65,211),(85,218),(115,241),
                     (206,244),(235,228),(250,230),(288,195),(320,183)]),
        ("#6e426b", [(0,193),(40,217),(54,214),(69,222),(95,235),(127,248),
                     (210,247),(232,238),(253,236),(278,215),(292,212),(320,196)]),
        ("#302e56", [(0,200),(12,206),(26,223),(37,225),(43,234),(63,237),
                     (83,250),(241,250),(263,243),(280,231),(296,230),(320,207)])]:
        draw.polygon([xy(x0,y0) for x0,y0 in ridge+[(320,250),(0,250)]], fill=color)
    return im


def ocean(draw, phase, seed):
    rng = Random(seed+8)
    for n, (level, amp, color, lip) in enumerate([
            (249, 1, "#39778e", "#ffbb88"), (260, 3, "#215b79", "#8cc1c1"),
            (278, 5, "#194767", "#4a9ca4"), (295, 6, "#126480", "#9ee4d6"),
            (316, 7, "#104360", "#3494a4"), (344, 10, "#112e4e", "#1a647e"),
            (372, 13, "#081b38", "#164960")]):
        if n == 3:
            yield
        wave = [xy(x, level + amp*(sin(x*.048+phase+n*2)+.37*sin(x*.092-phase*2)))
                for x in range(-1, W+2)]
        draw.polygon(wave + [xy(W,H),xy(0,H)], fill=color)
        draw.line(wave, fill=lip, width=round(S*(.7+n*.22)))
        for _ in range(26):
            x, y = rng.uniform(0,W), level+rng.uniform(2,17)
            x += 6*cos(phase+rng.random()*tau)
            ellipse(draw, x, y, rng.uniform(1, 14), rng.uniform(.22,.69), lip)
        for _ in range(30-4*n):
            x, y = rng.gauss(163, 31-n*2), level+rng.uniform(1,16)
            k = .5 + .5*cos(phase*2 + rng.random()*tau)
            ellipse(draw, x+8*sin(phase+y), y, (2+14*k)/(1+.32*n),
                    .25+.55*k, ("#ffe5a5","#ffaf86","#eb7982","#eb7982",
                                  "#b87189","#725274","#403856")[n])
    yield

def orca(draw, p):
    q = 2*p-1
    cx, cy = 162+87*q, 154+218*q*q
    tilt = 1.34*q + .035
    ct, st = cos(tilt), sin(tilt)
    flick = 12*sin(tau*p-.5)

    def point(x,y):
        y += flick * (max(0,-x-42)/61)**1.6
        return xy(cx + x*ct - y*st, cy + x*st + y*ct)

    def shape(color, start, *segments):
        draw.polygon([point(x,y) for x,y in path(start, *segments)], fill=color)

    # Лопасти хвоста и дальний грудной плавник.
    shape(INK, (-74,23), (-89,18,-93,8,-115,11), (-106,17,-112,34,-86,33),
          (-91,45,-79,55,-63,59), (-70,47,-60,38,-74,23))
    shape("#274365", (-111,12), (-98,11,-91,18,-83,25), (-96,22,-97,17,-111,12))
    shape("#192c4b", (18,10), (39,26,45,48,59,47), (69,42,51,18,41,9))
    # От высокого спинного плавника линия переходит в дугу лба.
    shape(INK, (-84,25), (-61,6,-59,-9,-35,-22), (-24,-29,-36,-59,-42,-75),
          (-44,-82,-15,-70,1,-38), (4,-33,8,-33,14,-33),
          (49,-34,79,-24,89,-3), (100,20,73,29,49,29),
          (13,32,-24,4,-70,32), (-84,40,-94,34,-84,25))
    shape("#264368", (-39,-74), (-28,-65,-20,-44,-22,-32),
          (-15,-39,-8,-39,-3,-38), (-15,-57,-26,-70,-39,-74))
    shape("#254367", (-70,14), (-52,-8,-46,-16,-26,-25),
          (-21,-19,-14,-20,-5,-24), (-29,-9,-52,-6,-70,14))
    shape("#304566", (1,-30), (30,-36,74,-25,84,-5),
          (70,-21,34,-28,1,-30))
    shape("#ffba91", (15,-32), (48,-34,73,-22,81,-12),
          (69,-21,50,-30,15,-32))
    # Светлая нижняя челюсть, брюшное пятно и белая отметина за глазом.
    shape(ICE, (89,10), (82,28,55,29,39,27), (19,25,-8,11,-46,20),
          (-37,17,-28,12,-43,8), (-25,3,-20,16,2,14),
          (27,12,38,14,58,16), (73,18,84,14,89,10))
    shape(ICE, (21,-8), (27,-20,48,-16,51,-8), (47,-2,28,1,21,-8))
    shape(INK, (33,11), (34,28,0,62,-20,52), (-28,47,-17,39,-5,32),
          (2,27,3,16,4,11))
    shape("#223e61", (-17,49), (-1,50,24,26,28,17), (22,37,-9,60,-17,49))
    x, y = point(57,4)
    ellipse(draw,x/S,y/S,2.05,2.05,"#63849b")
    ellipse(draw,x/S,y/S,1.55,1.55,INK)
    ellipse(draw,x/S+.6,y/S-.5,.8,.8,ICE)


def spray(draw, p, g):
    for x0, start in [(82, .01), (249, .785)]:
        age = (p-start) % 1
        if age > .64:
            continue
        rng = Random(g["seed"]+x0)
        for _ in range(g["count"]):
            u = (age - rng.uniform(0,.115)) / rng.uniform(.29,.51)
            dx, top = rng.uniform(-97,97), rng.uniform(24,105)
            offset, r = rng.uniform(-22,22), rng.uniform(.8,2.6)
            if 0 < u < 1:
                x, y = x0+offset+dx*u, 296-4*top*u*(1-u)
                r *= (1-.67*u)
                color = ICE if dx > -15 else "#89eee2"
                ellipse(draw,x,y,r,r*(1+abs(2*u-1)),color)
        power = max(0,sin(pi*age/.50)) if age < .50 else 0
        if power:
            for side in (-1,1):
                for j in range(3):
                    x = x0 + side*(j*12+5)
                    h = power*(48-10*j)
                    spread = side*(16+j*8)*power
                    line = path((x,298), (x+spread*.3,290-h,x+spread,298-h,
                                          x+spread*1.2,298-h*.86),
                                (x+spread*.5,298-h*.9,x+side*18,298,x+side*24,301))
                    draw.polygon([xy(a,b) for a,b in line],fill=("#7ce0da",ICE,"#64b9c8")[j])


def frame(i, t, g):
    p = i / g["frames"]
    im = sky(g["seed"]).copy()
    draw = ImageDraw.Draw(im)
    waves = ocean(draw, tau*p, g["seed"])
    next(waves)
    orca(draw, p)
    spray(draw, p, g)
    next(waves)
    return im.resize((g["width"],g["height"]), Image.Resampling.LANCZOS)
