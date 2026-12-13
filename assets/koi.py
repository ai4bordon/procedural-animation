"""Лунный прыжок. Покадровая двухмерная гравюра с карпом кои."""
from functools import lru_cache
from math import sin, cos, pi, radians, exp
from random import Random

import numpy as np
from PIL import Image, ImageDraw

S = 4
W, H = 320, 400
INK, GOLD, FOAM = '#10233a', '#eeb771', '#ebf6db'


def path(start, *segments):
    """Ломаные и кубические дуги в координатах рисунка."""
    pts = [start]
    for seg in segments:
        if len(seg) == 2:
            pts.append(seg)
            continue
        x, y = pts[-1]
        a, b, c, d, e, f = seg
        for k in range(1, 22):
            u = k / 21
            v = 1 - u
            pts.append((x*v**3 + 3*a*v*v*u + 3*c*v*u*u + e*u**3,
                        y*v**3 + 3*b*v*v*u + 3*d*v*u*u + f*u**3))
    return pts


class Brush:
    def __init__(self, im, warp=lambda x, y: (x, y)):
        self.pen = ImageDraw.Draw(im)
        self.warp = warp

    def point(self, p):
        x, y = self.warp(*p)
        return round(S*x), round(S*y)

    def line(self, pts, color, width=1):
        self.pen.line([self.point(p) for p in pts], color,
                      max(1, round(width*S)), joint='curve')

    def shape(self, pts, color, edge=None, width=1):
        self.pen.polygon([self.point(p) for p in pts], color)
        if edge:
            self.line(pts+[pts[0]], edge, width)

    def oval(self, x, y, a, b, color, edge=None, width=1):
        self.shape([(x+a*cos(i*pi/36), y+b*sin(i*pi/36)) for i in range(72)],
                   color, edge, width)


def arc(x, y, a, b, lo=0, hi=360):
    return [(x+a*cos(t), y+b*sin(t))
            for t in (radians(lo+(hi-lo)*j/90) for j in range(91))]


def sparkle(p, x, y, r, color):
    p.shape([(x+cos(k*pi/4)*r*v*.75, y+sin(k*pi/4)*r*v)
             for k, v in enumerate((1, .19)*4)], color)


