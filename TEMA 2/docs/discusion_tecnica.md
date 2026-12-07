# Discusión técnica de los resultados

**Actividad II — Zero Warnings — Lenguaje y compiladores (2026-II)**

## 1. Escenario y condiciones de contorno

| Condición | Valor |
|---|---|
| Algoritmo | Producto de dos matrices densas `n × n` en `f64`, orden de lazo `i-k-j` |
| Tamaño | `n = 192` → 7 077 888 multiplicaciones + 7 077 888 adiciones por iteración |
| Verificación | `checksum` de la matriz resultado: **11108244.875 en los cuatro entornos** |
| Calentamiento | Una ejecución completa antes de cronometrar (excluida de la medición) |
| Repeticiones internas | Python 2 · R 2 · Rust 2000 · JavaScript 50 · (Mojo 2000, sin ejecutar) |
| Corridas por entorno | 3 |
| Equipo | Intel Core i5-7200U @ 2.50 GHz (2 núcleos / 4 hilos), 15.89 GB RAM |
| Sistema operativo | Windows 10 Pro 22H2, build 19045, x86-64 |
| Versiones | Python 3.12.4 (CPython) · R 4.6.2 · rustc 1.100.1 (GNU, `-O -C target-cpu=native`) · Node.js 22.17.1 |

Que el `checksum` coincida **bit a bit** en los cuatro lenguajes no es un detalle:
garantiza que todos ejecutaron exactamente la misma secuencia de operaciones en
punto flotante, de modo que las diferencias de tiempo no provienen de hacer «menos
trabajo», sino de cómo cada entorno lo ejecuta.

## 2. Tabla comparativa formal

| Lenguaje | Paradigma dominante | Mecanismo de ejecución | Tiempo promedio (ms) | Factor | Memoria pico (MB) |
|---|---|---|---|---|---|
| **Rust** | Multiparadigma (imperativo, funcional) | Compilación nativa (LLVM, `opt-level=3`, AVX2) | **1.63** | 1.0× | 4.4 |
| **JavaScript** | Multiparadigma (imperativo, funcional, prototípico) | JIT (V8: Ignition + TurboFan) | **19.19** | 11.7× | 56.4 |
| **Python** | Multiparadigma (imperativo, OO, funcional) | Interpretado, bytecode CPython (VM) | **642.69** | 393.3× | 15.5 |
| **R** | Funcional / vectorizado (imperativo al usar bucles) | Interpretado, bytecode GNU R (VM) | **1055.00** | 645.7× | 5.2 |
| **Mojo** | Multiparadigma (imperativo, funcional) | Compilación nativa (MLIR + LLVM) | no ejecutado¹ | — | — |

¹ Mojo no publica binarios para Windows: en PyPI solo existen *wheels*
`manylinux` y `macosx`. El programa equivalente está en `src/mojo/matmul.mojo` y
se ejecuta con `mojo run matmul.mojo 192 2000` en Linux o macOS. Por su modelo de
ejecución (código nativo vía MLIR/LLVM, sin intérprete ni GIL) se espera que caiga
en el orden de Rust; **no se reporta una cifra porque no fue medida**, y un número
estimado en una tabla de benchmarking sería una falta de rigor.

Datos crudos por corrida: `resultados/resultados.csv`.

## 3. Variante idiomática de R: separar el lenguaje del bucle

El mismo producto matricial escrito como R idiomático (`a %*% b`, que delega en
BLAS):

| Variante | Tiempo promedio (ms) | Factor frente a Rust |
|---|---|---|
| R con bucles escalares (`matmul.R`) | **1055.00** | 645.7× |
| R vectorizado (`matmul_vectorizado.R`, `%*%`) | **5.83** | 3.6× |

**180 veces de diferencia dentro del mismo lenguaje.** Este es el hallazgo más
importante del ensayo: la penalización de R en la tabla principal **no es una
propiedad del lenguaje**, es el costo de usar el patrón equivocado para su
paradigma. R está diseñado para operar sobre vectores completos; cuando se le pide
iterar elemento por elemento, paga dos accesos con subíndice y una comprobación de
copiado por iteración.

## 4. Por qué las diferencias son de dos órdenes de magnitud

### 4.1 Rust (1.63 ms): el tipo se conoce antes de ejecutar

`f64` es un tipo concreto y `Vec<f64>` es memoria contigua. El compilador
monomorfiza, elimina los límites de los `slice` en el lazo interno y LLVM
autovectoriza con AVX2 (4 `f64` por instrucción). El resultado implica del orden de
4·10⁹ operaciones en punto flotante por segundo en un procesador de 2 núcleos a
2.5 GHz: es el techo razonable para este equipo.

### 4.2 JavaScript (19.19 ms): el JIT puede desboxear, pero no vectoriza

`Float64Array` es memoria contigua sin objetos, así que V8 compila el lazo a código
máquina con doubles en registros. La brecha de 11.7× frente a Rust proviene de las
comprobaciones de límites que el JIT no logra eliminar por completo, de la ausencia
de autovectorización y de la reoptimización de tipos en caliente. Es, sin embargo,
**33 veces más rápido que Python** con el mismo algoritmo: la compilación en
caliente sí paga.

