# Actividad II - Benchmarking: R, Python, Rust y Mojo

Implementación comparativa de multiplicación de matrices densas (400x400) con triple bucle escalar para evaluar diseño morfológico, sintáctico y rendimiento de ejecución.

## Requisitos (Ubuntu Linux / Google Colab)
- Python 3 (python3)
- R (r-base-core / Rscript)
- Rust (rustc)
- Mojo (mojo)
- GNU time (/usr/bin/time)

## Compilación y Reproducción

    # Compilar Rust con optimización nivel 3
    rustc -C opt-level=3 rust/main.rs -o rust/main

    # Compilar Mojo a binario nativo
    mojo build mojo/main.mojo -o mojo/main

    # Ejecutar benchmark completo (3 corridas por lenguaje)
    chmod +x run_benchmark.sh
    ./run_benchmark.sh
