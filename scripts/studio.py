"""Геометрия, освещение и движение. Координаты Y направлены вниз."""
from math import cos, sin, exp
import numpy as np
from PIL import Image


def ease(a, b, x):
    k = min(1.,max(0.,(x-a)/(b-a)))
    return k*k*(3-2*k)


def spring(t, frequency=22, decay=5):
    return 0. if t <= 0 else sin(frequency*t)*exp(-decay*t)


def joint(anchor, length, angle):
    return anchor[0]+length*cos(angle), anchor[1]+length*sin(angle)


def capsule(x, y, start, end, radius):
    dx, dy = end[0]-start[0], end[1]-start[1]
    u, v = x-start[0], y-start[1]
    k = np.clip((u*dx+v*dy)/max(dx*dx+dy*dy,1e-9),0.,1.)
    return radius**2-(u-k*dx)**2-(v-k*dy)**2


def union(a, b, radius=.03):
    return np.maximum(a,b)+np.maximum(radius-np.abs(a-b),0)**2/(4*radius)


def gloss(field, rgb, light=0., absorption=2.2):
    """Из квадрата глубины получить полупрозрачный объём с двумя отражателями."""
    d = np.sqrt(np.maximum(field,0))
    step = 2/field.shape[1]
    y,x = np.gradient(-d,step)
    z = 1/np.sqrt(1+x*x+y*y)
    x *= z
    y *= z
    rx,ry = 2*x*z,2*y*z
    spec = np.exp(-((rx+.52-light)/.145)**4-((ry+.48)/.39)**4)
    spec += .69*np.exp(-((rx-.87)/.063)**4-((ry+.1)/.52)**4)
    rim = (1-z)**2
    tr = np.exp(-absorption*d)
    color = np.array(rgb,dtype='f')*(.37+1.13*tr+.16*z-.17*y)[...,None]
    color += (spec+.16*rim)[...,None]*np.array([240,249,255],dtype='f')
    color += (tr**3)[...,None]*np.array([124,94,67],dtype='f')
    alpha = np.clip(field*1.15/step,0,1)
    return Image.fromarray(np.dstack([color,alpha*255]).clip(0,255).astype('uint8'))


def put(canvas, sprite, x, y):
    canvas.alpha_composite(sprite,(round(x-sprite.width/2),round(y-sprite.height/2)))
