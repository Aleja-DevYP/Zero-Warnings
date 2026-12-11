#!/usr/bin/env bash
set -e

RUNS=3
MEM_FILE="/tmp/bench_mem.txt"

medir() {
  local nombre="$1"
  local paradigma="$2"
  local mecanismo="$3"
  shift 3

  local total_ms=0
  local max_mem_kb=0

  echo "Ejecutando $nombre ($RUNS corridas)..." >&2

  for i in $(seq 1 $RUNS); do
    local inicio=$(date +%s%3N)
    /usr/bin/time -f "%M" -o "$MEM_FILE" "$@" > /dev/null
    local fin=$(date +%s%3N)

    local duracion=$((fin - inicio))
    local mem_kb=$(cat "$MEM_FILE")

    total_ms=$((total_ms + duracion))
    if [ "$mem_kb" -gt "$max_mem_kb" ]; then
      max_mem_kb=$mem_kb
    fi
    echo "  Corrida $i: ${duracion} ms | Pico RAM: ${mem_kb} KB" >&2
  done

  local promedio_ms=$(awk "BEGIN {printf \"%.2f\", $total_ms / $RUNS}")
  local pico_mb=$(awk "BEGIN {printf \"%.2f\", $max_mem_kb / 1024}")

  printf "| %-8s | %-34s | %-36s | %12s | %12s |\n" "$nombre" "$paradigma" "$mecanismo" "$promedio_ms" "$pico_mb"
}

echo "=== Iniciando Benchmark (Matriz 400x400, $RUNS repeticiones) ==="
TABLA=""
TABLA+="$(medir "R" "Funcional, Vectorizado, Imperativo" "Interpretado / Bytecode VM (GNU R)" Rscript r/main.R)"$'\n'
TABLA+="$(medir "Python" "Multiparadigma (OO, Imp., Func.)" "Interpretado (CPython / VM)" python3 python/main.py)"$'\n'
TABLA+="$(medir "Rust" "Multiparadigma (Imp., Funcional)" "Compilación Nativa (LLVM)" ./rust/main)"$'\n'
TABLA+="$(medir "Mojo" "Multiparadigma (Imp., Func., OO)" "Compilación Nativa (MLIR + LLVM)" ./mojo/main)"$'\n'

echo ""
echo "=== TABLA FINAL PARA EL INFORME ==="
echo "| Lenguaje | Paradigma Dominante                | Mecanismo de Ejecución y Compilación | Tiempo (ms)  | Memoria (MB) |"
echo "|----------|------------------------------------|--------------------------------------|--------------|--------------|"
printf "%s" "$TABLA"
