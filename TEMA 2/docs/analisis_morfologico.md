# Análisis morfológico (léxico) de los entornos comparados

**Actividad II — Zero Warnings — Lenguaje y compiladores (2026-II)**

El analizador léxico (*scanner*) convierte una secuencia de caracteres en una
secuencia de tokens. Lo que cada lenguaje decide considerar «token» y lo que
decide considerar «ruido» no es un detalle cosmético: fija el costo del análisis,
la cantidad de estados del autómata y, sobre todo, la clase de errores que el
compilador puede reportar. Esta sección documenta, para **R, Python, Rust y Mojo**
(con JavaScript como complemento), los cuatro ejes exigidos: palabras reservadas,
reglas de construcción de identificadores, tipos de literales y tratamiento de los
elementos irrelevantes.

---

## 1. Cuadro comparativo general

| Eje | R | Python | Rust | Mojo |
|---|---|---|---|---|
| Palabras reservadas | 20 (incluye `NA`, `Inf`, `TRUE`, `FALSE`) | 35 duras + 3 blandas (`match`, `case`, `_`) | 39 estrictas + 14 reservadas para el futuro | ~40 (subconjunto de Python + `fn`, `var`, `alias`, `struct`, `trait`, `raises`) |
| Identificador (ERE) | `[A-Za-z.][A-Za-z0-9._]*` | `XID_Start (XID_Continue | "_")*` | `XID_Start XID_Continue*` (o `_`), con identificadores crudos `r#nombre` | Como Python, más `_` inicial |
| Sensible a mayúsculas | Sí | Sí | Sí | Sí |
| Fin de sentencia | salto de línea o `;` | `NEWLINE` lógico (implícito) | `;` o el cierre de bloque | `NEWLINE` lógico como Python |
| Bloques | `{ }` | `INDENT` / `DEDENT` | `{ }` | `INDENT` / `DEDENT` |
| Comentarios | `#` hasta fin de línea | `#` hasta fin de línea | `//`, `/* */` (anidables), `///`, `//!` | `#` |
| Indentación significativa | No | **Sí** | No | **Sí** |
| Literales numéricos | `1`, `1L`, `1.5`, `1e3`, `0x1F` | `1`, `0b1`, `0o7`, `0xF`, `1_000`, `1.5e-3`, `1j` | `1u8`, `0xFFu16`, `1.0f64`, `1_000` | `1`, `0xFF`, `1.0`, `1.5e-3`, tipos `Int` / `Float64` |
| Cadenas | `"…"`, `'…'`, crudas `r"(…)"` | `'…'`, `"…"`, `'''…'''`, prefijos `r b f u` | `"…"`, `r"…"`, `r#"…"#`, bytes `b"…"` | `"…"`, `'…'`, triple comilla |
| Booleanos | `TRUE` / `FALSE` (y `T` / `F`) | `True` / `False` | `true` / `false` | `True` / `False` |
| Nulo / ausencia | `NULL`, `NA` | `None` | `Option<T>` (no hay nulo léxico) | `None` |

---

## 2. R

### 2.1 Palabras reservadas

```
if else repeat while function for in next break
TRUE FALSE NULL Inf NaN NA NA_integer_ NA_real_ NA_character_ NA_complex_
```

`...` (y las formas `..1`, `..2`) son lexemas especiales que representan los
argumentos variables de una función. `T` y `F` **no** son reservadas: son
variables globales redefinibles, un detalle que provoca errores silenciosos si el
usuario escribe `T <- FALSE`.

### 2.2 Identificadores

Deben comenzar con letra o punto, y **no** con dígito ni guion bajo. El punto se
usa como carácter ordinario (herencia de S), lo que produce nombres como
`mi.funcion` que en Python serían dos tokens separados por un operador de acceso.
El guion bajo es válido solo a partir de la segunda posición.

```
ident  ::= [A-Za-z.] [A-Za-z0-9._]*
```

### 2.3 Literales

- **Numéricos:** `42`, `42L` (entero explícito de 32 bits), `3.14`, `.5`, `1e-9`,
  `0x1F`, `0xFFL`. `Inf`, `-Inf`, `NaN` son constantes léxicas, no resultados.
- **Complejos:** `2i`, `1+3i`.
- **Cadenas:** comillas simples o dobles, sin diferencia semántica; no admiten
  saltos de línea literales. Desde R 4.0 existen las cadenas crudas `r"(...)"`,
  pensadas para expresiones regulares y rutas de Windows.
- **Lógicos:** `TRUE`, `FALSE`.

### 2.4 Elementos irrelevantes

