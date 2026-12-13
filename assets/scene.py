"""Стартовая сцена. Частицы формируют стеклянную звезду."""
from math import sin, cos, pi
from functools import lru_cache
import numpy as np
from PIL import Image, ImageFilter, ImageOps, ImageDraw
from studio import ease, spring, gloss, put


@lru_cache(maxsize=4)
def stage(w,h,seed,count):
    rng = np.random.default_rng(seed)
    y,x = np.mgrid[:h,:w].astype('f')
    x = x/w-.5
    y = y/h-.5
    glow = np.exp(-7*x*x-10*y*y)
    color = np.array([4,7,21])+glow[...,None]*np.array([7,44,70])
    color += np.exp(-18*(x-.28)**2-20*(y-.15)**2)[...,None]*[47,11,17]
    color += rng.normal(0,1,(h,w,1))
    bg = Image.fromarray(color.clip(0,255).astype('uint8')).convert("RGBA")
    return bg,rng.random((count,4))


def frame(i,t,g):
    w,h = g["width"],g["height"]
    p = i/max(1,g["frames"]-1)
    bg,particles = stage(w,h,g["seed"],g["count"])
    im = bg.copy()
    unit = min(w,h)
    y0 = h*.475
    draw = ImageDraw.Draw(im)
    for a,r,k,b in particles:
        f = ease(.03+.14*r,.50+.13*b,p)
        ang = 2*pi*(a+.68*f)+p*.8
        dist = unit*((.32+.14*k)*(1-f)+f*.055)
        x = w/2+dist*cos(ang)
        y = y0+dist*sin(ang)
        radius = unit*(.003+.010*r)*(1-f)
        if radius>.4:
            c = (255,180,86) if k>.55 else (106,230,255)
            draw.ellipse((x-radius,y-radius,x+radius,y+radius),fill=c)
    grow = ease(.22,.65,p)
    if grow>.01:
        size = max(24,round(unit*grow*(.74+.055*spring(p-.65,45,8))))
        y,x = np.mgrid[:size,:size].astype('f')*(2/size)-1
        angle = np.arctan2(y,x)+pi/2+1.5*(1-grow)+.16*sin(p*7)
        radius = .72+.155*grow*np.cos(5*angle)
        field = (radius**2-x*x-y*y)*.47
        sprite = gloss(field,g.get("color",[23,200,246]),light=.29*sin(7*p))
        blur = sprite.resize((size,max(2,size//7))).filter(ImageFilter.GaussianBlur(max(1,size//42)))
        blur.putalpha(blur.getchannel("A").point(lambda c: int(c*.23)))
        put(im,ImageOps.flip(blur),w/2,y0+size*.49)
        put(im,sprite,w/2,y0+unit*.034*spring(p-.65,33,6))
    return im.convert("RGB")
