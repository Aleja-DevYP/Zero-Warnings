# Reproduce el escenario de pruebas completo de la Actividad II.
#
#   powershell -ExecutionPolicy Bypass -File scripts\run_all.ps1
#   powershell -ExecutionPolicy Bypass -File scripts\run_all.ps1 -N 128 -Runs 5
#
# Requiere: Python 3.10+ con psutil, R (Rscript en PATH o en D:\R),
# rustc (en PATH o en D:\cargo\bin) y opcionalmente Node.js y Mojo.

param(
    [int]$N = 192,
    [int]$Runs = 3
)

$ErrorActionPreference = 'Stop'
$raiz = Split-Path -Parent $PSScriptRoot

# Rutas de los toolchains instalados en este equipo (editar si cambian).
if (-not $env:RUSTUP_HOME) { $env:RUSTUP_HOME = 'D:\rustup' }
if (-not $env:CARGO_HOME)  { $env:CARGO_HOME  = 'D:\cargo' }
if (Test-Path 'D:\cargo\bin') { $env:PATH = "D:\cargo\bin;$env:PATH" }

Write-Host '== Compilando Rust ==' -ForegroundColor Cyan
& rustc -O -C target-cpu=native "$raiz\src\rust\matmul.rs" -o "$raiz\src\rust\matmul.exe"

Write-Host '== Ejecutando el arnes de medicion ==' -ForegroundColor Cyan
python "$raiz\scripts\bench.py" --n $N --runs $Runs

Write-Host ''
Write-Host 'Resultados en resultados\resultados.csv y resultados\resultados.md' -ForegroundColor Green
Write-Host 'Variante vectorizada de R (contraste, no entra en la tabla principal):' -ForegroundColor Green
& Rscript "$raiz\src\r\matmul_vectorizado.R" $N 20
