#!/usr/bin/env python3
"""Локальный рендер и сборка анимации."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from uuid import uuid4

sys.dont_write_bytecode = True
try:
    from PIL import Image, ImageDraw
    import numpy as np
except ImportError as err:
    sys.exit(f"Нужны Pillow и NumPy для {sys.executable}. {err}")
from sound import synth
from native import METALS, compiler

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"
VERSION = "0.2"
NATIVE = ("lotus","dragon")
PRESETS = ("star","koi","orca","photo") + NATIVE


def encoder():
    supplied = os.getenv("MOTION_FFMPEG")
    choices = [supplied] if supplied else [shutil.which("ffmpeg")]
    if not supplied:
        local = HERE.parent / "ffmpeg.local"
        if local.is_file():
            choices.insert(0, local.read_text(encoding="utf-8-sig").strip())
        try:
            import imageio_ffmpeg
            choices.append(imageio_ffmpeg.get_ffmpeg_exe())
        except (ImportError, RuntimeError, OSError):
            pass
    for candidate in choices:
        if not candidate:
            continue
        try:
            p = subprocess.run([candidate, "-version"], capture_output=True, timeout=10)
            if p.returncode == 0 and b"ffmpeg version" in p.stdout:
                return candidate
        except (OSError, subprocess.TimeoutExpired):
            pass
    raise ValueError("FFmpeg не запускается. Укажите MOTION_FFMPEG с полным путём к рабочему файлу.")


def checked(cmd):
    result = subprocess.run(cmd, capture_output=True)
    if result.returncode:
        msg = result.stderr.decode("utf-8", "replace").strip()
        raise ValueError(f"Ошибка FFmpeg ({result.returncode}) {msg[-850:]}")
    return result


def config(job):
    g = json.loads((job / "project.json").read_text(encoding="utf-8-sig"))
    if not isinstance(g, dict):
        raise ValueError("Ожидается объект в project.json")
    for key in ("width", "height", "fps", "frames"):
        if type(g.get(key)) is not int or g[key] < 1:
            raise ValueError(f"Ожидается положительное целое для {key}")
    if min(g["width"], g["height"]) < 2 or (g["width"] | g["height"]) % 2:
        raise ValueError("Для H.264 нужны чётные ширина и высота")
    if g.get("preset") in NATIVE:
        for k,lo,hi in (("exposure",.05,5),("roughness",0,1),("bloom",0,2),("sharpness",0,200)):
            if k in g and not lo<=g[k]<=hi:
                raise ValueError(f"Параметр {k} должен быть в пределах {lo}–{hi}")
    return g


def write_json(path, data):
    tmp = path.with_name("." + uuid4().hex + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def initialize(args):
    match = re.fullmatch(r"(\d+)x(\d+)", args.size)
    if not match or not math.isfinite(args.seconds) or args.seconds <= 0 or args.fps < 1:
        raise ValueError("Нужны размер ШхВ через x, положительная длительность и частота")
    w, h = map(int, match.groups())
    frames = round(args.seconds * args.fps)
    if min(w, h) < 2 or (w | h) % 2 or frames < 1:
        raise ValueError("Размеры должны быть чётными, нужен хотя бы один кадр")
    job = args.job
    job.mkdir(parents=True, exist_ok=True)
    if any(job.iterdir()):
        raise ValueError("Для init нужен новый или пустой каталог проекта")
    g = dict(width=w, height=h, fps=args.fps, frames=frames, seed=args.seed,
             count=args.count, assets=[])
    if not 1 <= args.count <= 10000:
        raise ValueError("Число частиц должно быть от 1 до 10000")
    g.update(version=VERSION, preset=args.preset)
    from score import events_for
    g.update(music=True,events=events_for(args.preset))
    if args.preset in NATIVE:
        source = ASSETS / "native"
        for filename, name in (("bridge.py","scene.py"),("studio.hpp","studio.hpp"),(args.preset+".cpp","model.cpp")):
            shutil.copyfile(source/filename,job/name)
        g.update(assets=["studio.hpp","model.cpp"],material=args.material,
                 supersample=args.supersample,exposure=1.0,roughness=.13,bloom=.127,sharpness=32)
    else:
        if args.preset == "photo":
            if not args.image or not args.image.is_file():
                raise ValueError("Для photo укажите исходное изображение через --image")
            with Image.open(args.image) as im:
                from PIL import ImageOps
                ImageOps.exif_transpose(im).convert("RGBA").save(job/"source.png")
            g["assets"]=["source.png"]
        name = "scene" if args.preset == "star" else args.preset
        shutil.copyfile(ASSETS/(name+".py"), job/"scene.py")
    write_json(job / "project.json", g)
    return dict(project=str(job), frames=frames, seconds=frames/args.fps)


def fingerprint(job, g):
    # Проекты со звуковыми событиями сохраняют кэш при смене номера выпуска.
    visual = {k:v for k,v in g.items() if k not in ("events","accents","music")} if g.get("version") and g.get("preset") else g
    digest = hashlib.sha256(json.dumps(visual, sort_keys=True).encode())
    files = [HERE / "studio.py", job / "scene.py"]
    if g.get("preset") in NATIVE:
        files += [HERE/"native.py", HERE/"compile.cmd"]
    for name in g.get("assets", []):
        file = (job / name).resolve()
        if not file.is_relative_to(job) or not file.is_file():
            raise ValueError(f"Не найден материал внутри проекта {name}")
        files.append(file)
    for path in files:
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def interval(spec, total):
    if spec is None:
        return range(total)
    pair = re.fullmatch(r"(\d+):(\d+)", spec)
    if not pair:
        raise ValueError("Диапазон задаётся как A:B включительно")
    start, end = map(int, pair.groups())
    if not 0 <= start <= end < total:
        raise ValueError(f"Допустимые номера от 0 до {total-1}")
    return range(start, end+1)


def load_scene(job, g):
    import runpy
    sys.path.insert(1, str(job))
    scene = runpy.run_path(str(job / "scene.py"))
    def draw(i):
        im = scene["frame"](i, i/g["fps"], g)
        if not isinstance(im, Image.Image) or im.size != (g["width"], g["height"]):
            raise ValueError(f"Неверный размер или тип кадра {i}")
        if im.mode != "RGB":
            raise ValueError(f"Соберите фон и слои кадра {i} в RGB")
        return im
    return draw


def frame_path(job, i):
    return job / "frames" / f"{i:06}.png"


def valid(imfile, g):
    try:
        with Image.open(imfile) as im:
            im.load()
            return im.mode == "RGB" and im.size == (g["width"], g["height"])
    except (OSError, ValueError, SyntaxError):
        return False


def stamp():
    return datetime.now().strftime("%Y%m%d-%H%M%S-%f")


def current(job, g, signature):
    path = job / "state.json"
    meta = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    return meta.get("signature") == signature and meta.get("layout") == layout(g)


def layout(g):
    return [g[k] for k in ("width", "height", "fps", "frames")]



def select_ids(args, g):
    if args.at:
        ids = [int(x) for x in args.at.split(",")]
        if any(not 0 <= v < g["frames"] for v in ids):
            raise ValueError("Номер за пределами ролика")
        return ids
    if not 1 <= args.samples <= 120:
        raise ValueError("Укажите от 1 до 120 пробных кадров")
    return np.linspace(0, g["frames"]-1, min(g["frames"], args.samples)).round().astype(int).tolist()


def sheet(job, g, args):
    ids = select_ids(args, g)
    draw = None if args.cached else load_scene(job, g)
    cols = min(5, len(ids))
    board = Image.new("RGB", (cols*252, math.ceil(len(ids)/cols)*286), "#101620")
    pen = ImageDraw.Draw(board)
    for k, i in enumerate(ids):
        im = draw(i) if draw else Image.open(frame_path(job, i)).convert("RGB")
        im.thumbnail((238, 246), Image.Resampling.LANCZOS)
        x, y = k % cols*252, k//cols*286
        board.paste(im, (x+(252-im.width)//2, y+(250-im.height)//2))
        pen.text((x+12, y+255), f"#{i:06}   {i/g['fps']:.3f} s", fill="#dcefff")
    path = job / f"sheet-{stamp()}.jpg"
    board.save(path, quality=94)
    return dict(sheet=str(path), indices=ids)


def render(job, g, args):
    signature = fingerprint(job, g)
    meta = job / "state.json"
    path = job / "frames"
    path.mkdir(exist_ok=True)
    ids = interval(args.range, g["frames"])
    missing = []
    backup = job / "history" / stamp()
    if args.range:
        if meta.exists() and json.loads(meta.read_text(encoding="utf-8")).get("signature") == "import":
            raise ValueError("Импортированный материал нужно исправить в исходном рендере и импортировать заново")
        if not meta.exists() or json.loads(meta.read_text(encoding="utf-8")).get("layout") != layout(g):
            raise ValueError("Для точечной правки нужен прежний проект того же размера и длительности")
        for i in range(g["frames"]):
            if i not in ids and not valid(frame_path(job, i), g):
                raise ValueError(f"Кадр {i} вне диапазона отсутствует или повреждён")
        backup.mkdir(parents=True)
        shutil.copy2(meta, backup)
        for i in ids:
            f = frame_path(job, i)
            if f.exists():
                shutil.copy2(f, backup)
        missing = list(ids)
    else:
        if meta.exists():
            old = json.loads(meta.read_text(encoding="utf-8"))
            if old.get("range") and not old.get("complete"):
                raise ValueError("Завершите прерванную правку через --range " + old["range"])
        if meta.exists() and not current(job, g, signature):
            raise ValueError("Сцена изменилась. Для локальной правки укажите --range A:B, для новой версии создайте отдельный проект.")
        if not meta.exists() and any(path.iterdir()):
            raise ValueError("Обнаружены чужие кадры. Импортируйте их в отдельный проект.")
        missing = [i for i in ids if not valid(frame_path(job, i), g)]
    if missing:
        draw = load_scene(job, g)
        record = dict(signature=signature, layout=layout(g), range=args.range, complete=False)
        if args.range:
            with tempfile.TemporaryDirectory(dir=job) as tmp:
                for i in missing:
                    draw(i).save(Path(tmp) / frame_path(job, i).name)
                write_json(meta, record)
                for i in missing:
                    f = frame_path(job, i)
                    os.replace(Path(tmp) / f.name, f)
        else:
            write_json(meta, record)
            for i in missing:
                f = frame_path(job, i)
                stage = path / f".{i:06}.tmp"
                draw(i).save(stage, format="PNG")
                os.replace(stage, f)
        write_json(meta, dict(record, complete=True))
    else:
        old = json.loads(meta.read_text(encoding="utf-8"))
        if not old.get("complete"):
            if old.get("range"):
                raise ValueError("Точечная правка прервана. Повторите --range " + old["range"])
            write_json(meta, dict(old, complete=True))
    return dict(rendered=len(missing), skipped=g["frames"]-len(missing),
                backup=str(backup) if backup.exists() else None)


def ingest(job, g, args):
    source = args.source.resolve()
    if not source.is_dir():
        raise ValueError("Папка исходных кадров не найдена")
    files = {}
    for f in source.iterdir():
        if f.suffix.lower() in (".png",".jpeg",".jpg") and f.stem.isdecimal():
            i = int(f.stem)
            if i in files:
                raise ValueError(f"Два файла с номером {i}")
            files[i] = f
    if not files or min(files) not in (0,1):
        raise ValueError("Нужна непрерывная нумерация от 0 или 1")
    for expected in range(min(files),min(files)+g["frames"]):
        if expected not in files:
            raise ValueError(f"Отсутствует кадр {expected}")
    if len(files)!=g["frames"]:
        raise ValueError("Число кадров не совпадает с проектом")
    path = job / "frames"
    if path.exists() or (job/"state.json").exists():
        raise ValueError("Для импорта нужен проект без рендера")
    with tempfile.TemporaryDirectory(dir=job) as tmp:
        stage = Path(tmp) / "frames"
        stage.mkdir()
        for i, n in enumerate(sorted(files)):
            with Image.open(files[n]) as im:
                if im.size != (g["width"],g["height"]):
                    raise ValueError(f"Размер кадра {n} отличается")
                im.convert("RGB").save(stage/frame_path(job,i).name)
        stage.rename(path)
    write_json(job/"state.json",dict(layout=layout(g),signature="import",complete=True))
    return dict(imported=len(files))


def export(job, g, args):
    n, fps = g["frames"], g["fps"]
    poster = args.poster if args.poster is not None else int(.8*n)
    if not 0 <= poster < n:
        raise ValueError(f"Номер постера должен быть от 0 до {n-1}")
    for i in range(n):
        if not valid(frame_path(job,i), g):
            raise ValueError(f"Кадр {i} отсутствует или повреждён. Сначала выполните render или ingest.")
    state = json.loads((job/"state.json").read_text(encoding="utf-8"))
    if not state.get("complete") or state["layout"] != layout(g):
        raise ValueError("Сборка кадров не закончена или изменились параметры")
    if state["signature"] != "import" and state["signature"] != fingerprint(job,g):
        raise ValueError("Сцена изменена. Пересчитайте её до экспорта")
    ff = encoder()
    target = args.out.resolve() if args.out else job / ("release-" + stamp())
    if target.exists():
        raise ValueError("Путь выпуска занят. Укажите новый --out")
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        release = Path(tmp) / "release"
        release.mkdir()
        sound = None
        if args.audio == "cinematic":
            from score import compose
            sound = Path(tmp)/"score.wav"
            compose(sound, n/fps, g)
        elif args.audio == "synth":
            sound = Path(tmp) / "score.wav"
            synth(sound, n/fps, g["seed"], g.get("accents", [.32,.72]))
        elif args.audio != "none":
            sound = Path(args.audio).resolve()
            if not sound.is_file():
                raise ValueError("Нет звуковой дорожки " + str(sound))
        movie = release / "film.mp4"
        base = [ff,"-hide_banner","-loglevel","error","-nostdin","-xerror"]
        cmd = base+["-framerate",str(fps),"-start_number","0","-i",str(job/"frames"/"%06d.png")]
        if sound:
            cmd += ["-i",str(sound),"-map","0:v:0","-map","1:a:0","-af","apad","-c:a","aac","-b:a","192k"]
        cmd += ["-t",str(n/fps),"-vcodec","libx264","-crf","16","-preset","fast",
                "-pix_fmt","yuv420p","-movflags","+faststart",str(movie)]
        checked(cmd)
        probe = checked(base+["-i",str(movie),"-map","0:v:0","-vcodec","rawvideo",
                            "-vf","scale=2:2","-pix_fmt","gray","-f","rawvideo","-"])
        if len(probe.stdout) != 4*n:
            raise ValueError(f"После декодирования получено {len(probe.stdout)//4} кадров вместо {n}")
        if sound:
            checked(base+["-i",str(movie),"-map","0:a:0","-f","null","-"])
        shutil.copy2(frame_path(job,poster),release/"poster.png")
        if not args.no_gif:
            gif = release/"preview.gif"
            filt = (f"fps={min(12,fps)},scale={min(400,g['width'])}:-2:flags=lanczos,"
                    "split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer:bayer_scale=3")
            checked(base+["-i",str(movie),"-filter_complex",filt,"-loop","0",str(gif)])
            with Image.open(gif) as im:
                if im.n_frames < 2 or im.info.get("loop") != 0:
                    raise ValueError("GIF статичен или без петли. Измените сцену или задайте --no-gif.")
        report = dict(version=VERSION, preset="import" if state["signature"]=="import" else g.get("preset","custom"), width=g["width"],height=g["height"],
                      frames=n, fps=fps, duration=n/fps, audio=bool(sound), poster=poster,
                      gif=not args.no_gif, signature=state["signature"])
        write_json(release/"manifest.json", report)
        release.rename(target)
    return dict(folder=str(target), **report)


def make(job, args):
    if args.out and args.out.resolve().exists():
        raise ValueError("Укажите свободный каталог выпуска")
    encoder()
    if (job/"project.json").is_file():
        initial = {"--size","--seconds","--count","--fps","--seed","--image","--preset","--material","--supersample"}
        g=config(job)
        current_flags = {arg.split("=",1)[0] for arg in sys.argv[3:]}
        expected={"--size":f"{g['width']}x{g['height']}","--seconds":g['frames']/g['fps'],
                  "--count":g.get("count"),"--seed":g.get("seed"),"--fps":g["fps"],
                  "--preset":g.get("preset"),"--material":g.get("material"),"--supersample":g.get("supersample")}
        for key in current_flags & initial:
            if key=="--seconds" and round(args.seconds*g["fps"])==g["frames"]:
                continue
            if key=="--image" or getattr(args,key[2:])!=expected[key]:
                raise ValueError("В этой папке уже есть проект. Для продолжения используйте make без параметров инициализации или выберите новую папку.")
    else:
        initialize(args)
    g=config(job)
    state_path=job/"state.json"
    imported=state_path.exists() and json.loads(state_path.read_text(encoding="utf-8")).get("signature")=="import"
    report = {"project":str(job)}
    if not imported and not args.cached:
        report.update(sheet(job,g,args))
    if not imported:
        report.update(render(job,g,args))
    args.cached=True
    saved=sheet(job,g,args)
    report["cached_sheet"]=saved["sheet"]
    report.update(export(job,g,args))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version",action="version",version="procedural-animation " + VERSION)
    commands = parser.add_subparsers(dest="cmd", required=True)
    commands.add_parser("doctor", help="Показать интерпретатор и рабочий FFmpeg")
    parsers = {}
    for name in ("init","sheet","render","ingest","export","make"):
        item = commands.add_parser(name)
        item.add_argument("job", type=Path)
        parsers[name] = item
    for start in [parsers["init"],parsers["make"]]:
        start.add_argument("--preset",choices=PRESETS,default="star")
        start.add_argument("--size",default="864x1080")
        start.add_argument("--seconds",type=float,default=6)
        start.add_argument("--fps",type=int,default=24)
        start.add_argument("--count",type=int,default=48)
        start.add_argument("--seed",type=int,default=83)
        start.add_argument("--material",choices=METALS,default="gold")
        start.add_argument("--supersample",type=float,default=1.3333333333)
        start.add_argument("--image",type=Path)
    for sample in (parsers["sheet"],parsers["make"]):
        sample.add_argument("--samples",type=int,default=8)
        sample.add_argument("--at",help="Номера кадров через запятую")
        sample.add_argument("--cached",action="store_true")
    parsers["render"].add_argument("--range", help="Первый:последний включительно, с нуля")
    parsers["ingest"].add_argument("source",type=Path)
    for target in (parsers["make"],parsers["export"]):
        target.add_argument("--poster",type=int)
        target.add_argument("--audio",default="synth" if target==parsers["export"] else "cinematic",
                            help="cinematic, synth, none или путь к файлу")
        target.add_argument("--no-gif",action="store_true")
        target.add_argument("--out",type=Path)
    parsers["make"].set_defaults(range=None)
    args = parser.parse_args()
    if args.cmd == "doctor":
        return dict(version=VERSION, python=sys.executable, ffmpeg=str(encoder()), cpp=compiler()[0], presets=PRESETS)
    args.job = args.job.resolve()
    if args.cmd in ("make","init") and args.image and args.preset!="photo":
        raise ValueError("Для файла --image укажите --preset photo")
    if args.cmd=="make":
        return make(args.job,args)
    if args.cmd == "init":
        return initialize(args)
    job = args.job
    return {"sheet":sheet,"render":render,"ingest":ingest,"export":export}[args.cmd](job,config(job),args)


if __name__ == "__main__":
    try:
        print(json.dumps(main(), ensure_ascii=False))
    except (OSError, ValueError, TypeError, KeyError, ImportError, RuntimeError) as exc:
        sys.exit("Ошибка: " + str(exc))
