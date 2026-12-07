# Actividad II - carga intensiva de referencia (Mojo).
#
# Mismo problema que en los demas entornos: producto de dos matrices densas de
# doble precision (n x n) con orden de lazo i-k-j sobre buffers planos.
#
# Requiere el paquete `modular` / `mojo` (Mojo no publica binarios para Windows:
# solo Linux y macOS). Ejecucion en un entorno soportado:
#
#   modular install mojo             # o: uv pip install mojo
#   mojo run matmul.mojo 192 1
#   mojo build -O3 matmul.mojo -o matmul && ./matmul 192 1
#
# Uso:
#   mojo run matmul.mojo [n] [reps]
#
# Salida (una linea por clave, formato estable para el arnes de medicion):
#   checksum <valor>
#   ms_per_iter <milisegundos>
#   n <dimension>
#   reps <repeticiones>

from time import perf_counter_ns


fn construir_a(n: Int) raises -> List[Float64]:
    var m = List[Float64](capacity=n * n)
    for i in range(n):
        for j in range(n):
            m.append(Float64((i + j) % 7) * 0.5 + 0.25)
    return m^


fn construir_b(n: Int) raises -> List[Float64]:
    var m = List[Float64](capacity=n * n)
    for i in range(n):
        for j in range(n):
            m.append(Float64((i * j) % 5) * 0.25 + 0.5)
    return m^


fn multiplicar(a: List[Float64], b: List[Float64], n: Int) raises -> List[Float64]:
    var c = List[Float64](capacity=n * n)
    for _ in range(n * n):
        c.append(0.0)
    for i in range(n):
        for k in range(n):
            var aik = a[i * n + k]
            for j in range(n):
                c[i * n + j] += aik * b[k * n + j]
    return c^


fn main() raises:
    var args = argv()
    var n = 192
    var reps = 1
    if len(args) > 1:
        n = Int(args[1])
    if len(args) > 2:
        reps = Int(args[2])

    var a = construir_a(n)
    var b = construir_b(n)

    # calentamiento: no se cronometra.
    var warmup = multiplicar(a, b, n)

    var t0 = perf_counter_ns()
    var c = warmup
    for _ in range(reps):
        c = multiplicar(a, b, n)
    var t1 = perf_counter_ns()

    var checksum: Float64 = 0.0
    for i in range(n * n):
        checksum += c[i]

    var ms_per_iter = Float64(t1 - t0) / 1_000_000.0 / Float64(reps)

    print("checksum", checksum)
    print("ms_per_iter", ms_per_iter)
    print("n", n)
    print("reps", reps)
