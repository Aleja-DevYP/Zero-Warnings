# Tema 2 — Los lenguajes de programación

## Informe de investigación unificado: paradigmas, análisis morfológico y sintáctico, benchmarking y diseño de un DSL para drones

**Universidad Nacional Experimental de Guayana** · Vicerrectorado Académico · Coordinación General de Pregrado
**Proyecto de carrera:** Ingeniería Informática · **Unidad curricular:** Lenguaje y compiladores (2026-II, sección 01)
**Docente:** Félix Márquez · **Equipo:** Zero Warnings
**Integrantes:** Carlos Zorrilla · Eldry Valderrey · Giovanni Rinaldi
**Ciudad Guayana, diciembre de 2026**

## Resumen

Este informe consolida las tres actividades del Tema 2 de la unidad curricular Lenguaje y compiladores alrededor de una tesis común: un lenguaje de programación es un producto de ingeniería cuyas decisiones léxicas, sintácticas y semánticas tienen consecuencias medibles en el rendimiento y en la seguridad del software. La Actividad I construye una matriz descriptiva de los paradigmas imperativo, orientado a objetos, funcional, lógico y concurrente basado en actores, y analiza críticamente la convergencia multiparadigma en Rust, Python, TypeScript, Java, C#, Scala y Elixir. La Actividad II implementa el mismo algoritmo de multiplicación de matrices densas de 400 × 400 en R 4.6.2, Python 3.13.18, Rust 1.100.1 y Mojo 1.2.0; compara sus estructuras morfológicas —palabras reservadas, identificadores, literales, delimitadores y tratamiento de espacios— y formaliza en EBNF la sintaxis de funciones, condicionales y bucles de cada entorno. El benchmarking sobre hardware controlado arrojó 171,00 ms para Rust, 578,67 ms para Mojo, 11.245,00 ms para Python y 11.873,67 ms para R, con un checksum idéntico de 20.402.000.000,00 que certifica paridad matemática. La Actividad III diseña ZW-FLIGHT, un lenguaje de dominio específico para misiones de vuelo de drones, con alfabeto ASCII, treinta y cinco palabras reservadas, magnitudes con unidad adherida, gramática EBNF analizable con dos tokens de anticipación, verificación dimensional estática y cierre seguro obligatorio; se validó con dos programas completos —evasión con batería crítica y entrega con plan alterno— ejecutados en un analizador y simulador de referencia. El resultado muestra que la teoría gramatical explica tanto el costo de un bucle escalar como la conveniencia de prohibir una orden de despegue sin unidad.

## 1. Introducción

### 1.1 El lenguaje como producto de ingeniería

En los primeros cursos de programación el lenguaje aparece como un medio transparente: el estudiante aprende su sintaxis y la usa para expresar algoritmos. Esa perspectiva es suficiente mientras el problema es traducir lógica a instrucciones, pero deja de serlo cuando el objetivo es diseñar la herramienta. Desde la óptica de la construcción de compiladores, un lenguaje es una especificación formal con tres capas acopladas: un conjunto finito de lexemas que el analizador léxico reconoce, una gramática libre de contexto que el analizador sintáctico verifica y una semántica que el verificador y el tiempo de ejecución imponen. Cada capa tiene un costo y cada decisión de diseño restringe lo que el programador podrá expresar.

El Tema 2 propone recorrer ese camino en tres etapas. La primera es comparativa: entender qué modelos mentales ofrecen los paradigmas y cómo los lenguajes industriales los combinan. La segunda es empírica: medir el efecto de las decisiones de diseño sobre el rendimiento real mediante un algoritmo de carga intensiva. La tercera es constructiva: asumir el rol de diseñadores y especificar un lenguaje de dominio específico (DSL) para un sistema ciberfísico de vuelo. Las tres etapas comparten el mismo objeto de estudio —la estructura del lenguaje— y por eso este documento las presenta de forma unificada y no como tres informes independientes.

### 1.2 Los tres niveles de análisis

El nivel **morfológico o léxico** define el alfabeto y las reglas de formación de tokens. Responde preguntas aparentemente menores que tienen consecuencias profundas: ¿la indentación es sintaxis o espacio en blanco?, ¿un identificador puede contener un punto?, ¿el terminador de sentencia es obligatorio?, ¿el literal numérico transporta una unidad? Dos lenguajes con la misma semántica operacional pueden tener analizadores léxicos radicalmente distintos solo por la respuesta a esas preguntas; el caso paradigmático es Python, cuyo lexer emite tokens sintéticos `INDENT` y `DEDENT` para convertir la sangría visual en estructura.

El nivel **sintáctico** define cómo se combinan los tokens en estructuras válidas. Su formalización canónica es la gramática libre de contexto y su notación de trabajo es EBNF. Aquí se decide la precedencia de operadores, la asociatividad, la forma de cerrar los bloques y la cantidad de anticipación que necesita el analizador. Una gramática ambigua no es un defecto estético: obliga al compilador a resolver con reglas ad hoc lo que debería estar resuelto en la especificación, como ocurre con el `else` colgante en los lenguajes que no delimitan bloques.

El nivel **semántico** determina qué programas sintácticamente correctos tienen sentido. En un lenguaje de propósito general la mayor parte de esa carga recae en el sistema de tipos y en el tiempo de ejecución. En un DSL la semántica puede ser mucho más estricta: si el dominio exige magnitudes físicas, el verificador puede rechazar una altitud sin unidad antes de ejecutar una sola instrucción. Esa es la diferencia entre detectar un error en tierra y detectarlo a quince metros de altura.

### 1.3 Objetivos

El objetivo general es analizar los lenguajes de programación como artefactos diseñados, integrando la comparación de paradigmas, la medición empírica del rendimiento y la construcción de una gramática propia. Los objetivos específicos son: (a) caracterizar los paradigmas clásicos y emergentes y documentar la convergencia multiparadigma; (b) contrastar las estructuras morfológicas y sintácticas de cuatro entornos con filosofías de diseño divergentes; (c) medir el impacto de esas decisiones en un algoritmo de complejidad cúbica bajo condiciones controladas; (d) especificar un DSL para operadores de drones con alfabeto, tokens, palabras clave, gramática EBNF y semántica verificable; y (e) validar la especificación con dos programas operativos completos.

### 1.4 Metodología y organización

La Actividad I se resuelve con investigación documental y análisis crítico; la Actividad II, con un experimento reproducible de cuatro implementaciones equivalentes y tres corridas por lenguaje; la Actividad III, con diseño de lenguaje y una implementación de referencia que actúa como prueba de falsación de la especificación. El documento respeta la estructura formal exigida: resumen académico, introducción, desarrollo secuenciado de las tres actividades, conclusiones y referencias en normas APA. Los anexos conservan la tabla exhaustiva de tokens del DSL y la matriz de pruebas ejecutadas.

Una aclaración sobre el alcance de la Actividad II: la descripción general del enunciado menciona Zig y JavaScript, mientras que la sección 3.2 fija R, Python, Rust y Mojo como los cuatro entornos del estudio. Se trabajó con los cuatro lenguajes de la sección específica, que son además los que aparecen en la tabla de benchmarking modelo.

### 1.5 Consideraciones sobre inteligencia artificial y responsabilidad ética

La cátedra permite el apoyo de modelos de lenguaje para depuración y optimización, y deposita la responsabilidad final en el programador. Este equipo asumió esa regla en dos direcciones. Primero, todo resultado numérico del informe proviene de ejecuciones registradas: los tiempos de la Actividad II salen del script de benchmarking y las trazas de la Actividad III del simulador incluido en el repositorio. Segundo, cada integrante puede explicar el diseño completo y no solo la sección que redactó; la verificación se hizo mediante revisión cruzada y ejecución conjunta de los programas. Ninguna tabla, traza ni cifra de este documento se aceptó sin reproducirla.

## 2. Actividad I: matriz descriptiva y análisis paradigmático

### 2.1 Matriz comparativa de los paradigmas