### 4.3 Python (642.69 ms): el costo del *boxing*

Cada `float` de Python es un objeto en el heap (24 bytes de cabecera + valor), y
cada `fila_c[j] += aik * fila_b[j]` implica: desempaquetar dos objetos, ejecutar la
operación, crear un **nuevo** objeto `float` y decrementar el contador de
referencias del anterior. La lista solo guarda punteros. El intérprete, además,
despacha cada bytecode con un `switch` sobre el código de operación. El resultado
es el factor 393×.

### 4.4 R (1055.00 ms): el peor caso para su propio diseño

`c[i, j] <- c[i, j] + aik * b[k, j]` ejecuta **dos** asignaciones con subíndice, cada
una con validación de índices, verificación de copia por referencia (copy-on-write)
y propagación de `NA`. Es el patrón que R desaconseja explícitamente. Su
rendimiento en la variante vectorizada (5.83 ms) confirma que el problema era el
patrón, no el intérprete.

### 4.5 Memoria: el orden se invierte

El consumo pico no sigue el orden del tiempo:

| Lenguaje | Memoria pico | Qué contiene |
|---|---|---|
| Rust | 4.4 MB | tres buffers de `f64` (2.2 MB) + runtime mínimo |
| R | 5.2 MB | vectores `double` contiguos + intérprete |
| Python | 15.5 MB | objetos `float` (≈ 24 B cada uno) + listas de punteros + intérprete |
| JavaScript | 56.4 MB | heap de V8 + código JIT compilado + buffers |

Python necesita **3 veces más memoria que R** para los mismos números, porque
guarda objetos y no valores. JavaScript gasta 13 veces más que Rust, pero casi todo
es el costo del compilador en caliente: se paga memoria para ganar tiempo.

## 5. Lectura crítica: qué decisiones de diseño explican los números

1. **Tipado estático + compilación anticipada** eliminan el despacho dinámico y
   permiten vectorizar. Es el 1.63 ms de Rust y, por diseño, el territorio de Mojo.
2. **Compilación en caliente** recupera parte del terreno sin renunciar al tipado
   dinámico: 19.19 ms de JavaScript. El precio se paga en memoria (56.4 MB) y en el
   tiempo de arranque, que este ensayo excluye del cronómetro por el calentamiento.
3. **Interpretación pura con objetos** es el camino más costoso: 642.69 ms de
   Python. La brecha con el JIT de JavaScript (33×) mide exactamente lo que aporta
   compilar el lazo en lugar de despacharlo.
4. **El paradigma manda más que el lenguaje.** R vectorizado (5.83 ms) es 33 veces
   más rápido que Python interpretado y 180 veces más rápido que R escalar. Un
   lenguaje «lento» usado según su paradigma supera a un lenguaje «rápido» usado
   contra su paradigma. Esta es la evidencia empírica de la afirmación del
   enunciado: cada paradigma impone una forma de escribir que el compilador o el
   intérprete pueden explotar —o castigar.
5. **El propósito del lenguaje se lee en la tabla.** R nació para el análisis
   estadístico sobre vectores, y brilla cuando se le da un vector; Python nació
   para la legibilidad y la composición, y su costo aparece en el lazo apretado;
   Rust nació para el control de recursos, y su ventaja es exactamente el lazo
   apretado. Ninguno es «mejor»: cada uno optimiza el caso de uso que su diseño
   declara.

## 6. Amenazas a la validez

| Amenaza | Efecto | Mitigación aplicada |
|---|---|---|
| Un solo equipo y un solo núcleo | Los valores absolutos no son extrapolables | Se reportan factores relativos, no solo milisegundos |
| CPU de portátil (2 núcleos, 2.5 GHz) | *Throttling* térmico posible | Calentamiento previo y 3 corridas; se reporta el promedio |
| Resolución del reloj de R (`proc.time`, ms) | Redondeo en R | Se cronometran 2 iteraciones por corrida y se divide |
| Rust compilado con `target-cpu=native` (AVX2) | Favorece a Rust frente a las VM | Se declara explícitamente; sin AVX2 la diferencia seguiría siendo de dos órdenes |
| Sin BLAS ni NumPy | No se mide el techo de R/Python | Es deliberado: se compara el **mismo algoritmo escalar** en los cuatro entornos, más la variante idiomática de R como contraste |
| Mojo no ejecutable en Windows | Falta una fila medida | Se documenta el motivo y se entrega el fuente listo para Linux/macOS |

## 7. Conclusión del ensayo

En carga intensiva de punto flotante, la diferencia entre compilar y interpretar
—medida con el mismo algoritmo y verificación bit a bit— es de **393× (Python)** y
**646× (R escalar)** frente a **Rust**, mientras que un JIT moderno (**JavaScript**)
queda en **11.7×**. La mitad de esa brecha desaparece cuando el lenguaje se usa
según su paradigma: R vectorizado baja de 1055 ms a 5.83 ms. El benchmarking, por
tanto, no mide «qué lenguaje es más rápido», sino **cuánto cuesta ignorar el
paradigma para el que el lenguaje fue diseñado**.
