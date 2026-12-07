# Actividad II - carga intensiva de referencia (R).
#
# Mismo problema que en los demas entornos: producto de dos matrices densas de
# doble precision (n x n) con orden de lazo i-k-j, sin usar el operador %*%,
# para medir el costo del bucle escalar interpretado.
#
# Uso:
#   Rscript matmul.R [n] [reps]
#
# Salida (una linea por clave, formato estable para el arnes de medicion):
#   checksum <valor>
#   ms_per_iter <milisegundos>
#   n <dimension>
#   reps <repeticiones>

construir <- function(n) {
  # Los indices aritmeticos van de 0 a n-1 (como en los demas entornos) aunque
  # la matriz de R se indexe desde 1: asi las dos matrices contienen
  # exactamente los mismos valores que en Python, Rust y JavaScript.
  a <- matrix(0.0, nrow = n, ncol = n)
  b <- matrix(0.0, nrow = n, ncol = n)
  for (i in 0:(n - 1)) {
    for (j in 0:(n - 1)) {
      a[i + 1, j + 1] <- ((i + j) %% 7) * 0.5 + 0.25
      b[i + 1, j + 1] <- ((i * j) %% 5) * 0.25 + 0.5
    }
  }
  list(a = a, b = b)
}

# Suma en orden de fila, igual que en los demas entornos: la secuencia de
# acumulacion en punto flotante debe ser la misma para que el checksum sea
# comparable bit a bit.
suma_filas <- function(c, n) {
  total <- 0.0
  for (i in 1:n) {
    for (j in 1:n) {
      total <- total + c[i, j]
    }
  }
  total
}

multiplicar <- function(a, b, n) {
  c <- matrix(0.0, nrow = n, ncol = n)
  for (i in 1:n) {
    for (k in 1:n) {
      aik <- a[i, k]
      for (j in 1:n) {
        c[i, j] <- c[i, j] + aik * b[k, j]
      }
    }
  }
  c
}

args <- commandArgs(trailingOnly = TRUE)
n <- if (length(args) >= 1) as.integer(args[1]) else 192L
reps <- if (length(args) >= 2) as.integer(args[2]) else 1L

datos <- construir(n)

# calentamiento: no se cronometra.
c <- multiplicar(datos$a, datos$b, n)

t0 <- proc.time()[["elapsed"]]
for (r in 1:reps) {
  c <- multiplicar(datos$a, datos$b, n)
}
t1 <- proc.time()[["elapsed"]]

cat(sprintf("checksum %.6f\n", suma_filas(c, n)))
cat(sprintf("ms_per_iter %.3f\n", (t1 - t0) * 1000.0 / reps))
cat(sprintf("n %d\n", n))
cat(sprintf("reps %d\n", reps))
