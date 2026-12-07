# Resultados del benchmarking

Matriz 192x192, 3 corridas por entorno, mismo algoritmo (i-k-j).

| Lenguaje | Paradigma dominante | Mecanismo de ejecucion | Tiempo promedio (ms) | Factor | Memoria pico (MB) | Checksum |
|---|---|---|---|---|---|---|
| Python | Multiparadigma (imperativo, OO, funcional) | Interpretado / bytecode CPython 3.12 (VM) | 642.69 | 393.3x | 15.5 | 11108244.875000 |
| R | Funcional / vectorizado (imperativo al usar bucles) | Interpretado / bytecode GNU R (VM) | 1055.00 | 645.7x | 5.2 | 11108244.875000 |
| Rust | Multiparadigma (imperativo, funcional) | Compilacion nativa (LLVM, opt-level=3) | 1.63 | 1.0x | 4.4 | 11108244.875000 |
| JavaScript (Node.js) | Multiparadigma (imperativo, funcional, prototipico) | JIT (V8, Ignition + Sparkplug/TurboFan) | 19.19 | 11.7x | 56.4 | 11108244.875000 |

Entorno de pruebas:

- **equipo:** DESKTOP-KOHJ357
- **so:** Windows 10
- **version_so:** 10.0.19045
- **arquitectura:** AMD64
- **cpu:** Intel(R) Core(TM) i5-7200U CPU @ 2.50GHz
- **hilos_logicos:** 4
- **python:** 3.12.4
- **ram_total_gb:** 15.89
- **so_nombre:** Windows 10 Pro
- **so_build:** 19045
