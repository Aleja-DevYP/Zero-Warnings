# Actividad II - variante idiomatica de R (complemento del ensayo).
#
# Resuelve el mismo producto matricial, pero delegando en el operador %*%
# (BLAS/LAPACK) en lugar de recorrer los indices con bucles. No forma parte de
# la tabla comparativa principal, que usa el mismo algoritmo escalar en los
# cuatro entornos; sirve para separar dos costos distintos:
#
#   - el costo del bucle escalar interpretado (medido en matmul.R), y
#   - el costo del calculo matricial optimizado (medido aqui).
#
# Uso:
#   Rscript matmul_vectorizado.R [n] [reps]

construir <- function(n) {
  i <- 0:(n - 1)
  a <- outer(i, i, function(x, y) ((x + y) %% 7) * 0.5 + 0.25)
  b <- outer(i, i, function(x, y) ((x * y) %% 5) * 0.25 + 0.5)
  list(a = a, b = b)
}

args <- commandArgs(trailingOnly = TRUE)
n <- if (length(args) >= 1) as.integer(args[1]) else 192L
reps <- if (length(args) >= 2) as.integer(args[2]) else 20L

datos <- construir(n)

# calentamiento: no se cronometra.
c <- datos$a %*% datos$b

t0 <- proc.time()[["elapsed"]]
for (r in 1:reps) {
  c <- datos$a %*% datos$b
}
t1 <- proc.time()[["elapsed"]]

total <- 0.0
for (i in 1:n) {
  for (j in 1:n) {
    total <- total + c[i, j]
  }
}

cat(sprintf("checksum %.6f\n", total))
cat(sprintf("ms_per_iter %.3f\n", (t1 - t0) * 1000.0 / reps))
cat(sprintf("n %d\n", n))
cat(sprintf("reps %d\n", reps))