%%widths 14,18,20,19,16,13
| Paradigma | Fundamento teórico | Gestión de estado y memoria | Control de flujo | Abstracción y modularidad | Lenguajes |
|---|---|---|---|---|---|
| Imperativo / Estructural | Arquitectura de Von Neumann; máquinas de estado finito y teorema de Böhm-Jacopini. | Mutabilidad explícita por asignación destructiva sobre celdas direccionables; efectos secundarios presentes. | Secuenciación estricta, selección condicional y bucles controlados por el programador. | Procedimientos, subrutinas, bloques y tipos compuestos. | C, Pascal, Fortran, Go. |
| Orientado a objetos | Simulación de entidades discretas (Simula, Smalltalk) y teoría de tipos de subtipo. | Estado encapsulado en objetos mutables; ciclo de vida por constructores o recolección de basura. | Envío de mensajes y despacho dinámico resuelto en ejecución. | Clases, interfaces, encapsulamiento, polimorfismo de inclusión y paramétrico, herencia y composición. | Smalltalk, Java, C++, C#, Python. |
| Funcional | Cálculo lambda de Church y lógica combinatoria. | Inmutabilidad por defecto; estructuras persistentes; transparencia referencial. | Evaluación de expresiones, recursión con optimización de cola, composición y evaluación perezosa. | Funciones de primer orden y de orden superior, clausuras y tipos algebraicos. | Haskell, Lisp, Clojure, OCaml, F#, Erlang. |
| Lógico / Declarativo | Lógica de predicados de primer orden, cláusulas de Horn y resolución SLD. | Sin estado mutable explícito; hechos y reglas definen relaciones sobre términos simbólicos. | Abstracción total del flujo; el motor hace búsqueda con retroceso y unificación. | Predicados, hechos, reglas y relaciones n-arias sin distinción entre entrada y salida. | Prolog, Datalog, Mercury, ASP. |
| Concurrente / Actores | Modelo de actores de Hewitt, Bishop y Steiger; cálculo π de Milner. | Aislamiento estricto del estado por actor (share-nothing); sin memoria compartida mutable. | Ejecución asíncrona gobernada por buzones y paso de mensajes inmutables. | Actores independientes, supervisores tolerantes a fallos, canales y protocolos. | Erlang, Elixir, Akka, Pony. |

### 2.2 Paradigma imperativo / estructural

El paradigma imperativo es la traducción directa del modelo de Von Neumann al lenguaje (Backus, 1978). Un programa es una sucesión de comandos que transforman el estado de la máquina; el programador decide qué variable vive en qué momento y en qué orden se ejecutan las sentencias. La programación estructurada de Dijkstra (1968) disciplinó ese flujo al sustituir el salto incondicional por tres primitivas composicionales: secuencia, selección e iteración. La operación central es la asignación destructiva, que sobrescribe el valor previo y maximiza el aprovechamiento de la jerarquía de memoria.

El costo de esa eficiencia es la dificultad de razonar sobre el programa. Cuando una subrutina modifica una variable global o un parámetro por referencia, el valor de una expresión deja de depender solo de sus argumentos; aparecen los efectos secundarios, que complican las pruebas unitarias, la verificación formal y la paralelización segura. La respuesta industrial no fue abandonar el paradigma, sino contenerlo: ámbitos locales, paso por valor por defecto y disciplinas de diseño que limitan el estado compartido.

### 2.3 Paradigma orientado a objetos

La orientación a objetos reorganiza el programa alrededor de unidades que unifican estado y comportamiento, inspiradas en la metáfora de simulación de entidades y en el paso de mensajes de Smalltalk (Kay, 1993). La abstracción basada en datos y comportamiento combinados es su rasgo distintivo: a diferencia del estilo procedimental, donde las estructuras son pasivas y las funciones operan desde fuera, aquí los atributos y los métodos conviven en una entidad cohesiva.

Sobre esa base se apoyan tres mecanismos. El encapsulamiento aplica el ocultamiento de información de Parnas (1972) y preserva invariantes de estado detrás de una interfaz pública. El polimorfismo permite que una misma firma exhiba comportamientos distintos según el tipo concreto del receptor, sea por despacho dinámico de subtipos o por instanciación paramétrica resuelta en compilación. La herencia, en cambio, ha perdido el lugar central que tuvo: las jerarquías profundas generan acoplamiento rígido —el problema de la clase base frágil— y violan con frecuencia el principio de sustitución de Liskov; por eso el diseño contemporáneo privilegia la composición de objetos pequeños sobre la herencia de implementación (Gamma et al., 1994).

### 2.4 Paradigma funcional

El paradigma funcional traslada el cálculo lambda de Church a la construcción de software: la computación es evaluación de funciones puras y no mutación de estado. La inmutabilidad por defecto elimina una clase entera de errores, porque un valor creado no puede alterarse y los cambios se representan con estructuras persistentes que comparten estructuralmente los nodos no modificados; el resultado es seguridad inherente en entornos multihilo sin bloqueos.

Las funciones son ciudadanas de primer orden: se asignan, se almacenan, se pasan como argumentos y se retornan, lo que habilita funciones de orden superior, currificación y composición. La evaluación perezosa (Hughes, 1989) difiere el cálculo hasta que el valor se demanda, y con ello permite estructuras potencialmente infinitas y una modularización más fina entre generación y consumo. La transparencia referencial cierra el conjunto: si toda expresión puede sustituirse por su valor sin alterar la semántica, el compilador queda habilitado para reordenar, memorizar y paralelizar con garantías matemáticas. Los efectos se aíslan en construcciones explícitas del sistema de tipos, como mónadas o sistemas de efectos algebraicos.

### 2.5 Paradigma lógico / declarativo

El paradigma lógico separa al máximo la especificación del problema de su mecánica de ejecución. El programador declara hechos y reglas; el motor de inferencia decide cómo demostrar un objetivo. La unificación es el mecanismo central: en lugar de asignar un valor, se busca una sustitución de variables que haga idénticos dos términos, de modo que una relación puede consultarse en varias direcciones —verificar, deducir salidas o inferir entradas—.

La ejecución se apoya en la resolución SLD sobre cláusulas de Horn, un subconjunto computable de la lógica de predicados. La ecuación de Kowalski (1979), algoritmo = lógica + control, resume el reparto de responsabilidades: el programador aporta la lógica y el motor aporta el control mediante búsqueda con retroceso. La consecuencia práctica es una expresividad notable para problemas relacionales y una dificultad igualmente notable para razonar sobre el costo, porque el orden de las cláusulas altera el árbol de búsqueda.

### 2.6 Paradigma concurrente / basado en actores

El agotamiento del escalado de frecuencia y la consolidación de arquitecturas distribuidas hicieron insostenible el modelo de hilos con memoria compartida como respuesta por defecto. El modelo de actores, formalizado por Hewitt, Bishop y Steiger (1973) y llevado a escala industrial por Armstrong (2003) en Erlang y la máquina virtual BEAM, propone lo contrario: cada unidad de cómputo encapsula su estado y su hilo lógico, y tiene prohibido acceder a la memoria de otra.

La comunicación ocurre exclusivamente por mensajes inmutables enviados a un identificador; cada actor procesa secuencialmente los mensajes de su buzón y, ante cada uno, puede cambiar su estado, crear actores hijos o enviar mensajes. Las condiciones de carrera y los bloqueos mutuos desaparecen por construcción lingüística, porque no hay estado compartido que proteger. El precio es que la coherencia global se logra con protocolos y árboles de supervisión, no con exclusión mutua.

### 2.7 Convergencia multiparadigma contemporánea

La frontera rígida entre paradigmas se disolvió en la práctica industrial. Ningún modelo ofrece la mejor respuesta para todas las dimensiones de un sistema: el imperativo maximiza el control sobre el hardware, la orientación a objetos modela dominios extensos, el funcional garantiza composicionalidad y los modelos concurrentes permiten escalar. Los lenguajes de propósito general respondieron integrando mecanismos híbridos.

Rust es el caso más explícito: conserva el control imperativo de bajo nivel sin recolector de basura, sustituye la herencia por composición y traits, incorpora iteradores perezosos, clausuras y tipos algebraicos con pattern matching, y garantiza la ausencia de carreras de datos en compilación mediante propiedad y préstamo. Python y TypeScript hibridaron desde ecosistemas dinámicos: expresiones lambda, generadores, decoradores, pattern matching estructural y concurrencia cooperativa en el primero; clases con tipos unión discriminados, funciones puras sobre arreglos inmutables y programación reactiva en el segundo. Java y C# transformaron la orientación a objetos clásica con lambdas, flujos declarativos, records, clases selladas y concurrencia ligera. Scala y Elixir fusionan inmutabilidad funcional con actores sobre la BEAM.

La conclusión para un ingeniero es que la semántica de cada paradigma funciona como un repertorio combinable. Esa misma lógica explica la Actividad III: un DSL no renuncia a los paradigmas, elige el subconjunto que el dominio necesita y prohíbe el resto.

## 3. Actividad II: morfología, sintaxis y benchmarking en procesamiento intensivo

### 3.1 Diseño del experimento

Para comparar filosofías de diseño se implementó exactamente el mismo problema en cuatro entornos: multiplicación de matrices densas de 400 × 400 mediante triple bucle escalar de complejidad O(N³) sobre arreglos lineales de punto flotante de 64 bits. Cada corrida ejecuta 64.000.000 de operaciones aritméticas y termina con una suma de verificación sobre la matriz resultado. Los cuatro programas produjeron un checksum idéntico de 20.402.000.000,00, lo que confirma paridad matemática sin eliminación de código muerto ni aproximaciones distintas.

