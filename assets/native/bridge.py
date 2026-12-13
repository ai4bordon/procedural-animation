"""Запуск скомпилированной сцены в отдельном проекте."""
import ctypes as ct
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from native import compile_scene, METALS


@lru_cache(maxsize=1)
def load():
    lib = ct.CDLL(str(compile_scene(Path(__file__).resolve().parent)))
    lib.paint.argtypes = [ct.c_void_p,ct.c_int,ct.c_int,ct.c_float,
                          ct.c_int,ct.c_int,ct.c_int,ct.c_float,ct.c_float,ct.c_float]
    lib.paint.restype = ct.c_int
    return lib


def frame(i, t, g):
    w,h = g["width"], g["height"]
    factor = g.get("supersample",1)
    if not 1 <= factor <= 3:
        raise ValueError("Масштаб рендера от 1 до 3")
    rw,rh = round(w*factor),round(h*factor)
    if rw*rh > 32000000:
        raise ValueError("Уменьшите размер кадра или масштаб рендера")
    if not 1 <= g["count"] <= 10000:
        raise ValueError("Число капель от 1 до 10000")
    a = np.empty((rh,rw,3),np.uint8)
    # Пересчёт времени сохраняет все ключевые события при другой длительности сцены.
    time = i*12/g["frames"]
    result = load().paint(a.ctypes.data,rw,rh,time,g["count"],g["seed"],
                          METALS.index(g["material"]),g.get("exposure",1.),
                          g.get("roughness",.13),g.get("bloom",.127))
    if result != 0:
        raise RuntimeError("Ошибка 3D-рендера. Проверьте доступную память и геометрию")
    image = Image.fromarray(a)
    if factor>1:
        image=image.resize((w,h),Image.Resampling.LANCZOS)
    return image.filter(ImageFilter.UnsharpMask(radius=1.05,percent=g.get("sharpness",32),threshold=5))