@lru_cache(maxsize=2)
def stage(seed, count):
    rng = Random(seed)
    y, x = np.mgrid[0:H*S, 0:W*S].astype('f')/S
    z = (y/275).clip(0, 1)
    sky = np.array([10, 23, 49], 'f') + z[..., None]**1.6 * [32, 88, 96]
    dist = np.hypot(x-160, y-129)
    sky += np.exp(-np.maximum(dist-79, 0)/31)[..., None]*[47, 38, 20]
    moon = np.array([255, 239, 185]) - (y[..., None]/210)**1.8*[3, 53, 82]
    sky = np.where((dist<79)[..., None], moon, sky)
    water = [21,116,127] - np.clip((y-269)/130, 0, 1)[..., None]**.67*[12,89,77]
    im = Image.fromarray(np.where((y<269)[..., None], sky, water).astype('uint8'))
    p = Brush(im)
    for _ in range(count*3):
        a, b = rng.uniform(4,316), rng.uniform(6,211)
        if (a-160)**2+(b-129)**2 < 94**2:
            continue
        r = rng.uniform(.28, .88)
        p.oval(a, b, r, r, rng.choice([GOLD, '#8ca8a9', '#ede8c2']))
    for a, b, r in [(47,55,4),(257,84,3.3),(226,30,2.9),(84,32,1.9),(292,131,2)]:
        sparkle(p, a, b, r, '#ffe5a6')
    for r, start, end, color in [(83,0,360,'#d9a968'),(87,-171,-29,'#b8885a'),
                                  (87,4,137,'#d5a265'),(79,0,360,'#fff5c8')]:
        p.line(arc(160,129,r,r,start,end), color, .55)
    for _ in range(43):
        a, b = rng.uniform(89,231), rng.uniform(53,197)
        if (a-160)**2+(b-129)**2 < 67**2:
            p.line([(a-5,b),(a+rng.uniform(0,6),b)], '#fbe0a3', .35)
    # Полосы облаков и тонкий золотой кант.
    for x0,y0,s,m in [(319,107,.9,-1),(0,82,.65,1),(0,170,1,1),(320,187,1.12,-1)]:
        c = Brush(im, lambda a,b: (x0+m*a*s,y0+b*s))
        c.shape(path((-3,1),(12,-3,20,1,26,-3),(31,-10,41,-9,45,-6),
                     (55,-8,62,-5,65,-2),(94,-1),(84,1),(49,2),(44,5),(106,6),
                     (91,8),(-3,8)), '#315465')
        c.line(path((-3,1),(12,-3,20,1,26,-3),(31,-10,41,-9,45,-6),
                    (55,-8,62,-5,65,-2),(94,-1)), '#c59d69', .75)
        for a,b,l in [(9,4,20),(39,11,34),(76,11,7),(57,6,56)]:
            c.line([(a,b),(a+l,b)], '#f6c581', .7)
    # Дальние хребты и лес по обе стороны пролива.
    for i, (base, diff, color) in enumerate([(239,44,'#286071'),(251,46,'#1b465a'),(265,40,'#112f44')]):
        ridge = []
        for j in range(321):
            h = base - diff*(abs(j-159)/160)**1.35 + 7*sin(j/15+i*4)+3*sin(j/6.6+i)
            ridge.append((j,h+rng.uniform(-1,1)))
        p.shape(ridge+[(320,269),(0,269)],color)
        if i==0:
            p.line(ridge, '#8a9480', .5)
        if i==2:
            for j,h in ridge[::3]:
                r = max(0,abs(j-160)-56)/100*rng.uniform(5,33)
                if r>2:
                    p.line([(j,h+1),(j,h-r)],color, .8)
                    for n in range(4):
                        a = h-r+r*n*.19
                        b = r*(.09+.025*n)
                        p.shape([(j,a),(j+b,a+r*.35),(j,a+r*.29),(j-b,a+r*.35)],color)
    return im