%%widths 22,78
| Parámetro | Especificación |
|---|---|
| CPU | Intel Xeon a 2,20 GHz (2 vCPU) |
| Memoria RAM | 12 GiB (12,67 GB asignados en el backend) |
| Disco | 107,72 GB |
| Sistema operativo | Ubuntu 24.04.5 LTS |
| Kernel | Linux 6.6.159+ (Google Colab) |
| R | Rscript (GNU R) 4.6.2, interpretado sobre máquina virtual |
| Python | CPython 3.13.18, interpretado sobre máquina virtual |
| Rust | rustc 1.100.1, compilación nativa con `-C opt-level=3` (LLVM) |
| Mojo | Mojo 1.2.0, compilación nativa con MLIR + LLVM |

Las mediciones se hicieron con `GNU /usr/bin/time`, tres corridas consecutivas por lenguaje, registrando tiempo real promedio y pico de memoria residente. En Rust y Mojo se midieron los binarios nativos; en R y Python, la ejecución sobre sus intérpretes. El entorno completo, el script `run_benchmark.sh` y las instrucciones de reproducción están en el directorio de la Actividad II del repositorio.

### 3.2 Análisis morfológico

La tokenización de un compilador es determinista: expresiones regulares y autómatas finitos producen tuplas exactas de categoría y lexema, y cualquier secuencia fuera del alfabeto se rechaza. Esa es la diferencia esencial con la tokenización estadística de los modelos de lenguaje, que divide el texto en subpalabras probabilísticas mediante algoritmos como BPE. En un compilador no hay probabilidad: hay una tabla y un autómata.

