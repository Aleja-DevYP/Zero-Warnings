#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Actividad II - carga intensiva de referencia (Python 3).

Resuelve el problema comun del benchmarking: multiplicacion de dos matrices
densas de punto flotante de doble precision (n x n), con orden de lazo i-k-j
identico en los cuatro entornos comparados.

Uso:
    python matmul.py [n] [reps]

    n     dimension de la matriz cuadrada (por omision 192)
    reps  numero de multiplicaciones completas a cronometrar (por omision 1)

Salida (una linea por clave, formato estable para el arnes de medicion):
    checksum <valor>
    ms_per_iter <milisegundos>
    n <dimension>
    reps <repeticiones>
"""

import sys
import time


def construir(n):
    """Matrices deterministas: evita que el resultado dependa del generador
    aleatorio y permite comparar el checksum entre lenguajes."""
    a = [[((i + j) % 7) * 0.5 + 0.25 for j in range(n)] for i in range(n)]
    b = [[((i * j) % 5) * 0.25 + 0.5 for j in range(n)] for i in range(n)]
    return a, b


def multiplicar(a, b, n):
    """Producto matricial clasico con acumulador local (i-k-j)."""
    c = [[0.0] * n for _ in range(n)]
    for i in range(n):
        fila_c = c[i]
        fila_a = a[i]
        for k in range(n):
            aik = fila_a[k]
            fila_b = b[k]
            for j in range(n):
                fila_c[j] += aik * fila_b[j]
    return c


def checksum(c, n):
    total = 0.0
    for i in range(n):
        fila = c[i]
        for j in range(n):
            total += fila[j]
    return total


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 192
    reps = int(sys.argv[2]) if len(sys.argv) > 2 else 1

    a, b = construir(n)

    # calentamiento: la primera pasada paga la creacion de objetos y la
    # traduccion inicial del interprete; no se cronometra.
    c = multiplicar(a, b, n)

    t0 = time.perf_counter()
    for _ in range(reps):
        c = multiplicar(a, b, n)
    t1 = time.perf_counter()

    print("checksum %.6f" % checksum(c, n))
    print("ms_per_iter %.3f" % ((t1 - t0) * 1000.0 / reps))
    print("n %d" % n)
    print("reps %d" % reps)


if __name__ == "__main__":
    main()