Espacios y tabulaciones son ruido puro. El **salto de línea sí es significativo a
nivel de sentencia** (termina la expresión), pero **no** delimita bloques: para
agrupar varias expresiones se usan llaves `{ }`. El comentario `#` se descarta
hasta el fin de línea. Consecuencia práctica: en R la indentación es libre, y un
bloque mal cerrado se detecta por llaves, no por columnas.

---

## 3. Python

### 3.1 Palabras reservadas

```
False None True and as assert async await break class continue def del elif else
except finally for from global if import in is lambda nonlocal not or pass raise
return try while with yield
```

Desde 3.10 existen palabras **blandas** (`match`, `case`, `_`): solo actúan como
reservadas en el contexto de una sentencia `match`, de modo que el código anterior
que las usaba como identificadores sigue siendo válido. Es un caso interesante de
diseño léxico retrocompatible: el lexer no puede decidir con un solo token de
anticipo.

### 3.2 Identificadores

Python 3 acepta identificadores Unicode normalizados a NFKC:

```
ident ::= XID_Start (XID_Continue | "_")*
```

Pueden empezar con guion bajo (`_privado`, `__dunder__`), con letras acentuadas
(`año`, `días`) y con caracteres de otros alfabetos. No admiten `$` ni `-`.

### 3.3 Literales

- **Enteros:** decimal, binario `0b1010`, octal `0o17`, hexadecimal `0xFF`, con
  separadores `1_000_000`.
- **Reales:** `1.5`, `.5`, `1.`, `1e-3`, `1_000.25`.
- **Complejos:** `2j`, `1+3j` (el sufijo `j` es parte del literal).
- **Cadenas:** `'…'`, `"…"` (equivalentes), triple comilla para multilínea, y
  prefijos combinables `r` (cruda), `b` (bytes), `f` (formateada), `u`.
- **Booleanos y nulo:** `True`, `False`, `None`, más `...` (`Ellipsis`).

### 3.4 Elementos irrelevantes: la indentación como token

Aquí está la diferencia estructural con los otros tres entornos. En Python el
**espacio en blanco al inicio de línea no es ruido**: el lexer emite tokens
`INDENT` y `DEDENT` comparando una pila de columnas, del mismo modo que un lenguaje
con llaves emite `{` y `}`.

```
línea_física   → comentario / línea en blanco: se descarta
línea_lógica   → INDENT* sentencia NEWLINE
```

Consecuencias verificables en el análisis:

1. **El autómata necesita memoria auxiliar** (la pila de indentación), algo que un
   lexer puramente regular de llaves no requiere.
2. **Los errores se clasifican distinto:** `IndentationError` es un error léxico,
   no sintáctico; en Rust el bloque sin cerrar es un error sintáctico (`E0061` /
   «unclosed delimiter»).
3. **No hay delimitador de fin de bloque**, por lo que el compilador debe deducir
   por columna dónde termina el cuerpo: información que en C/Rust viaja explícita
   en el token `}`.

---

## 4. Rust

### 4.1 Palabras reservadas

Estrictas (edición 2021):

```
as break const continue crate else enum extern false fn for if impl in let loop
match mod move mut pub ref return self Self static struct super trait true type
unsafe use where while async await dyn
```

Reservadas «para el futuro» (no usables como identificadores aunque no tengan
semántica hoy): `abstract become box do final macro override priv try typeof
unsized virtual yield`. Los identificadores crudos `r#try` permiten recuperar esos
nombres cuando hacen falta para interoperar con otras bibliotecas.

### 4.2 Identificadores

```
ident  ::= (XID_Start | "_") XID_Continue*
crudo  ::= "r#" ident
```

Convenciones que el compilador **sí** hace cumplir como advertencia: `snake_case`
para funciones y variables, `CamelCase` para tipos y rasgos, `SCREAMING_SNAKE_CASE`
para constantes. Un `struct` en minúsculas produce `non_camel_case_types`.

### 4.3 Literales

- **Enteros con sufijo de tipo obligatorio o inferido:** `42`, `42u8`, `0xFFu16`,
  `0b1010_1010`, `0o755`, `1_000_000i64`.
- **Reales:** `1.0`, `1.0f32`, `1.0f64`, `1e-9`, `2.`
- **Caracteres:** `'a'`, `'\n'`, `'\u{1F600}'`.
- **Cadenas:** `"…"` (UTF-8 garantizado), `r"…"` y `r#"…"#` (crudas, con
  delimitador configurable), `b"…"` (bytes).
- **Booleanos:** `true`, `false`.

El sufijo numérico es el rasgo morfológico más distintivo: el tipo forma parte del
token y no del contexto, lo que permite resolver la aritmética sin ambigüedad.

