"""Локальный проезд камеры с мягким светом на исходном снимке."""
from functools import lru_cache
from math import pi, sin, cos
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter,ImageOps


@lru_cache(maxsize=2)
def source(w,h):
    with Image.open(Path(__file__).with_name("source.png")) as im:
        rgba=im.convert("RGBA")
    backdrop=Image.new("RGB",rgba.size,"#081321")
    backdrop.paste(rgba,(0,0),rgba.getchannel("A"))
    bg=ImageOps.fit(backdrop,(w,h)).filter(ImageFilter.GaussianBlur(max(1,w*.04)))
    canvas=Image.blend(bg,Image.new("RGB",bg.size,"#040c15"),.51)
    layer=ImageOps.contain(backdrop,(w,h),Image.Resampling.LANCZOS)
    canvas.paste(layer,((w-layer.width)//2,(h-layer.height)//2))
    return canvas


def frame(i,t,g):
    w,h=g["width"],g["height"]
    u=i/g["frames"]
    p=.5-.5*cos(2*pi*u)
    z=1+.074*p
    x=(w-w/z)*(.5+.24*sin(2*pi*u))
    y=(h-h/z)*.35
    im=source(w,h).transform((w,h),Image.Transform.EXTENT,(x,y,x+w/z,y+h/z),Image.Resampling.BICUBIC)
    yy,xx=np.ogrid[:h,:w]
    light=np.exp(-((xx/w+.28*yy/h-(2.1*u-.41))/.098)**2)*p
    a=np.asarray(im,dtype="float32")
    return Image.fromarray((a+(255-a)*light[...,None]*[.17,.19,.23]).clip(0,255).astype("uint8"))
