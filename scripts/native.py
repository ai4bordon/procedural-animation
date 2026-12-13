"""Поиск локального компилятора и сборка доверенного исходника сцены."""
import hashlib
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile

METALS = ("gold", "silver", "copper", "teal")
HERE = Path(__file__).resolve().parent


def compiler():
    if os.name == "nt":
        if shutil.which("cl") and os.environ.get("INCLUDE"):
            return "msvc", ""
        where = Path(os.environ.get("ProgramFiles(x86)", "")) / "Microsoft Visual Studio/Installer/vswhere.exe"
        if where.is_file():
            found = subprocess.run([str(where), "-latest", "-products", "*",
                "-requires", "Microsoft.VisualStudio.Component.VC.Tools.x86.x64",
                "-property", "installationPath", "-utf8"], capture_output=True)
            root = found.stdout.decode("utf-8-sig").strip()
            setup = Path(root) / "VC/Auxiliary/Build/vcvars64.bat"
            if found.returncode == 0 and root and setup.is_file():
                return "msvc", str(setup)
    for name in ("g++","clang++"):
        path = shutil.which(name)
        if path:
            return "cxx", path
    return None, None


def compile_scene(job):
    kind, tool = compiler()
    if not kind:
        raise RuntimeError("Для 3D нужен локальный компилятор C++17. В Windows подходит Visual Studio Build Tools с C++ x64.")
    sources = ("model.cpp", "studio.hpp")
    key = hashlib.sha256((platform.platform()+str((kind,tool))).encode())
    for name in sources:
        key.update((job/name).read_bytes())
    key.update(Path(__file__).read_bytes())
    suffix = ".dll" if os.name=="nt" else ".dylib" if sys.platform=="darwin" else ".so"
    cache = job/".native"
    cache.mkdir(exist_ok=True)
    target = cache/(key.hexdigest()+suffix)
    if target.is_file():
        return target
    with tempfile.TemporaryDirectory(dir=cache) as folder:
        tmp = Path(folder)
        for name in sources:
            shutil.copyfile(job/name,tmp/name)
        module = "scene"+suffix
        env = os.environ.copy()
        if kind == "msvc":
            env["MOTION_VC_SETUP"] = tool
            shutil.copyfile(HERE/"compile.cmd",tmp/"compile.cmd")
            cmd = ["cmd.exe","/d","/c","compile.cmd"]
        else:
            cmd = [tool,"-std=c++17","-O3","-fPIC","-dynamiclib" if sys.platform=="darwin" else "-shared",
                   "model.cpp","-o",module]
        proc = subprocess.run(cmd, cwd=tmp, env=env, capture_output=True)
        if proc.returncode or not (tmp/module).is_file():
            details = (proc.stdout+proc.stderr).decode("utf-8","replace")[-1500:]
            raise RuntimeError("Сборка сцены не удалась. "+details)
        os.replace(tmp/module,target)
    return target
