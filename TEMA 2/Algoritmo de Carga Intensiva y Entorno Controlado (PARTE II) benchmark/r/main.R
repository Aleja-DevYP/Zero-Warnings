multiplicar_matrices <- function(n) {
  if (n <= 0) {
    return(0.0)
  }

  size <- n * n
  idx <- 0:(size - 1)
  a <- ((idx %% 100) + 1) * 0.5
  b <- (((idx * 3) %% 100) + 1) * 0.25
  c_mat <- numeric(size)

  for (i in 0:(n - 1)) {
    row_offset <- i * n
    for (j in 0:(n - 1)) {
      suma <- 0.0
      for (k in 0:(n - 1)) {
        suma <- suma + a[row_offset + k + 1] * b[k * n + j + 1]
      }
      c_mat[row_offset + j + 1] <- suma
    }
  }

  checksum <- 0.0
  for (val in c_mat) {
    checksum <- checksum + val
  }

  return(checksum)
}

main <- function() {
  n <- 400
  resultado <- multiplicar_matrices(n)
  if (resultado > 0.0) {
    cat(sprintf("R Checksum: %.2f\n", resultado))
  } else {
    cat("Error en el calculo\n")
  }
}

main()