def koi(im, u):
    # Плавное ускорение на старте и уход в глубину после прыжка.
    keys = [(0, 87, 319, -18, .88), (3, 83, 285, -59, .95),
            (6, 89, 225, -67, 1), (9, 116, 154, -45, 1.04),
            (12, 160, 126, 4, 1.08), (15, 207, 165, 51, 1.04),
            (17, 228, 222, 67, 1), (20, 249, 324, 65, .93),
            (23, 286, 473, 60, .82)]
    k = next(j for j in range(len(keys)-1) if u<=keys[j+1][0])
    h = (u-keys[k][0])/(keys[k+1][0]-keys[k][0])
    def spline(j):
        a, b, c, d = [keys[max(0,min(len(keys)-1,m))][j] for m in range(k-1,k+3)]
        return b+.5*h*(c-a+h*(2*a-5*b+4*c-d+h*(3*(b-c)+d-a)))
    x0, y0, ang, sc = (spline(j) for j in range(1,5))
    ca, sa = cos(radians(ang)), sin(radians(ang))
    bend = 22*exp(-((u-12)/2.8)**2)
    def transform(x, y):
        y += bend*(x/67)**2 + 13*sin(.88*u-1.5)*max(0,-x/74)**2
        return x0 + sc*(ca*x-sa*y), y0 + sc*(sa*x+ca*y)
    p = Brush(im,transform)
    red, scarlet, amber, ivory = '#df3720','#fc5625','#ffa544','#fff4d5'
    # Лопасти хвоста.
    p.shape(path((-34,-4),(-49,-6,-50,-31,-80,-31),(-65,-22,-74,-11,-55,0),
                 (-71,4,-63,17,-77,28),(-51,26,-51,6,-34,5)),ivory,INK,1.55)
    for sign in [-1,1]:
        p.shape(path((-39,0),(-48,sign*7,-51,sign*22,-69,sign*24),
                     (-59,sign*17,-69,sign*10,-49,0)),scarlet)
        for j in range(4):
            p.line(path((-42,0),(-53,sign*4,-50-j*4,sign*14,-56-j*4,sign*(15+j*2))),amber,.8)
    # Гребень и задний плавник.
    p.shape(path((-33,-8),(-11,-15,-13,-35,14,-31),(5,-26,25,-25,28,-17)),
            scarlet,INK,1.25)
    for j in range(5):
        p.line([(j*5-18,-12),(j*4-6,-21-j*2)],amber,.9)
    p.shape(path((-6,12),(-12,25,-26,29,-35,26),(-26,21,-30,14,-24,10)),red,INK,1.2)
    body = path((-45,-5),(-20,-10,-13,-25,19,-24),(40,-24,57,-13,64,-3),
                (67,0,65,5,61,6),(46,22,17,26,-3,17),(-20,11,-27,6,-45,5))
    p.shape(body, ivory)
    p.shape(path((-44,3),(-12,1,6,29,58,7),(42,23,15,25,-3,17),(-20,11,-27,6,-44,5)),'#e7b277')
    p.shape(path((-43,-4),(-25,-10,-25,-11,-15,-15),(-6,-12,-19,-5,-14,2),
                 (-24,9,-26,0,-34,4),(-40,0)),red)
    p.shape(path((-10,-17),(1,-23,11,-24,19,-23),(35,-17,22,-10,27,-1),
                 (17,11,8,2,4,9),(-13,6,1,-5,-10,-17)),scarlet)
    p.shape(path((29,-22),(44,-21,54,-14,60,-8),(53,-5,53,2,44,1),
                 (32,0,41,-11,29,-22)),red)
    p.shape(path((-8,-16),(-6,-19,8,-23,16,-21),(9,-19,5,-17,3,-14)),amber)
    p.line(body+[body[0]],INK,1.6)
    for j in range(4):
        for m in range(5):
            x = -12+7*m+(j%2)*3
            y = -11+5*j
            p.line(arc(x,y,3.2,3.4,101,259),'#ffc274',.72)
    # Жаберная крышка, грудной плавник, глаз и усики.
    p.line(path((34,-13),(24,-1,33,13,43,13)), '#9b432a',1.45)
    p.line(path((31,-9),(26,3,34,10,40,10)), '#ffc14a',.9)
    p.shape(path((24,8),(20,23,2,38,-14,33),(-1,28,-7,11,17,6)),ivory,INK,1.35)
    p.shape(path((21,8),(15,24,5,28,-6,31),(5,24,-1,10,21,8)),scarlet)
    for j in range(3):
        p.line(path((17,10),(7+j*3,14,9-j*3,21,5-j*4,26)),amber,.9)
    p.oval(48,-3,5.5,5.6,ivory, INK,.95)
    p.oval(49,-3,3.7,3.9, INK)
    p.oval(50,-4.6,1.4,1.4,'white')
    p.line(path((65,2),(63,2,60,4,57,2)),INK,1.25)
    p.line(path((61,5),(58,10,69,15,73,9)),INK,1.05)
    p.line(path((59,6),(54,21,68,21,67,26)),INK,1.05)


def surface(p, u, seed):
    rng = Random(seed+5)
    p.line([(0,269),(W,269)], '#91c7ac',1.4)
    for j in range(125):
        x = rng.uniform(-20,326) + sin(.28*u+j)*4
        y = rng.uniform(270,405)
        w = rng.uniform(5,35)
        p.line([(x,y),(x+w,y)],rng.choice(['#23808a','#19626e','#0a4053']),rng.uniform(.45,1.25))
    for j in range(42):
        a = j/42
        x = 160 + rng.uniform(-1,1)*(12+a*25)+sin(u*.36+j)*5
        y = 270 + a**1.55*116
        w = rng.uniform(5,27)*(1-a*.56)
        color = rng.choice([GOLD,'#fff1bb','#f7b970','#ffe4a4'] if a<.62 else ['#d99858','#7c967d'])
        p.shape([(x-w,y),(x+w,y-.4),(x+w*.1,y+rng.uniform(.65,2.2))],color)
    for j in range(3):
        sparkle(p, 160 + 13*sin(5*j), 283+j*22, 3+1.7*sin(u*.6+j*3), '#fff7cd')