### 4.4 Elementos irrelevantes

Espacios, saltos de línea, `//`, `/* */` (anidables, a diferencia de C) y los
comentarios de documentación `///` / `//!`, que **no** son irrelevantes
semánticamente: `rustdoc` los convierte en la documentación del ítem. El bloque
`{ }` es un token explícito y el `;` termina sentencias, con la salvedad de que
Rust distingue **expresiones** (sin `;`, devuelven valor) de **sentencias** (con
`;`, devuelven `()`). Esa distinción es sintáctica, no léxica, pero nace de que
`;` sea un token significativo.

---

## 5. Mojo

Mojo se define como superconjunto de la sintaxis de Python con semántica de
sistemas. Léxicamente hereda la indentación significativa y el `#` como
comentario, y añade palabras clave propias del modelo de memoria y de tipos.

### 5.1 Palabras clave adicionales respecto de Python

```
fn def var let alias struct trait owned borrowed inout out raises
```

`fn` declara una función con tipos obligatorios y sin `raises` implícito; `def` es
la forma dinámica compatible con Python. `var` y `let` distinguen mutabilidad a
nivel de declaración (equivalente a `let mut` de Rust). `alias` define un alias de
tipo evaluado en tiempo de compilación.

### 5.2 Identificadores y literales

Sin diferencias léxicas relevantes frente a Python: `XID_Start` /`XID_Continue`,
literales decimales, hexadecimales, de cadena con triple comilla y prefijos, y
`True`/`False`/`None`. La diferencia aparece en la **tipificación de los literales
numéricos**: `1` es `Int` y `1.0` es `Float64` por omisión, y una operación mixta
exige conversión explícita (`Float64(i)`), tal como en Rust.

### 5.3 Elementos irrelevantes

Idénticos a Python (indentación significativa, `#` hasta fin de línea). La
particularidad es que el compilador de Mojo analiza el archivo completo con MLIR:
al no haber bytecode intermedio interpretado, un error de indentación se detecta
en la fase de análisis, no en tiempo de ejecución.

---

## 6. JavaScript (complemento)

- **Reservadas:** `var let const function class if else for while do switch case
  default break continue return new delete typeof instanceof in of this super try
  catch finally throw async await yield import export null true false` (más
  `debugger`, `with`, `void`).
- **Identificadores:** `[A-Za-z_$][A-Za-z0-9_$]*`; el `$` es válido y lo usan
  bibliotecas como jQuery.
- **Literales:** numéricos con exponente, hexadecimales, `1n` (BigInt), cadenas con
  comillas simples, dobles o plantillas `` `…` `` (que sí admiten multilínea e
  interpolación `${…}`), expresiones regulares `/…/g` que el lexer debe distinguir
  de la división por contexto, `true`/`false`/`null`/`undefined`.
- **Irrelevantes:** espacio, `//`, `/* */`. La inserción automática de punto y coma
  (ASI) hace que el **salto de línea sea semánticamente relevante** en algunos
  casos: es el único de los cinco entornos donde un salto de línea puede cambiar el
  significado del programa sin cambiar los tokens visibles (`return\nvalor`).

---

## 7. Lectura crítica

1. **La indentación significativa traslada trabajo del parser al lexer.** Python y
   Mojo necesitan un lexer con pila (no estrictamente regular) para emitir
   `INDENT`/`DEDENT`; R, Rust y JavaScript usan llaves y su lexer es regular puro.
   Sin embargo, el parser de los lenguajes con llaves debe validar el equilibrio de
   delimitadores, trabajo que en Python ya viene resuelto en tokens.
2. **Cuantas más palabras reservadas, menos libertad léxica y más estable el
   análisis.** Rust reserva 53 lexemas (39 activos + 14 futuros) y paga el costo
   con los identificadores crudos `r#`; Python reserva 35 y resuelve el mismo
   problema con palabras blandas contextuales (`match`). Son dos soluciones
   distintas al mismo conflicto entre evolución del lenguaje y compatibilidad.
3. **Los sufijos de tipo son una decisión morfológica con efecto semántico.** En
   Rust `1u8` y `1i64` son tokens distintos; en Python y R el tipo de un entero es
   una propiedad del objeto en tiempo de ejecución, no del lexema. Esa diferencia
   explica en parte los órdenes de magnitud medidos en el benchmarking de la
   sección siguiente: donde el tipo se conoce en el análisis, el compilador puede
   generar código máquina especializado.
4. **El ruido importa.** En R y Python el programador puede escribir código
   correcto sin alinear nada; en Python, además, la alineación *es* el programa. La
   misma decisión de diseño produce un lenguaje más legible y un analizador más
   costoso de construir.
