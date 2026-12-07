# TEMA 2 — Los lenguajes de programación

**Unidad curricular:** Lenguaje y compiladores (2026-II, sección 01)
**Docente:** Félix Márquez
**Equipo:** Zero Warnings

Contenido del tema según el enunciado:

| Apartado | Contenido | Actividad |
|---|---|---|
| 2.1 | Paradigmas | Actividad I |
| 2.2 | Propósito | Actividad I / II |
| 2.3 | Estructuras morfológicas | Actividad II |
| 2.4 | Estructuras sintácticas | Actividad II |

## Estructura de esta carpeta

```
TEMA 2/
├── README.md                      esta guía
├── src/                           código fuente de los entornos analizados
│   ├── python/matmul.py
│   ├── r/matmul.R
│   ├── rust/matmul.rs
│   ├── mojo/matmul.mojo
│   └── javascript/matmul.js       (complementario, ver §4 del enunciado)
├── scripts/
│   ├── bench.py                   arnés de medición (tiempo y memoria pico)
│   └── run_all.ps1                compilación + ejecución de todo el escenario
├── docs/
│   ├── analisis_morfologico.md    análisis léxico de los cuatro lenguajes
│   ├── gramaticas_ebnf.md         jerarquía sintáctica en notación EBNF
│   └── discusion_tecnica.md       lectura crítica de los resultados
├── resultados/
│   ├── entorno.md                 hardware y sistema operativo del ensayo
│   ├── resultados.csv             mediciones crudas
│   └── resultados.md              tabla comparativa formal
├── Informe_Actividad_II_ZeroWarnings.pdf
└── Presentacion_Defensa_Actividad_II.pdf   diapositivas de la defensa oral
```

## Actividad II — Estudio morfológico, sintáctico y benchmarking

Se resuelve **el mismo problema de carga intensiva** —multiplicación de matrices
densas en punto flotante de doble precisión— en entornos con filosofías de diseño
distintas: **R, Python, Rust y Mojo**. Para cada uno se documenta:

1. **Análisis morfológico (léxico):** palabras reservadas, reglas de construcción de
   identificadores, literales admitidos y tratamiento de elementos irrelevantes
   (indentación significativa frente a delimitadores explícitos de bloque).
2. **Análisis sintáctico:** jerarquía de las estructuras de control esenciales
   (bucle, condicional, definición de subprograma) en notación EBNF.
3. **Benchmarking:** tabla comparativa con tiempo promedio de ejecución y consumo de
   memoria pico, medidos en el mismo equipo, con el mismo algoritmo y las mismas
   condiciones de contorno.

> La tabla de tiempos, el entorno de pruebas y la discusión técnica están en
> `resultados/` y `docs/`, y consolidados en el informe PDF de esta carpeta.
>
> La exposición oral de esta actividad se apoya en
> `Presentacion_Defensa_Actividad_II.pdf` (ocho diapositivas, 16:9).