def splash(p, x, dt, seed, count):
    if dt<0 or dt>13:
        return
    rng = Random(seed)
    for j in range(4):
        r = (dt-1.14*j)*8+10
        if 0<r<111:
            for lo,hi in [(8,146),(154,218),(229,309),(313,354)]:
                color = '#417e81' if r>80 else ('#97decd' if j%2 else FOAM)
                p.line(arc(x,276,r,r*.245,lo,hi),color,1.4 if r<65 else .8)
    size = max(0,sin(pi*min(1,dt/7)))**1.3
    if size>.02:
        for side in (-1,1):
            def jet(x1,y1):
                return (x+side*x1*(.51+dt*.16),274+y1*size)
            for n in range(3):
                length = 19+12*n
                h = (48-9*n)*(1+.2*side)
                pts = path((4+n*8,3),(length*.6,-5,length*.45,-h*.97,length,-h),
                           (length*.64,-h*.66,length*.6,-4,length+12,2))
                q = [jet(*v) for v in pts]
                p.shape(q, '#50babc')
                p.line(q[:24], FOAM, 1.65)
                p.line(q[23:], '#9bdfcd', 1)
        for j in range(15):
            p.oval(x+rng.uniform(-37,37),274+rng.uniform(-2,3),rng.uniform(2,9),rng.uniform(.5,3), FOAM)
    for j in range(count):
        dtj = dt-rng.random()*1.6
        vx = rng.uniform(-11,11)
        vy = rng.uniform(11,36)
        x1 = x + vx*dtj
        y1 = 271-vy*dtj+3.55*dtj**2
        r = rng.uniform(.62,1.95)
        if dtj>0 and y1<271:
            p.oval(x1,y1,r,r*1.32, FOAM if j%3 else '#8fe9df')


def frame(i, t, g):
    u = i*23/max(g["frames"]-1,1)
    im = stage(g["seed"],g["count"]).copy()
    p = Brush(im)
    surface(p,u,g["seed"])
    lake = im.crop((0,269*S,W*S,H*S))
    koi(im,u)
    wet = im.crop((0,269*S,W*S,H*S))
    im.paste(Image.blend(wet,lake,.31),(0,269*S))
    splash(p,68,u-3,21,g["count"])
    splash(p,247,u-16,42,g["count"])
    if 6<u<17:
        rng = Random(44)
        for j in range(17):
            v = j/17
            a = 63+(u-6)*11-v*66
            b = 193+55*v*v+1.9*(u-11)**2+rng.uniform(-17,17)
            r = rng.uniform(.5,1.55)
            if b<264:
                p.oval(a,b,r,r*1.22,FOAM)
    # Тонкие гребни на переднем плане.
    for j in range(3):
        y0 = 363+j*15
        phase = u*.12+j*2.1
        pts = [(x, y0+5*sin(x/23+phase)+3*cos(x/13+phase)-.0007*(x-160)**2)
               for x in range(-1,322)]
        p.shape(pts+[(321,407),(-1,407)],['#105067','#0e354e','#0b223b'][j])
        p.line(pts,['#50999b','#438b8e','#317076'][j],1.15)
        for k in range(4):
            start = 12+74*k+10*j
            p.line([(x,y+4) for x,y in pts[start:start+44]],'#29677b',.75)
    image = im.resize((g["width"],g["height"]),Image.Resampling.LANCZOS)
    grain = np.random.default_rng(g["seed"]).normal(0,2.8,(image.height,image.width,1))
    return Image.fromarray(np.clip(np.asarray(image)+grain,0,255).astype('uint8'))
