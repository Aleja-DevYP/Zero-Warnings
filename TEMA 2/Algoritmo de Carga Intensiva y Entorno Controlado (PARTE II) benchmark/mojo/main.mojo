def multiplicar_matrices(n: Int) -> Float64:
    if n <= 0:
        return 0.0

    var size = n * n
    var a = List[Float64](capacity=size)
    var b = List[Float64](capacity=size)
    var c = List[Float64](capacity=size)

    for idx in range(size):
        a.append(Float64((idx % 100) + 1) * 0.5)
        b.append(Float64(((idx * 3) % 100) + 1) * 0.25)
        c.append(0.0)

    for i in range(n):
        var row_offset = i * n
        for j in range(n):
            var suma: Float64 = 0.0
            for k in range(n):
                suma += a[row_offset + k] * b[k * n + j]
            c[row_offset + j] = suma

    var checksum: Float64 = 0.0
    for idx in range(size):
        checksum += c[idx]

    return checksum


def main():
    var n = 400
    var resultado = multiplicar_matrices(n)
    if resultado > 0.0:
        print("Mojo Checksum:", resultado)
    else:
        print("Error en el calculo")