%%widths 16,22,21,21,20
| Criterio léxico | R 4.6.2 | Python 3.13.18 | Rust 1.100.1 | Mojo 1.2.0 |
|---|---|---|---|---|
| Palabras clave | `function`, `if`, `else`, `for`, `in`, `return` | `def`, `if`, `else`, `for`, `in`, `return` (duras y blandas) | `fn`, `let`, `mut`, `if`, `else`, `for`, `in`, `return`, `as`; macros con `!` | `def`, `fn`, `var`, `if`, `else`, `for`, `in`, `return` |
| Identificadores | Letras, dígitos, `_` y punto; sensibles a mayúsculas | Unicode (UAX #31), `_` y dígitos; convención dunder | Unicode, `_` y dígitos; prefijo crudo `r#` | Compatible con Python; tipos parametrizados como `List[Float64]` |
| Literales | Flotantes de doble precisión; sufijo `L` para entero; cadenas con comillas simples o dobles | Enteros de precisión arbitraria, flotantes de 64 bits, f-strings integradas | Inferencia o sufijos `f64`, `usize`; separador `_`; rango `..` | Literales sin boxing, bajados a tipos nativos |
| Bloques | Llaves y salto de línea como terminador implícito | Indentación significativa con `INDENT`/`DEDENT`, `:` y `NEWLINE` | Formato libre, llaves y `;` obligatorio | Indentación significativa con `:` y `NEWLINE` |
| Espacios y comentarios | Espacios irrelevantes; comentarios con `#` | Sangría inicial significativa; comentarios con `#` | Espacios irrelevantes; `//` y `/* */` anidables | Sangría inicial significativa; comentarios con `#` |

Cada entorno revela una decisión de diseño distinta. R incorpora tokens propios del trabajo estadístico —asignación `<-`, módulo `%%` y secuencias `:`— y admite el punto dentro de identificadores, herencia de S. Python convierte la sangría en sintaxis: el lexer mantiene una pila de indentación y emite tokens sintéticos que el parser consume como delimitadores de bloque. Rust es de formato libre y da valor semántico al punto y coma, porque el cuerpo de una función es una expresión cuyo valor de retorno depende de que la última sentencia no lo lleve; además, las macros se tokenizan con `!`. Mojo demuestra que la indentación significativa puede ser puramente léxica y convivir con compilación estática a máquina mediante MLIR y LLVM.

### 3.3 Análisis sintáctico formal

Sobre el flujo de tokens, el analizador verifica una gramática libre de contexto y construye el árbol de sintaxis abstracta. Las reglas EBNF de las estructuras esenciales —definición de subprograma, condicional y bucle— se formalizan a continuación para cada entorno.

### R (main.R)

```ebnf
<def_fun> ::= <ident> "<-" "function" "(" [<params>] ")" <bloque> ;
<cond>    ::= "if" "(" <expr> ")" <bloque> ["else" <bloque>] ;
<bucle>   ::= "for" "(" <ident> "in" <seq> ")" <bloque> ;
<bloque>  ::= "{" {<sent>} "}" ;
```

### Python (main.py)

```ebnf
<def_fun> ::= "def" <ident> "(" [<params>] ")" ["->" <tipo>] ":" <suite> ;
<cond>    ::= "if" <expr> ":" <suite> ["else" ":" <suite>] ;
<bucle>   ::= "for" <ident> "in" <iterable> ":" <suite> ;
<suite>   ::= NEWLINE INDENT <sent>+ DEDENT ;
```

### Rust (main.rs)

```ebnf
<def_fun> ::= "fn" <ident> "(" [<ident> ":" <tipo>]* ")" ["->" <tipo>] <bloque> ;
<cond>    ::= "if" <expr> <bloque> ["else" <bloque>] ;
<bucle>   ::= "for" <patron> "in" <iter> <bloque> ;
<bloque>  ::= "{" {<sent> ";"} [<expr_ret>] "}" ;
```

### Mojo (main.mojo)

```ebnf
<def_fun> ::= ("def"|"fn") <ident> "(" [<ident> ":" <tipo>]* ")" ["->" <tipo>] ":" <suite> ;
<decl>    ::= "var" <ident> [":" <tipo>] "=" <expr> NEWLINE ;
<cond>    ::= "if" <expr> ":" <suite> ["else" ":" <suite>] ;
<bucle>   ::= "for" <ident> "in" <iter> ":" <suite> ;
```

La comparación tiene consecuencias directas sobre el compilador. R exige paréntesis en `if` y `for` para evitar ambigüedad, porque su bloque es una expresión con llaves. Rust los elimina al hacer obligatorias las llaves, lo que erradica el problema del `else` colgante. Python y Mojo sustituyen los paréntesis por el delimitador `:`, y su cierre de bloque no es un símbolo sino un token sintético que el lexer produce. Además, las firmas tipadas de Rust y Mojo permiten resolver llamadas directas y asignar registros de CPU en compilación, mientras que en Python las anotaciones son metadatos que CPython ignora y en R las funciones se enlazan dinámicamente. La sintaxis, en suma, no solo describe: condiciona lo que el compilador puede optimizar.

### 3.4 Código fuente analizado

Los cuatro programas implementan el mismo algoritmo con estructuras equivalentes. Se conservan íntegros para que la comparación morfológica y sintáctica sea verificable contra el código real.

### R (r/main.R)

```r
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
```

### Python (python/main.py)

```python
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
```

### Rust (rust/main.rs)

```rust
fn multiplicar_matrices(n: usize) -> f64 {
    if n == 0 {
        return 0.0;
    }

    let size = n * n;
    let mut a: Vec<f64> = Vec::with_capacity(size);
    let mut b: Vec<f64> = Vec::with_capacity(size);
    let mut c: Vec<f64> = vec![0.0; size];

    for idx in 0..size {
        a.push(((idx % 100) + 1) as f64 * 0.5);
        b.push((((idx * 3) % 100) + 1) as f64 * 0.25);
    }

    for i in 0..n {
        let row_offset = i * n;
        for j in 0..n {
            let mut suma: f64 = 0.0;
            for k in 0..n {
                suma += a[row_offset + k] * b[k * n + j];
            }
            c[row_offset + j] = suma;
        }
    }

    let mut checksum: f64 = 0.0;
    for val in &c {
        checksum += *val;
    }

    checksum
}

fn main() {
    let n: usize = 400;
    let resultado = multiplicar_matrices(n);
    if resultado > 0.0 {
        println!("Rust Checksum: {:.2}", resultado);
    } else {
        println!("Error en el calculo");
    }
}
```

### Mojo (mojo/main.mojo)

```mojo
def multiplicar_matrices(n: Int) -> Float64:
    if n <= 0:
        return 0.0

    var size = n * n
    var a = List[Float64](capacity=size)
    var b = List[Float64](capacity=size)
    var c = List[Float64](capacity=size)

    for idx in range(size):
        a.append(Float64((idx % 100) + 1) * 0.5)
        b.append(Float64(((idx * 3) % 100) + 1) * 0.25)
        c.append(0.0)

    for i in range(n):
        var row_offset = i * n
        for j in range(n):
            var suma: Float64 = 0.0
            for k in range(n):
                suma += a[row_offset + k] * b[k * n + j]
            c[row_offset + j] = suma

    var checksum: Float64 = 0.0
    for idx in range(size):
        checksum += c[idx]

    return checksum


def main():
    var n = 400
    var resultado = multiplicar_matrices(n)
    if resultado > 0.0:
        print("Mojo Checksum:", resultado)
    else:
        print("Error en el calculo")
```

### 3.5 Benchmarking y discusión técnica

%%widths 12,24,30,17,17
| Lenguaje | Paradigma dominante | Mecanismo de ejecución | Tiempo promedio (ms) | Memoria pico (MB) |
|---|---|---|---|---|
| R | Funcional, vectorizado e imperativo | Interpretado sobre máquina virtual (GNU R) | 11.873,67 | 89,51 |
| Python | Multiparadigma (OO, imperativo, funcional) | Interpretado sobre máquina virtual (CPython) | 11.245,00 | 28,88 |
| Rust | Multiparadigma (imperativo y funcional) | Compilación nativa (LLVM) | 171,00 | 5,62 |
| Mojo | Multiparadigma (imperativo, funcional y OO) | Compilación nativa (MLIR + LLVM) | 578,67 | 12,62 |

Rust fue 69,4 veces más rápido que R y 65,8 veces más rápido que Python, con 15,9 veces menos memoria que R. Al compilar con LLVM sobre vectores contiguos de `f64`, el binario recibe instrucciones vectoriales, desenrollado de bucles y acceso directo a memoria; el modelo de propiedad libera recursos sin recolector de basura y sin pausas impredecibles. Mojo, con una sintaxis casi idéntica a Python, resultó 19,4 veces más rápido que CPython y usó menos de la mitad de memoria, porque MLIR y LLVM eliminan la interpretación y el boxing. Quedó 3,4 veces por detrás de Rust porque el experimento mantuvo un bucle escalar puro sobre `List[Float64]`, sin SIMD explícito ni paralelización, y porque su binario carga el runtime base de Modular.

Python pagó el costo de su flexibilidad: despacho de bytecode, resolución dinámica de tipos, empaquetado y desempaquetado de objetos flotantes en el montículo y fallos de caché por punteros dispersos. R registró el mayor tiempo y el mayor consumo, aunque su máquina virtual es competitiva en operaciones vectorizadas delegadas a C y Fortran; el bucle escalar expone la validación de índices base uno, la comprobación de valores faltantes y la semántica copy-on-modify. El resultado no dice que R sea un mal lenguaje: dice que su diseño está optimizado para otro patrón de uso.

La lectura conjunta de las tres actividades permite una observación que ninguna por separado ofrece. La diferencia de dos órdenes de magnitud entre Rust y Python en este algoritmo no proviene de la sintaxis, que es casi idéntica, sino de la cadena de decisiones que va del lexer al código máquina: tipado estático, representación sin cajas, compilación anticipada y control de memoria. La Actividad III aplica la lección inversa: cuando el dominio es acotado, conviene gastar el presupuesto de diseño en verificación y no en generalidad.

### 3.6 Reproducibilidad

El directorio de la Actividad II incluye `r/main.R`, `python/main.py`, `rust/main.rs`, `mojo/main.mojo`, el script `run_benchmark.sh` y un `README.md` con los pasos de configuración. La secuencia es: compilar Rust con `rustc -C opt-level=3 rust/main.rs -o rust/main`; compilar Mojo con `mojo build mojo/main.mojo -o mojo/main`; dar permisos al script con `chmod +x run_benchmark.sh` y ejecutarlo, lo que realiza tres corridas por lenguaje y reporta tiempos individuales, picos de memoria y promedios. El checksum esperado en las cuatro salidas es 20402000000.00.

## 4. Actividad III: diseño del DSL ZW-FLIGHT

### 4.1 El problema de interfaz hombre-máquina

Un dron de inspección no se programa como una aplicación de escritorio. El operador piensa en altitudes, umbrales de batería, distancias de obstáculo y puntos de ruta; el controlador de vuelo trabaja con pulsos de motor, lecturas de sensores y lazos de estabilización que se ejecutan cientos de veces por segundo. Entre ambos mundos hay una brecha de vocabulario y de responsabilidad. Escribir la misión en un lenguaje de propósito general obliga al operador a improvisar una interfaz, recordar el orden de los argumentos y repetir en cada programa las mismas comprobaciones de seguridad.

ZW-FLIGHT cierra esa brecha fijando el vocabulario del dominio, restringiendo lo expresable y convirtiendo las reglas de seguridad en parte de la gramática y de la semántica. La pregunta de diseño no es qué sintaxis resulta más elegante, sino qué debe poder decir el operador y qué debe quedar prohibido. De ahí salen cinco objetivos: vocabulario del dominio, unidades explícitas, seguridad por construcción, legibilidad para el operador y trazabilidad de las decisiones críticas.

El alcance es deliberadamente acotado: una misión por programa, sin funciones definidas por el usuario, sin colecciones y sin hilos. Un DSL que intenta cubrir todo termina siendo un lenguaje de propósito general con otro nombre y con menos herramientas.

### 4.2 El sistema físico simulado

%%widths 24,40,36
| Subsistema | Variables y unidades | Primitivas asociadas |
|---|---|---|
| Propulsión y actuación | altitud (m), posición (m), velocidad (m/s) | `armar_motores`, `despegar`, `mover_a`, `aterrizar_seguro` |
| IMU / GNSS / LiDAR | altitud (m), posición (m), velocidad (m/s) | `leer_altitud`, `leer_posicion`, `leer_velocidad` |
| Telemetría energética | batería (%), voltaje (V), temperatura (C) | `leer_bateria`, `leer_voltaje`, `leer_temperatura` |
| Proximidad y obstáculos | distancia al obstáculo más cercano (m) | `distancia_obstaculo` |
| Carga útil y misión | estado de la carga, eventos | `liberar_carga`, `registrar`, `activar_retorno_base` |

El estado del dron en el simulador de referencia es una tupla de ocho campos: altitud, batería, posición tridimensional, velocidad, voltaje, temperatura, motores armados y carga a bordo. El programa no puede escribir ese estado directamente; solo lo modifica a través de las primitivas. Esa restricción replica la de un controlador de vuelo real y es la razón por la que el lenguaje puede razonar sobre seguridad: todas las transiciones pasan por catorce contratos conocidos.

### 4.3 Decisiones de diseño

**Español, pero ASCII.** Las palabras reservadas están en español porque el operador y el informe están en español, pero el alfabeto estructural es ASCII sin tildes. La decisión evita que `posicion` y `posición` sean lexemas distintos, elimina caracteres invisibles al copiar entre documentos y permite escribir en cualquier teclado. Las cadenas sí admiten UTF-8, porque son datos y no estructura; el lexer rechaza una tilde fuera de una cadena con un mensaje explícito.

**Bloques con `fin_*`.** Python demuestra que la indentación puede ser sintaxis y C que las llaves son compactas. ZW-FLIGHT elige palabras de cierre explícitas (`fin_si`, `fin_mientras`) porque el operador copia fragmentos de misión entre documentos y consolas: con cierres nombrados el bloque sobrevive a cualquier reindentación y el error de un tabulador no cambia el significado. Además, cuando falta un cierre, el analizador sabe exactamente qué bloque quedó abierto.

**`&&` y `||` en lugar de `y` y `o`.** Es la decisión léxica más interesante del proyecto y surgió de una colisión real. El lenguaje necesita la coordenada `y` de un waypoint (`destino.y`) y también la conjunción lógica. Si `y` fuera reservada, `destino.y` no podría tokenizarse sin una regla contextual; si no lo fuera, la conjunción se confundiría con un identificador. La solución separa los espacios: la conjunción y la disyunción se escriben con símbolos y la negación conserva la palabra `no`, que no colisiona con nada. Así, `si bateria < 18% && obstaculo < 3.5m entonces` se lee sin ambigüedad y `destino.y` sigue siendo un acceso de miembro.

**La magnitud pegada al literal.** Los literales numéricos pueden llevar una unidad adherida: `12.0m`, `3.5m`, `18%`, `1.0m/s`, `11.1V`, `35C`. La unidad forma parte del token y no es un identificador aparte. El operador no puede olvidarla sin que el verificador lo note, y las operaciones comprueban dimensiones de forma local. La motivación industrial es concreta: la sonda Mars Climate Orbiter se perdió en 1999 porque un equipo usó libras-fuerza-segundo y otro newton-segundo; el verificador dimensional es la versión lingüística de ese control.

**Cierre seguro obligatorio.** Todo programa debe terminar con `terminar_mision;`. Si al ejecutarse los motores siguen armados, el intérprete fuerza el retorno a base y el aterrizaje antes de cerrar. La regla vive en la gramática, porque la última sentencia del programa es un cierre, y en la semántica, porque el cierre garantiza altitud cero y motores desarmados. Un DSL de vuelo que permita terminar en vuelo permite perder el dron.

**Sin funciones de usuario.** Un programa es una secuencia de sentencias con ámbito global y bloques anidados. La restricción reduce el lenguaje a lo que una misión necesita y hace que el análisis estático sea total: no hay recursión, no hay llamadas indirectas ni ambigüedad de alcance. El intérprete, en cambio, sí implementa evaluación de cortocircuito para `&&` y `||`, porque las primitivas de lectura tienen efectos en la simulación y el operador espera que una condición bloqueada no consulte la batería.

### 4.4 Alfabeto

El alfabeto de la estructura léxica es ASCII: letras de `A` a `Z` y de `a` a `z`, dígitos, guion bajo, espacio, tabulador, salto de línea, retorno de carro, comillas dobles, numeral y los símbolos `( ) , ; . = < > ! + - * / & | %`. Las cadenas admiten cualquier carácter UTF-8. Un carácter fuera de ese conjunto produce un error léxico con línea y columna.

### 4.5 Tokens

%%widths 16,40,44
| Categoría | Patrón | Ejemplos |
|---|---|---|
| Identificador | `[A-Za-z_][A-Za-z0-9_]*`, máximo 32 caracteres | `umbral_bateria`, `punto_espera`, `_tmp` |
| Entero | `0` o `[1-9][0-9]*` | `0`, `24`, `120` |
| Decimal | `[0-9]+\.[0-9]+` | `3.5`, `12.0`, `0.75` |
| Magnitud | entero o decimal seguido de unidad, sin espacio | `3.5m`, `18%`, `1.0m/s`, `11.1V`, `35C` |
| Cadena | comillas dobles con escapes `\" \\ \n \t` | `"Bateria critica"` |
| Booleano | `verdadero` o `falso` | `verdadero` |
| Palabra reservada | lexema de la tabla 4.6 | `mientras`, `despegar`, `fin_si` |
| Operador relacional | `==`, `!=`, `<`, `<=`, `>`, `>=` | `bateria < 18%` |
| Operador aritmético | `+`, `-`, `*`, `/` | `altitud + 6.0m` |
| Operador lógico | `&&`, `\|\|`, `no` | `bateria > 18% && obstaculo > 3.5m` |
| Asignación | `=` | `ciclos = ciclos + 1` |
| Delimitador | `(`, `)`, `,`, `;`, `.` | `mover_a(x, y, z);` |
| Comentario | `#` hasta fin de línea | `# patrulla de inspeccion` |
| Fin de archivo | EOF | — |

Las seis unidades admitidas son `m` (longitud), `m/s` (velocidad), `%` (carga), `V` (voltaje), `C` (temperatura) y `s` (tiempo). La unidad se reconoce por coincidencia más larga: en `1.0m/s` se consume `m/s` y no `m` seguido de `/s`; por eso la implementación prueba `m/s` antes que `m`.

### 4.6 Palabras reservadas

Son 35 lexemas y no pueden usarse como identificadores de usuario.

%%widths 18,69,13
| Grupo | Lexemas | Cantidad |
|---|---|---|
| Control de flujo | `si`, `entonces`, `sino_si`, `sino`, `fin_si`, `mientras`, `hacer`, `fin_mientras`, `repetir`, `hasta`, `salir` | 11 |
| Cierre de misión | `terminar_mision` | 1 |
| Tipos y modificador | `entero`, `decimal`, `booleano`, `cadena`, `waypoint`, `constante` | 6 |
| Valores lógicos | `verdadero`, `falso`, `no` | 3 |
| Primitivas de vuelo | `armar_motores`, `despegar`, `aterrizar_seguro`, `mover_a`, `leer_altitud`, `leer_bateria`, `distancia_obstaculo`, `activar_retorno_base`, `liberar_carga` | 9 |
| Telemetría y registro | `registrar`, `leer_posicion`, `leer_velocidad`, `leer_voltaje`, `leer_temperatura` | 5 |

### 4.7 Identificadores de usuario frente a lexemas reservados

Un identificador de usuario nombra variables de misión, waypoints y umbrales. Empieza con letra o guion bajo, sigue con letras, dígitos o guiones bajos y admite hasta 32 caracteres. Es sensible a mayúsculas: `Umbral` y `umbral` son variables distintas. No puede coincidir con una palabra reservada.

La regla es de lexema completo y no de prefijo: `despegar` está reservada, pero `despegar_manual` es un identificador válido; `si` está reservada, pero `siempre` es válido. Esa distinción evita reservar prefijos y permite nombres descriptivos. La contrapartida es que el programador no puede reutilizar el nombre de una primitiva para una variable: `decimal despegar = 1.0m;` se rechaza, con razón, porque haría ilegible la llamada.

### 4.8 Literales y unidades

%%widths 14,26,30,30
| Literal | Forma | Ejemplo | Tipo y dimensión |
|---|---|---|---|
| Entero | dígitos sin punto | `12` | `entero` |
| Decimal | dígitos, punto y dígitos | `3.5` | `decimal` sin dimensión |
| Magnitud | número y unidad adherida | `3.5m`, `18%` | `decimal` con dimensión |
| Cadena | texto entre comillas | `"RTL activado"` | `cadena` |
| Booleano | palabra reservada | `verdadero` | `booleano` |
| Waypoint | constructor con tres expresiones | `waypoint(120.0, 45.0, 15.0)` | `waypoint` |

Un decimal exige punto y al menos un dígito a cada lado: `.5` y `5.` no son válidos. Un entero con cero inicial se tokeniza como `0` seguido del resto y produce un error sintáctico; la especificación prefiere el error temprano a la interpretación silenciosa.

### 4.9 Gramática EBNF

La notación usa corchetes para lo opcional, llaves para la repetición y barra vertical para la alternativa. Los terminales en mayúsculas son clases léxicas.

```ebnf
programa        = { sentencia } EOF ;

sentencia       = declaracion | asignacion | llamada ";"
                | condicional | bucle_mientras | bucle_repetir
                | salida | cierre ;

declaracion     = [ "constante" ] tipo ID [ "=" expresion ] ";" ;
tipo            = "entero" | "decimal" | "booleano" | "cadena" | "waypoint" ;

asignacion      = destino "=" expresion ";" ;
destino         = ID { "." ID } ;

llamada         = nombre_llamada "(" [ argumentos ] ")" ;
nombre_llamada  = ID | primitiva ;
primitiva       = "armar_motores" | "despegar" | "aterrizar_seguro"
                | "mover_a" | "leer_altitud" | "leer_bateria"
                | "distancia_obstaculo" | "activar_retorno_base"
                | "liberar_carga" | "registrar" | "leer_posicion"
                | "leer_velocidad" | "leer_voltaje" | "leer_temperatura" ;
argumentos      = expresion { "," expresion } ;

condicional     = "si" expresion "entonces" { sentencia }
                  { "sino_si" expresion "entonces" { sentencia } }
                  [ "sino" { sentencia } ] "fin_si" ;

bucle_mientras  = "mientras" expresion "hacer" { sentencia } "fin_mientras" ;
bucle_repetir   = "repetir" { sentencia } "hasta" expresion ";" ;

salida          = "salir" ";" ;
cierre          = "terminar_mision" ";" ;

expresion       = disyuncion ;
disyuncion      = conjuncion { "||" conjuncion } ;
conjuncion      = negacion { "&&" negacion } ;
negacion        = [ "no" ] comparacion ;
comparacion     = aritmetica [ op_rel aritmetica ] ;
op_rel          = "==" | "!=" | "<" | "<=" | ">" | ">=" ;
aritmetica      = termino { ( "+" | "-" ) termino } ;
termino         = factor { ( "*" | "/" ) factor } ;

factor          = literal | waypoint_lit | "(" expresion ")" | acceso | llamada ;
literal         = ENTERO | DECIMAL | MAGNITUD | CADENA | "verdadero" | "falso" ;
waypoint_lit    = "waypoint" "(" expresion "," expresion "," expresion ")" ;
acceso          = primario { "." ID } ;
primario        = ID | llamada ;
```

### 4.10 Precedencia y análisis LL

| Nivel | Operadores | Asociatividad |
|---|---|---|
| 1 (menor) | `\|\|` | izquierda |
| 2 | `&&` | izquierda |
| 3 | `no` | prefijo, no asociativo |
| 4 | `==`, `!=`, `<`, `<=`, `>`, `>=` | no asociativo |
| 5 | `+`, `-` | izquierda |
| 6 | `*`, `/` | izquierda |
| 7 (mayor) | acceso `.`, llamada `( )` | izquierda |

La comparación es no asociativa: `a < b < c` se rechaza en la sintaxis en lugar de interpretarse como `(a < b) < c`, que compararía un booleano con un número. Esa decisión evita un error clásico de principiantes y libera al verificador de decidir qué hacer con un booleano en una comparación de orden.

La gramática es de contexto libre y se analiza con descenso recursivo. En el nivel de sentencia se necesitan dos tokens de anticipación: si la sentencia empieza con un identificador, el siguiente token decide entre una llamada (`ID "("`) y una asignación (`ID "="` o `ID "."`). El resto de las decisiones es LL(1). Los bloques se cierran con palabras, de modo que no existe el problema del `else` colgante: cada `si` tiene cierre explícito y las ramas no se cruzan.

### 4.11 Semántica, tipos y verificación dimensional

%%widths 12,36,52
| Tipo | Valores | Uso |
|---|---|---|
| `entero` | enteros de 64 bits | contadores, ciclos, intentos |
| `decimal` | punto flotante de doble precisión, con dimensión opcional | altitudes, distancias, batería, velocidades |
| `booleano` | `verdadero`, `falso` | condiciones y banderas de misión |
| `cadena` | texto UTF-8 | mensajes de telemetría |
| `waypoint` | tres coordenadas `x`, `y`, `z` en metros | destinos y puntos de espera |

No hay conversión implícita de `decimal` a `entero`: una altitud fraccionaria no se trunca en silencio. Sí se permite `entero` a `decimal` cuando el destino no tiene dimensión, porque es una ampliación sin pérdida.

Las reglas de buena formación son ocho: toda variable se declara antes de usarse y no se redeclara en el mismo ámbito; una constante no se reasigna; la asignación respeta tipo y dimensión; los operadores aritméticos solo reciben números y los lógicos solo booleanos; la condición de `si`, `mientras` y `hasta` es booleana; `salir` solo aparece dentro de un bucle; solo los waypoints tienen miembros `x`, `y`, `z`; y la última sentencia de primer nivel es `terminar_mision;`.

La verificación dimensional es la aportación semántica central. Una magnitud es un decimal con dimensión asociada, y la dimensión viaja con el literal y con la variable que lo recibe.

%%widths 16,32,26,26
| Operación | Regla | Ejemplo válido | Ejemplo rechazado |
|---|---|---|---|
| `+`, `-` | dimensiones iguales, o una sin dimensión | `altitud + 6.0m` | `altitud + 18%` |
| `*` | como máximo una magnitud con unidad | `paso * 2` | `3.0m * 2.0m` |
| `/` | el divisor no tiene dimensión | `distancia / 2` | `12.0m / 3.0m` |
| Comparación | dimensiones compatibles | `bateria < 18%` | `altitud < 50` |
| Argumento de primitiva | dimensión exacta de la firma | `despegar(12.0m)` | `despegar(12)` |

La comparación `altitud < 50` se rechaza porque `50` no tiene unidad; el operador debe escribir `50.0m` o `50m`. La estrictez es intencional: un lenguaje de vuelo no puede adivinar si 50 son metros, pies o porcentaje.

### 4.12 Contratos de las primitivas

%%widths 22,28,30,20
| Primitiva | Precondición | Postcondición | Retorno |
|---|---|---|---|
| `armar_motores()` | altitud 0, batería ≥ 5% | motores armados | `booleano` |
| `despegar(h)` | armado, 1 m ≤ h ≤ 120 m | altitud = h, modo vuelo | `booleano` |
| `aterrizar_seguro()` | idempotente en tierra | altitud 0, motores desarmados | `booleano` |
| `mover_a(x, y, z)` | armado, en vuelo, 1 m ≤ z ≤ 120 m | posición y altitud actualizadas | `booleano` |
| `leer_altitud()` | — | altitud actual | `decimal m` |
| `leer_bateria()` | — | carga actual | `decimal %` |
| `distancia_obstaculo()` | — | distancia al obstáculo | `decimal m` |
| `activar_retorno_base()` | armado | posición base, altitud 5 m, modo RTL | `booleano` |
| `liberar_carga()` | armado, en vuelo, carga a bordo | carga liberada | `booleano` |
| `registrar(s)` | — | evento en telemetría | — |
| `leer_posicion()` | — | waypoint actual | `waypoint` |
| `leer_velocidad()` | — | velocidad actual | `decimal m/s` |
| `leer_voltaje()` | — | voltaje estimado | `decimal V` |
| `leer_temperatura()` | — | temperatura del pack | `decimal C` |

Las precondiciones se comprueban en ejecución y la primitiva devuelve `falso` cuando no se cumplen, sin lanzar excepciones: la misión decide qué hacer. `terminar_mision` no es una primitiva sino una sentencia de cierre, y su semántica es un invariante: si los motores están armados, el intérprete activa el retorno a base, aterriza y desarma antes de cerrar.

### 4.13 Programas que el verificador rechaza

La mejor prueba de un verificador son los programas que no deja pasar. Estos tres fragmentos se probaron contra el simulador y producen exactamente estos mensajes.

```text
# despegar sin unidad
despegar(12);
→ linea 4, columna 0: despegar espera una magnitud en m y recibio sin unidad

# salir fuera de un bucle
salir;
→ linea 2, columna 0: 'salir' solo puede usarse dentro de un bucle

# programa sin cierre
registrar("sin cierre");
→ el programa debe cerrar con 'terminar_mision;' como ultima sentencia
```

Los tres errores son de naturaleza distinta: el primero es de tipos y dimensiones, el segundo de contexto de control y el tercero de estructura global. El verificador los detecta antes de mover un solo motor.

### 4.14 Escenario operativo A: evasión y batería crítica

El dron patrulla en línea recta a 12 m de altitud. En cada ciclo lee batería, distancia al obstáculo y altitud. Si la batería cae por debajo de 18%, registra el evento, activa el retorno a base y sale del bucle. Si la distancia es menor que 3.5 m, registra la evasión y asciende 6 m sobre la altitud actual; si el corredor está libre, avanza 10 m. El bucle tiene un tope de 24 ciclos para que la misión no sea infinita aunque los sensores fallen.

```text
constante decimal UMBRAL_OBSTACULO = 3.5m;
constante decimal UMBRAL_BATERIA = 18%;
constante decimal ALTITUD_CRUCERO = 12.0m;
constante decimal PASO_RUTA = 10.0m;
constante entero MAXIMO_CICLOS = 24;

entero ciclos = 0;
entero evasiones = 0;

registrar("ZW-FLIGHT A: patrulla de inspeccion iniciada");

si no armar_motores() entonces
    registrar("Fallo al armar motores: se cancela la mision");
    terminar_mision;
fin_si

despegar(ALTITUD_CRUCERO);

mientras ciclos < MAXIMO_CICLOS hacer
    ciclos = ciclos + 1;
    decimal bateria = leer_bateria();
    decimal obstaculo = distancia_obstaculo();
    decimal altitud = leer_altitud();

    si bateria < UMBRAL_BATERIA entonces
        registrar("Bateria critica: se aborta la ruta y se activa RTL");
        activar_retorno_base();
        salir;
    sino_si obstaculo < UMBRAL_OBSTACULO entonces
        evasiones = evasiones + 1;
        registrar("Obstaculo en el corredor: ascenso compensatorio");
        waypoint actual = leer_posicion();
        mover_a(actual.x, actual.y, altitud + 6.0m);
    sino
        waypoint actual = leer_posicion();
        mover_a(actual.x + PASO_RUTA, actual.y, actual.z);
    fin_si
fin_mientras

aterrizar_seguro();
terminar_mision;
```

Las cinco constantes fijan los umbrales de la misión: 3.5 m de obstáculo, 18% de batería, 12 m de crucero, 10 m de paso y 24 ciclos. Cambiar la política de vuelo es cambiar una línea, no reescribir el programa. `armar_motores()` se niega a armar si la batería es insuficiente o si el dron ya está en vuelo, y el programa trata el fallo como una cancelación limpia. El `mientras` declara tres variables locales por iteración —batería, obstáculo y altitud—, de modo que una lectura vieja no se reutiliza por error. La cadena `si / sino_si / sino` prioriza la batería sobre el obstáculo: primero se decide si la misión puede continuar y solo después se resuelve la trayectoria. `activar_retorno_base()` deja el dron a 5 m sobre la base; el `salir` abandona el bucle y `aterrizar_seguro()` completa el descenso, sin depender de que el operador recuerde desarmar.

La ejecución completa produce 183 tokens, 13 sentencias de primer nivel, 11 declaraciones y 8 ciclos. En el séptimo ciclo la batería queda en 18,2%, apenas por encima del umbral, y la misión continúa; en el octavo cae a 14,4% y la guarda se activa.

```text
[   0.1 s] registrar("ZW-FLIGHT A: patrulla de inspeccion iniciada")
[   0.3 s] armar_motores() -> verdadero
[   1.8 s] despegar(12.0 m) -> verdadero
[   1.9 s] leer_bateria() -> 41.0 %
[   2.0 s] distancia_obstaculo() -> 8.0 m
[   2.1 s] leer_altitud() -> 12.0 m
[   2.2 s] leer_posicion() -> (0.0, 0.0, 12.0) m
[   3.7 s] mover_a(10.0 m, 0.0 m, 12.0 m) -> verdadero
...
[   7.6 s] leer_bateria() -> 29.6 %
[   7.7 s] distancia_obstaculo() -> 3.1 m
[   7.8 s] leer_altitud() -> 12.0 m
[   7.9 s] registrar("Obstaculo en el corredor: ascenso compensatorio")
[   8.0 s] leer_posicion() -> (30.0, 0.0, 12.0) m
[   9.5 s] mover_a(30.0 m, 0.0 m, 18.0 m) -> verdadero
...
[  15.3 s] leer_bateria() -> 14.4 %
[  15.4 s] distancia_obstaculo() -> 5.0 m
[  15.5 s] leer_altitud() -> 18.0 m
[  15.6 s] registrar("Bateria critica: se aborta la ruta y se activa RTL")
[  19.6 s] activar_retorno_base() -> verdadero
[  22.6 s] aterrizar_seguro() -> verdadero
[  23.1 s] terminar_mision -> mision cerrada
```

%%widths 58,42
| Métrica | Valor |
|---|---|
| Ciclos ejecutados | 8 |
| Evasiones | 1 |
| Eventos registrados | 3 |
| Batería final | 12,4% |
| Altitud final | 0,0 m |
| Motores | desarmados |
| Checksum de la traza | `0x6003b658` |
| Veredicto | cierre seguro |

El descenso de batería de 41% a 14,4% en ocho ciclos es una simplificación del entorno sintético: el perfil imputa 3% por muestreo y 0,8% por movimiento para que la traza quepa en pantalla. No es una regla del lenguaje sino una decisión del banco de pruebas, documentada para que el resultado sea reproducible.

### 4.15 Escenario operativo B: misión de entrega

Antes de despegar, el programa comprueba batería suficiente, despeje mínimo y armado de motores. Vuela al destino y solo libera la carga si el obstáculo está fuera del umbral y la velocidad es de estacionario. Si la aproximación se bloquea, se repliega al punto de espera y reintenta; si la batería cae por debajo del mínimo durante la espera, aterriza en zona segura y cierra. Al final, si no entregó, activa RTL; si entregó con reserva baja, también activa RTL; si todo está en orden, programa el regreso.

```text
constante decimal ALTITUD_OBJETIVO = 15.0m;
constante decimal ALTITUD_ESPERA = 20.0m;
constante decimal BATERIA_MINIMA = 35%;
constante decimal RESERVA_RETORNO = 45%;
constante decimal DESPEJE_MINIMO = 2.0m;
constante entero MAXIMO_INTENTOS = 3;

waypoint destino = waypoint(120.0, 45.0, 15.0);
waypoint punto_espera = waypoint(60.0, 20.0, 20.0);

entero intentos = 0;
booleano entregado = falso;

registrar("ZW-FLIGHT B: mision de entrega en entorno variable");

si leer_bateria() < BATERIA_MINIMA entonces
    registrar("Bateria insuficiente para iniciar: mision cancelada");
    terminar_mision;
fin_si

si distancia_obstaculo() < DESPEJE_MINIMO entonces
    registrar("Zona de despegue bloqueada: mision cancelada");
    terminar_mision;
fin_si

si no armar_motores() entonces
    registrar("Fallo al armar motores: mision cancelada");
    terminar_mision;
fin_si

despegar(ALTITUD_OBJETIVO);

mientras entregado == falso && intentos < MAXIMO_INTENTOS hacer
    intentos = intentos + 1;
    mover_a(destino.x, destino.y, destino.z);

    si distancia_obstaculo() >= DESPEJE_MINIMO && leer_velocidad() < 1.0m/s entonces
        si liberar_carga() entonces
            registrar("Carga liberada en el punto objetivo");
            entregado = verdadero;
        fin_si
    sino
        registrar("Condicion adversa: se repliega al punto de espera");
        mover_a(punto_espera.x, punto_espera.y, ALTITUD_ESPERA);

        si leer_bateria() < BATERIA_MINIMA entonces
            registrar("Reserva energetica agotada: aterrizaje en zona segura");
            aterrizar_seguro();
            terminar_mision;
        fin_si
    fin_si
fin_mientras

si entregado == falso entonces
    registrar("Entrega no concretada: se activa RTL");
    activar_retorno_base();
sino_si leer_bateria() < RESERVA_RETORNO entonces
    registrar("Entrega completada con reserva baja: se activa RTL");
    activar_retorno_base();
sino
    registrar("Entrega completada: regreso programado");
fin_si

aterrizar_seguro();
terminar_mision;
```

Las guardas previas al despegue son tres `si` independientes y no un `&&`: cada una registra un motivo distinto y un operador que lee la telemetría sabe exactamente por qué no voló. `waypoint` permite nombrar destinos y puntos de espera una sola vez, y `mover_a(destino.x, destino.y, destino.z)` es explícito: el lenguaje no esconde la tridimensionalidad. La condición de entrega combina distancia y velocidad con `&&`; la velocidad debe ser menor que 1.0 m/s para considerar estacionario al dron, porque liberar carga en movimiento es un riesgo operativo. El `sino` del bloque interno es el plan alterno: repliegue al punto de espera y reintento, con un contador y un tope de tres para evitar un bucle infinito. La decisión final tiene tres ramas —no entregó, entregó con reserva baja, entregó con reserva suficiente— y en las tres se aterriza y se cierra.

La ejecución produce 265 tokens, 19 sentencias de primer nivel, 10 declaraciones y dos intentos de aproximación. El primer intento encuentra un obstáculo a 1.2 m y se repliega; el segundo encuentra 3.4 m, libera la carga y, con 43% de batería, activa el retorno por reserva baja.

```text
[   0.1 s] registrar("ZW-FLIGHT B: mision de entrega en entorno variable")
[   0.2 s] leer_bateria() -> 68.0 %
[   0.3 s] distancia_obstaculo() -> 4.5 m
[   0.5 s] armar_motores() -> verdadero
[   2.0 s] despegar(15.0 m) -> verdadero
[   3.5 s] mover_a(120.0 m, 45.0 m, 15.0 m) -> verdadero
[   3.6 s] distancia_obstaculo() -> 1.2 m
[   3.7 s] leer_velocidad() -> 0.0 m/s
[   3.8 s] registrar("Condicion adversa: se repliega al punto de espera")
[   5.3 s] mover_a(60.0 m, 20.0 m, 20.0 m) -> verdadero
[   5.4 s] leer_bateria() -> 51.0 %
[   6.9 s] mover_a(120.0 m, 45.0 m, 15.0 m) -> verdadero
[   7.0 s] distancia_obstaculo() -> 3.4 m
[   7.1 s] leer_velocidad() -> 0.0 m/s
[   7.9 s] liberar_carga() -> verdadero
[   8.0 s] registrar("Carga liberada en el punto objetivo")
[   8.1 s] leer_bateria() -> 43.0 %
[   8.2 s] registrar("Entrega completada con reserva baja: se activa RTL")
[  12.2 s] activar_retorno_base() -> verdadero
[  15.2 s] aterrizar_seguro() -> verdadero
[  15.7 s] terminar_mision -> mision cerrada
```

%%widths 58,42
| Métrica | Valor |
|---|---|
| Intentos de aproximación | 2 |
| Carga | liberada |
| Eventos registrados | 4 |
| Batería final | 41,0% |
| Altitud final | 0,0 m |
| Motores | desarmados |
| Checksum de la traza | `0x2d81e175` |
| Veredicto | cierre seguro |

%%widths 38,62
| Exigencia del enunciado | Dónde se cumple |
|---|---|
| Bucle iterativo de misión | `mientras entregado == falso && intentos < MAXIMO_INTENTOS` |
| Consulta de obstáculo y batería | `distancia_obstaculo()`, `leer_bateria()`, `leer_velocidad()` |
| Condición de objetivo alcanzable | distancia ≥ 2.0 m y velocidad < 1.0 m/s |
| Acción de liberación | `liberar_carga()` dentro de la guarda |
| Plan alterno ante condición adversa | repliegue al punto de espera y reintento |
| Cierre sin motores armados | `aterrizar_seguro()` y `terminar_mision` |

### 4.16 Implementación de referencia y validación

El repositorio incluye un analizador y simulador en Python 3, sin dependencias externas, que actúa como prueba de la especificación. La arquitectura tiene cuatro etapas: un léxico que convierte el texto en tokens, reconoce magnitudes por coincidencia más larga y reporta línea y columna; un sintáctico de descenso recursivo con dos tokens de anticipación que construye un árbol etiquetado; un verificador que comprueba ámbitos, tipos, dimensiones, constantes, uso de `salir` y cierre final; y un intérprete que evalúa el árbol contra un dron con perfiles deterministas A y B y produce la traza, el checksum y el veredicto.

```text
python simulador/zwflight.py --check programas/escenario_a_evasion.zwf
python simulador/zwflight.py programas/escenario_a_evasion.zwf
python simulador/zwflight.py programas/escenario_b_entrega.zwf
```

El simulador no pretende ser un controlador de vuelo. Su función es falsar la especificación: si una regla del documento no se puede implementar o produce resultados contradictorios, el código lo revela. Los perfiles A y B son entornos sintéticos y deterministas, con secuencias de obstáculos y consumos fijos, para que cualquier evaluador obtenga el mismo checksum. La correspondencia con un dron real exigiría un backend que traduzca las primitivas a MAVLink, pero esa capa no cambia el lenguaje: es precisamente la separación que un DSL de dominio busca.

## 5. Conclusiones

La primera conclusión es que los paradigmas no compiten por un trono único. La Actividad I muestra que el imperativo ofrece control, la orientación a objetos ofrece modelado, el funcional ofrece composicionalidad y los actores ofrecen aislamiento; los lenguajes industriales exitosos son aquellos que supieron combinar esos recursos sin imponer un costo innecesario. Rust es el ejemplo más nítido: propiedad y préstamo, iteradores perezosos y traits conviven en un mismo programa. La convergencia multiparadigma no es una moda comercial sino el reconocimiento de que el problema del software es multidimensional.

La segunda conclusión vincula la morfología con el rendimiento. La Actividad II demuestra que dos programas con la misma estructura de control y la misma fórmula pueden diferir en dos órdenes de magnitud. La diferencia no está en el bucle, que es idéntico, sino en la cadena que va del lexer al código máquina: tipado estático, representación sin cajas, compilación anticipada y control determinista de la memoria. R y Python pagan por su flexibilidad dinámica; Rust y Mojo cobran esa flexibilidad al programador durante la compilación y la recuperan en ejecución. El benchmarking, leído con el análisis morfológico, deja de ser una tabla de números y se convierte en evidencia de diseño.

La tercera conclusión es que un DSL se justifica por lo que prohíbe. ZW-FLIGHT no añade potencia expresiva frente a Python; al contrario, la reduce. Su valor está en que `despegar(12)` no compila, en que el programa no puede terminar con los motores armados y en que la conjunción lógica no puede confundirse con la coordenada `y`. Cada una de esas restricciones convierte una clase de error operativo en un error de análisis detectado en tierra. La gramática, en este sentido, es un mecanismo de seguridad, no solo una descripción formal.

La cuarta conclusión es metodológica. Las tres actividades se validaron con artefactos ejecutables: un script de benchmarking reproducible y un analizador que rechaza programas mal formados y produce trazas deterministas. Esa exigencia de ejecución es la que separa la teoría gramatical de la especulación. La ecuación de Kowalski, la distinción entre sintaxis concreta y abstracta y la noción de gramática libre de contexto dejan de ser definiciones de examen cuando se usan para decidir si un bloque se cierra con llaves, con indentación o con `fin_si`.

Queda trabajo futuro en dos frentes. En ZW-FLIGHT, las funciones de misión con parámetros, los arreglos de waypoints, un backend MAVLink y la simulación tridimensional del reto opcional; ninguno de esos añadidos puede romper el cierre seguro ni la verificación dimensional. En el benchmarking, un experimento con vectorización explícita y paralelización permitiría separar el costo del lenguaje del costo del algoritmo. Ambos frentes conservan la misma lección: el diseño del lenguaje fija el techo de lo que el compilador y el programador pueden lograr.

## 6. Referencias

Aho, A. V., Lam, M. S., Sethi, R. y Ullman, J. D. (2006). *Compilers: Principles, Techniques, and Tools* (2.ª ed.). Addison-Wesley.

Armstrong, J. (2003). *Making reliable distributed systems in the presence of software errors* [Tesis doctoral, Royal Institute of Technology (KTH)].

ArduPilot Development Team. (2024). *ArduPilot: Copter documentation*. https://ardupilot.org/copter/

Backus, J. (1978). Can programming be liberated from the von Neumann style? A functional style and its algebra of programs. *Communications of the ACM, 21*(8), 613–641. https://doi.org/10.1145/359576.359579

Church, A. (1941). *The calculi of lambda-conversion*. Princeton University Press.

Dijkstra, E. W. (1968). Letters to the editor: Go to statement considered harmful. *Communications of the ACM, 11*(3), 147–148. https://doi.org/10.1145/362929.362947

Fowler, M. (2010). *Domain-Specific Languages*. Addison-Wesley.

Gamma, E., Helm, R., Johnson, J. y Vlissides, J. (1994). *Design patterns: Elements of reusable object-oriented software*. Addison-Wesley.

Hewitt, C., Bishop, P. y Steiger, R. (1973). A universal modular ACTOR formalism for artificial intelligence. *Proceedings of the 3rd International Joint Conference on Artificial Intelligence (IJCAI)*, 235–245.

Hughes, J. (1989). Why functional programming matters. *The Computer Journal, 32*(2), 98–107. https://doi.org/10.1093/comjnl/32.2.98

Kay, A. C. (1993). The early history of Smalltalk. *ACM SIGPLAN Notices, 28*(3), 69–95. https://doi.org/10.1145/155360.155364

Kowalski, R. (1979). Algorithm = Logic + Control. *Communications of the ACM, 22*(7), 424–436. https://doi.org/10.1145/359131.359136

Márquez, F. (2026). *Tema 2: Los lenguajes de programación* [Material de cátedra]. Coordinación de Ingeniería en Informática, Universidad Nacional Experimental de Guayana.

Milner, R. (1999). *Communicating and mobile systems: The π-calculus*. Cambridge University Press.

Modular. (2024). *Mojo programming manual*. https://docs.modular.com/mojo/

NASA. (1999). *Mars Climate Orbiter Mishap Investigation Board: Phase I report*. National Aeronautics and Space Administration.

Parnas, D. L. (1972). On the criteria to be used in decomposing systems into modules. *Communications of the ACM, 15*(12), 1053–1058. https://doi.org/10.1145/361598.361623

Parr, T. (2013). *Language implementation patterns*. Pragmatic Bookshelf.

PX4 Development Team. (2024). *PX4 autopilot user guide*. https://docs.px4.io/

Python Software Foundation. (2024). *The Python language reference*. https://docs.python.org/3/reference/

R Core Team. (2024). *R language definition*. https://cran.r-project.org/doc/manuals/r-release/R-lang.html

RTCA. (2011). *DO-178C: Software considerations in airborne systems and equipment certification*.

Rust Project Developers. (2024). *The Rust reference*. https://doc.rust-lang.org/reference/

Sebesta, R. W. (2019). *Concepts of programming languages* (12.ª ed.). Pearson.

## Anexo A: tabla exhaustiva de tokens de ZW-FLIGHT

%%widths 18,82
| Categoría | Lexemas |
|---|---|
| Control | `si`, `entonces`, `sino_si`, `sino`, `fin_si`, `mientras`, `hacer`, `fin_mientras`, `repetir`, `hasta`, `salir` |
| Cierre | `terminar_mision` |
| Tipos | `entero`, `decimal`, `booleano`, `cadena`, `waypoint` |
| Modificador | `constante` |
| Booleanos | `verdadero`, `falso` |
| Lógicos | `&&`, `\|\|`, `no` |
| Aritméticos | `+`, `-`, `*`, `/` |
| Relacionales | `==`, `!=`, `<`, `<=`, `>`, `>=` |
| Asignación | `=` |
| Delimitadores | `(`, `)`, `,`, `;`, `.` |
| Primitivas | `armar_motores`, `despegar`, `aterrizar_seguro`, `mover_a`, `leer_altitud`, `leer_bateria`, `distancia_obstaculo`, `activar_retorno_base`, `liberar_carga` |
| Telemetría | `registrar`, `leer_posicion`, `leer_velocidad`, `leer_voltaje`, `leer_temperatura` |
| Comentario | `#` hasta fin de línea |
| Unidades | `m`, `m/s`, `%`, `V`, `C`, `s` |

## Anexo B: matriz de pruebas

%%widths 13,27,32,28
| Caso | Entrada | Resultado esperado | Resultado obtenido |
|---|---|---|---|
| Escenario A | `escenario_a_evasion.zwf` | 8 ciclos, 1 evasión, cierre seguro | Correcto, checksum `0x6003b658` |
| Escenario B | `escenario_b_entrega.zwf` | 2 intentos, carga liberada, cierre seguro | Correcto, checksum `0x2d81e175` |
| Unidad | `despegar(12);` | rechazo dimensional | «espera una magnitud en m» |
| Contexto | `salir;` fuera de bucle | rechazo de contexto | «solo puede usarse dentro de un bucle» |
| Cierre | programa sin `terminar_mision` | rechazo estructural | «debe cerrar con 'terminar_mision;'» |
