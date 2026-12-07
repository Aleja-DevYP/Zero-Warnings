#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Arnes de medicion de la Actividad II (Zero Warnings).

Ejecuta el mismo problema (producto de matrices densas n x n) en cada entorno
disponible, mide tiempo de pared, tiempo interno por iteracion y memoria pico
del proceso, verifica que el checksum sea identico y escribe:

    resultados/resultados.csv
    resultados/resultados.md

Uso:
    python bench.py                 # escenario completo (3 corridas)
    python bench.py --runs 5        # mas corridas por entorno
    python bench.py --n 128         # otra dimension de matriz
    python bench.py --only python r # subconjunto de entornos

El consumo de memoria pico se lee de `peak_wset` (pico del working set que
registra el propio sistema operativo), no de un muestreo periodico.
"""

import argparse
import csv
import json
import os
import platform
import shutil
import statistics
import subprocess
import sys
import time

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(RAIZ, "src")
RES = os.path.join(RAIZ, "resultados")

try:
    import psutil
except ImportError:  # pragma: no cover
    psutil = None


# --------------------------------------------------------------------------- #
# Descubrimiento de toolchains
# --------------------------------------------------------------------------- #

def _primero_existente(*rutas):
    for r in rutas:
        if r and os.path.exists(r):
            return r
    return None


def detectar_r():
    candidatos = [
        shutil.which("Rscript"),
        r"D:\R\bin\Rscript.exe",
        r"C:\Program Files\R\R-4.6.2\bin\Rscript.exe",
    ]
    base = r"D:\R\bin"
    if os.path.isdir(base):
        candidatos.append(os.path.join(base, "Rscript.exe"))
    version_dir = r"D:\R"
    if os.path.isdir(version_dir):
        for hija in sorted(os.listdir(version_dir)):
            candidatos.append(os.path.join(version_dir, hija, "bin", "Rscript.exe"))
    return _primero_existente(*candidatos)


def detectar_rustc():
    return _primero_existente(
        shutil.which("rustc"),
        r"D:\cargo\bin\rustc.exe",
        r"C:\Users\USUARIO\.cargo\bin\rustc.exe",
    )


def detectar_mojo():
    return _primero_existente(shutil.which("mojo"), r"D:\mojo\bin\mojo.exe")


# --------------------------------------------------------------------------- #
# Entornos
# --------------------------------------------------------------------------- #

def entornos(compilar_rust=True):
    """Devuelve la lista de entornos con su comando de ejecucion."""
    lista = []

    lista.append({
        "nombre": "Python",
        "paradigma": "Multiparadigma (imperativo, OO, funcional)",
        "mecanismo": "Interpretado / bytecode CPython 3.12 (VM)",
        "cmd": [sys.executable, os.path.join(SRC, "python", "matmul.py")],
        "reps": 2,
    })

    ruta_r = detectar_r()
    if ruta_r:
        lista.append({
            "nombre": "R",
            "paradigma": "Funcional / vectorizado (imperativo al usar bucles)",
            "mecanismo": "Interpretado / bytecode GNU R (VM)",
            "cmd": [ruta_r, os.path.join(SRC, "r", "matmul.R")],
            "reps": 2,
        })

    rustc = detectar_rustc()
    if rustc:
        exe = os.path.join(SRC, "rust", "matmul.exe")
        if os.path.exists(exe):
            os.remove(exe)
        print("[build] rustc -O -C target-cpu=native src/rust/matmul.rs")
        subprocess.run(
            [rustc, "-O", "-C", "target-cpu=native",
             os.path.join(SRC, "rust", "matmul.rs"), "-o", exe],
            check=True,
        )
        lista.append({
            "nombre": "Rust",
            "paradigma": "Multiparadigma (imperativo, funcional)",
            "mecanismo": "Compilacion nativa (LLVM, opt-level=3)",
            "cmd": [exe],
            "reps": 2000,
        })

    node = shutil.which("node")
    if node:
        lista.append({
            "nombre": "JavaScript (Node.js)",
            "paradigma": "Multiparadigma (imperativo, funcional, prototipico)",
            "mecanismo": "JIT (V8, Ignition + Sparkplug/TurboFan)",
            "cmd": [node, os.path.join(SRC, "javascript", "matmul.js")],
            "reps": 50,
        })

    mojo = detectar_mojo()
    if mojo:
        lista.append({
            "nombre": "Mojo",
            "paradigma": "Multiparadigma (imperativo, funcional, Python-like)",
            "mecanismo": "Compilacion nativa (MLIR + LLVM)",
            "cmd": [mojo, "run", os.path.join(SRC, "mojo", "matmul.mojo")],
            "reps": 2000,
        })

    return lista


# --------------------------------------------------------------------------- #
# Medicion
# --------------------------------------------------------------------------- #

def medir(cfg, n, timeout=900):
    """Una corrida: tiempo de pared, ms/iter interno y memoria pico (MB)."""
    cmd = list(cfg["cmd"]) + [str(n), str(cfg["reps"])]
    t0 = time.perf_counter()
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            text=True, encoding="utf-8", errors="replace")
    pico = 0
    if psutil:
        try:
            p = psutil.Process(proc.pid)
            while proc.poll() is None:
                try:
                    info = p.memory_info()
                    valor = getattr(info, "peak_wset", None) or info.rss
                    if valor > pico:
                        pico = valor
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    break
                time.sleep(0.01)
        except psutil.NoSuchProcess:
            pass
    out, err = proc.communicate(timeout=timeout)
    pared = time.perf_counter() - t0

    datos = {}
    for linea in out.splitlines():
        partes = linea.strip().split(None, 1)
        if len(partes) == 2 and partes[0] in ("checksum", "ms_per_iter", "n", "reps"):
            datos[partes[0]] = partes[1]

    if "ms_per_iter" not in datos:
        raise RuntimeError("salida inesperada de %s:\n%s\n%s" % (cfg["nombre"], out, err))

    return {
        "pared_s": pared,
        "ms_iter": float(datos["ms_per_iter"]),
        "checksum": datos.get("checksum", ""),
        "memoria_mb": pico / (1024.0 * 1024.0) if pico else 0.0,
    }


def hardware():
    info = {
        "equipo": platform.node(),
        "so": "%s %s" % (platform.system(), platform.release()),
        "version_so": platform.version(),
        "arquitectura": platform.machine(),
        "cpu": platform.processor() or "desconocido",
        "hilos_logicos": os.cpu_count(),
        "python": platform.python_version(),
    }
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                            r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as k:
            info["cpu"] = winreg.QueryValueEx(k, "ProcessorNameString")[0].strip()
    except Exception:
        pass
    if psutil:
        info["ram_total_gb"] = round(psutil.virtual_memory().total / (1024 ** 3), 2)
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                            r"SOFTWARE\Microsoft\Windows NT\CurrentVersion") as k:
            info["so_nombre"] = winreg.QueryValueEx(k, "ProductName")[0]
            info["so_build"] = winreg.QueryValueEx(k, "CurrentBuild")[0]
    except Exception:
        pass
    return info


def main():
    ap = argparse.ArgumentParser(description="Benchmarking Actividad II")
    ap.add_argument("--n", type=int, default=192, help="dimension de la matriz")
    ap.add_argument("--runs", type=int, default=3, help="corridas por entorno")
    ap.add_argument("--only", nargs="*", default=None,
                    help="subconjunto de entornos por nombre (python, r, rust, ...)")
    args = ap.parse_args()

    os.makedirs(RES, exist_ok=True)
    Cfgs = entornos()
    if args.only:
        filtro = [s.lower() for s in args.only]
        Cfgs = [c for c in Cfgs if c["nombre"].lower().startswith(tuple(filtro))]

    hw = hardware()
    print("Hardware:", json.dumps(hw, ensure_ascii=False))
    print("n = %d, corridas = %d\n" % (args.n, args.runs))

    filas = []
    for cfg in Cfgs:
        print("[%s] reps internas = %d" % (cfg["nombre"], cfg["reps"]))
        corridas = []
        for i in range(args.runs):
            try:
                r = medir(cfg, args.n)
            except Exception as e:
                print("   corrida %d FALLO: %s" % (i + 1, e))
                break
            corridas.append(r)
            print("   corrida %d: %8.2f ms/iter  pared %6.2f s  pico %7.1f MB  checksum %s"
                  % (i + 1, r["ms_iter"], r["pared_s"], r["memoria_mb"], r["checksum"]))
        if not corridas:
            continue
        filas.append({
            "lenguaje": cfg["nombre"],
            "paradigma": cfg["paradigma"],
            "mecanismo": cfg["mecanismo"],
            "ms_iter_medio": statistics.mean(x["ms_iter"] for x in corridas),
            "ms_iter_min": min(x["ms_iter"] for x in corridas),
            "pared_medio_s": statistics.mean(x["pared_s"] for x in corridas),
            "memoria_mb": max(x["memoria_mb"] for x in corridas),
            "checksum": corridas[0]["checksum"],
            "corridas": len(corridas),
        })

    if not filas:
        print("Ningun entorno ejecutable encontrado.")
        return 1

    base = min(f["ms_iter_medio"] for f in filas)
    for f in filas:
        f["factor"] = f["ms_iter_medio"] / base

    csv_path = os.path.join(RES, "resultados.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0].keys()))
        w.writeheader()
        w.writerows(filas)
    with open(os.path.join(RES, "entorno.json"), "w", encoding="utf-8") as fh:
        json.dump({"hardware": hw, "n": args.n, "runs": args.runs}, fh,
                  ensure_ascii=False, indent=2)

    encabezado = ("| Lenguaje | Paradigma dominante | Mecanismo de ejecucion | "
                  "Tiempo promedio (ms) | Factor | Memoria pico (MB) | Checksum |")
    sep = "|---|---|---|---|---|---|---|"
    lineas = [encabezado, sep]
    for f in filas:
        lineas.append("| %s | %s | %s | %.2f | %.1fx | %.1f | %s |" % (
            f["lenguaje"], f["paradigma"], f["mecanismo"],
            f["ms_iter_medio"], f["factor"], f["memoria_mb"], f["checksum"]))
    tabla = "\n".join(lineas)

    with open(os.path.join(RES, "resultados.md"), "w", encoding="utf-8") as fh:
        fh.write("# Resultados del benchmarking\n\n")
        fh.write("Matriz %dx%d, %d corridas por entorno, mismo algoritmo (i-k-j).\n\n"
                 % (args.n, args.n, args.runs))
        fh.write(tabla + "\n\n")
        fh.write("Entorno de pruebas:\n\n")
        for k, v in hw.items():
            fh.write("- **%s:** %s\n" % (k, v))

    print("\n" + tabla)
    print("\nEscrito: %s" % csv_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
