def multiplicar_matrices(n: int) -> float:
    if n <= 0:
        return 0.0

    size = n * n
    a = [((idx % 100) + 1) * 0.5 for idx in range(size)]
    b = [(((idx * 3) % 100) + 1) * 0.25 for idx in range(size)]
    c = [0.0] * size

    for i in range(n):
        row_offset = i * n
        for j in range(n):
            suma = 0.0
            for k in range(n):
                suma += a[row_offset + k] * b[k * n + j]
            c[row_offset + j] = suma

    checksum = 0.0
    for val in c:
        checksum += val

    return checksum


def main() -> None:
    n = 400
    resultado = multiplicar_matrices(n)
    if resultado > 0.0:
        print(f"Python Checksum: {resultado:.2f}")
    else:
        print("Error en el calculo")


if __name__ == "__main__":
    main()
