# Actividad III — ZW-FLIGHT

## Diseño de un lenguaje de dominio específico para sistemas ciberfísicos de vuelo y control de drones

**Universidad Nacional Experimental de Guayana** · Vicerrectorado Académico · Coordinación General de Pregrado
**Unidad curricular:** Lenguaje y compiladores (2026-II, sección 01) · **Docente:** Félix Márquez
**Equipo:** Zero Warnings · **Autor de esta actividad:** Carlos Zorrilla
**Ciudad Guayana, diciembre de 2026**

## Resumen

Este documento especifica **ZW-FLIGHT**, un lenguaje de dominio específico (DSL) para operar misiones de vuelo sobre un sistema ciberfísico simulado: un dron con propulsión, sensores inerciales y de proximidad, telemetría energética y carga útil. El lenguaje se diseña desde el vocabulario del operador —`despegar`, `mover_a`, `distancia_obstaculo`, `activar_retorno_base`— y no desde el del programador de propósito general. La especificación cubre el alfabeto, la tabla exhaustiva de tokens, las 35 palabras reservadas, la distinción entre identificadores de usuario y lexemas reservados, los literales con magnitud física y la gramática EBNF completa. Sobre esa base se definen reglas de buena formación, verificación dimensional y contratos de las catorce primitivas. El lenguaje se valida con dos programas completos: el Escenario A resuelve evasión dinámica de obstáculos con gestión crítica de batería y el Escenario B resuelve una misión de entrega con plan alterno. Ambos se ejecutan en un analizador y simulador de referencia escrito para este trabajo, que reporta la traza de vuelo, el estado final y una suma de verificación determinista. El resultado es un lenguaje pequeño, legible por un operador y con cierre seguro obligatorio: la seguridad operacional se impone por diseño, no por disciplina del programador.

## 1. El problema: la interfaz hombre-máquina de un dron

Un dron de inspección no se programa como una aplicación de escritorio. Su operador piensa en **altitudes, umbrales de batería, distancias de obstáculo y puntos de la ruta**; el controlador de vuelo, en cambio, trabaja con pulsos de motor, lecturas de sensores y lazos de estabilización que se ejecutan cientos de veces por segundo. Entre ambos mundos hay una brecha de vocabulario y de responsabilidad. Escribir la misión en un lenguaje de propósito general obliga al operador a improvisar una API, a recordar el orden de los argumentos y a repetir en cada programa las mismas comprobaciones de seguridad. Un DSL cierra esa brecha: fija el vocabulario del dominio, restringe lo que se puede expresar y convierte las reglas de seguridad en parte de la gramática y de la semántica.

La pregunta de diseño no es "¿qué sintaxis es más bonita?", sino **¿qué debe poder decir el operador y qué debe quedar prohibido?**. De esa pregunta salen los cinco objetivos que gobiernan todo el lenguaje.

- **Vocabulario del dominio.** Cada primitiva nombra una acción física real del dron; no hay aritmética de punteros ni acceso a memoria.
- **Unidades explícitas.** Una altitud no es un número: es una magnitud en metros. El lexema transporta la dimensión y el verificador rechaza comparar metros con porcentajes.
- **Seguridad por construcción.** El programa no puede terminar con los motores armados: `terminar_mision` impone el cierre seguro.
- **Legibilidad para el operador.** Bloques cerrados con `fin_si` y `fin_mientras`, sin llaves ni indentación significativa; una línea, una acción.
- **Trazabilidad.** `registrar` deja eventos en la telemetría; cada decisión crítica del vuelo queda escrita.

El alcance es deliberadamente acotado: una misión por programa, sin funciones definidas por el usuario, sin colecciones y sin hilos. Un DSL que intenta cubrir todo termina siendo un lenguaje de propósito general con otro nombre.

## 2. El sistema físico simulado

El lenguaje se diseña contra un modelo concreto. La tabla siguiente fija los subsistemas, las variables que el programa puede leer y las primitivas que los controlan.

| Subsistema | Variables y unidades | Primitivas asociadas |
|---|---|---|
| Propulsión y actuación | altitud (m), posición (m), velocidad (m/s) | `armar_motores`, `despegar`, `mover_a`, `aterrizar_seguro` |
| IMU / GNSS / LiDAR | altitud (m), posición (m), velocidad (m/s) | `leer_altitud`, `leer_posicion`, `leer_velocidad` |
| Telemetría energética | batería (%), voltaje (V), temperatura (C) | `leer_bateria`, `leer_voltaje`, `leer_temperatura` |
| Proximidad y obstáculos | distancia al obstáculo más cercano (m) | `distancia_obstaculo` |
| Carga útil y misión | estado de la carga, eventos | `liberar_carga`, `registrar`, `activar_retorno_base` |

El estado del dron en el simulador de referencia es una tupla de ocho campos: altitud, batería, posición tridimensional, velocidad, voltaje, temperatura, motores armados y carga a bordo. El programa **no** puede escribir ese estado directamente; solo lo modifica a través de las primitivas. Esa restricción es la misma que impone un controlador de vuelo real y es la razón por la que el lenguaje puede razonar sobre seguridad: todas las transiciones pasan por catorce contratos conocidos.

## 3. Decisiones de diseño

### 3.1 Español, pero ASCII

Las palabras reservadas están en español porque el operador y el informe están en español: `mientras`, `despegar`, `distancia_obstaculo`. Sin embargo, el alfabeto de identificadores y palabras reservadas es **ASCII sin tildes**. La decisión es pragmática: evita que `posición` y `posicion` sean dos lexemas distintos, elimina el riesgo de caracteres invisibles al copiar y pegar desde documentos y permite escribir el lenguaje en cualquier teclado. Las cadenas de texto sí admiten UTF-8, porque son datos y no estructura. El analizador léxico rechaza una tilde fuera de una cadena con un mensaje explícito.

### 3.2 Bloques con `fin_*`, no llaves ni indentación

Python demuestra que la indentación puede ser sintaxis, y C demuestra que las llaves son compactas. ZW-FLIGHT elige una tercera vía: **palabras de cierre explícitas** (`fin_si`, `fin_mientras`). La razón es el contexto de uso. Un operador copia fragmentos de misión entre documentos y consolas; con `fin_*` el bloque sobrevive a cualquier reindentación y el error de un tabulador no cambia el significado del programa. Además, el cierre con palabra permite mensajes de error locales: cuando falta un `fin_si`, el analizador sabe exactamente qué abrió el bloque.

### 3.3 `&&` y `||` en lugar de `y` y `o`

Esta es la decisión léxica más interesante del proyecto y surgió de una colisión real. El lenguaje necesita la coordenada `y` de un waypoint (`destino.y`) y también la conjunción lógica. Si `y` fuera palabra reservada, `destino.y` sería imposible de tokenizar sin una regla contextual; si no lo fuera, la conjunción se confundiría con un identificador. La solución fue separar los espacios: **la conjunción y la disyunción se escriben con símbolos** (`&&`, `||`), mientras que la negación conserva la palabra `no`, que no colisiona con nada. El resultado es un lenguaje donde `si bateria < 18% && obstaculo < 3.5m entonces` se lee sin ambigüedad y `destino.y` sigue siendo un acceso de miembro. Documentar esta colisión y su resolución es parte del diseño: un lenguaje se prueba con sus propios casos límite.

### 3.4 La magnitud pegada al literal

Los literales numéricos pueden llevar una unidad adherida: `12.0m`, `3.5m`, `18%`, `1.0m/s`, `11.1V`, `35C`. La unidad forma parte del token, no es un identificador aparte. Esta decisión tiene dos consecuencias. Primero, el operador no puede olvidar la unidad sin que el verificador lo note: `despegar(12)` se rechaza con "se esperaba una magnitud en m". Segundo, las operaciones pueden comprobar dimensiones de forma local: no se suma una altitud con un porcentaje ni se compara una velocidad con una distancia. La motivación industrial es concreta: la sonda Mars Climate Orbiter se perdió en 1999 porque un equipo usó libras-fuerza-segundo y otro newton-segundo; el verificador dimensional es la versión lingüística de ese control.

### 3.5 Cierre seguro obligatorio

Todo programa debe terminar con `terminar_mision;`. La instrucción no es un comentario ni una convención: si al ejecutarse los motores siguen armados, el intérprete fuerza el retorno a la base y el aterrizaje antes de cerrar. La regla está en la gramática (la última sentencia del programa es un cierre) y en la semántica (el cierre garantiza altitud cero y motores desarmados). Un DSL de vuelo que permita terminar en vuelo es un DSL que permite perder el dron.

### 3.6 Sin funciones de usuario

No hay definiciones de función ni parámetros. Un programa es una secuencia de sentencias con ámbito global y bloques anidados. La restricción reduce el lenguaje a lo que una misión necesita y hace que el análisis estático sea total: no hay recursión, no hay llamadas indirectas y no hay ambigüedad de alcance. Las funciones, si algún día se agregan, tendrán que resolver antes el paso de magnitudes y el cierre seguro en cada retorno; ese costo no se justifica para los dos escenarios exigidos.

El intérprete implementa evaluación de cortocircuito para `&&` y `||`: si el operando izquierdo decide el resultado, el derecho no se evalúa. Esto importa porque las primitivas de lectura tienen efectos en la simulación y porque un operador espera que `si obstaculo < 3.5m && bateria > 18%` no consulte la batería cuando el obstáculo ya bloqueó el paso.

## 4. Especificación léxica

### 4.1 Alfabeto

El alfabeto de la estructura léxica es ASCII: letras `A-Z` y `a-z`, dígitos `0-9`, guion bajo, espacio, tabulador, salto de línea, retorno de carro, comillas dobles, numeral y los símbolos `( ) , ; . = < > ! + - * / & | %`. Las cadenas admiten cualquier carácter UTF-8. Un carácter fuera de ese conjunto produce un error léxico con línea y columna.

### 4.2 Tokens

| Categoría | Patrón | Ejemplos |
|---|---|---|
| Identificador | `[A-Za-z_][A-Za-z0-9_]*`, máximo 32 | `umbral_bateria`, `punto_espera`, `_tmp` |
| Entero | `0` o `[1-9][0-9]*` | `0`, `24`, `120` |
| Decimal | `[0-9]+\.[0-9]+` | `3.5`, `12.0`, `0.75` |
| Magnitud | entero o decimal seguido de unidad, sin espacio | `3.5m`, `18%`, `1.0m/s`, `11.1V`, `35C` |
| Cadena | comillas dobles con escapes `\" \\ \n \t` | `"Bateria critica"` |
| Booleano | `verdadero` o `falso` | `verdadero` |
| Palabra reservada | lexema de la tabla 4.3 | `mientras`, `despegar`, `fin_si` |
| Operador relacional | `==`, `!=`, `<`, `<=`, `>`, `>=` | `bateria < 18%` |
| Operador aritmético | `+`, `-`, `*`, `/` | `altitud + 6.0m` |
| Operador lógico | `&&`, `\|\|`, `no` | `bateria > 18% && obstaculo > 3.5m` |
| Asignación | `=` | `ciclos = ciclos + 1` |
| Delimitador | `(`, `)`, `,`, `;`, `.` | `mover_a(x, y, z);` |
| Comentario | `#` hasta fin de línea | `# patrulla de inspeccion` |
| Fin de archivo | EOF | — |

Las seis unidades admitidas son `m` (longitud), `m/s` (velocidad), `%` (carga), `V` (voltaje), `C` (temperatura) y `s` (tiempo). La unidad se reconoce por **coincidencia más larga**: en `1.0m/s` se consume `m/s` y no `m` seguido de `/s`. Por eso el orden de la tabla de unidades importa y la implementación prueba `m/s` antes que `m`.

### 4.3 Palabras reservadas

Son 35 lexemas y no pueden usarse como identificadores de usuario.

| Grupo | Lexemas | Cantidad |
|---|---|---|
| Control de flujo | `si`, `entonces`, `sino_si`, `sino`, `fin_si`, `mientras`, `hacer`, `fin_mientras`, `repetir`, `hasta`, `salir` | 11 |
| Cierre de misión | `terminar_mision` | 1 |
| Tipos y modificador | `entero`, `decimal`, `booleano`, `cadena`, `waypoint`, `constante` | 6 |
| Valores lógicos | `verdadero`, `falso`, `no` | 3 |
| Primitivas de vuelo | `armar_motores`, `despegar`, `aterrizar_seguro`, `mover_a`, `leer_altitud`, `leer_bateria`, `distancia_obstaculo`, `activar_retorno_base`, `liberar_carga` | 9 |
| Telemetría y registro | `registrar`, `leer_posicion`, `leer_velocidad`, `leer_voltaje`, `leer_temperatura` | 5 |

### 4.4 Identificadores de usuario frente a lexemas reservados

Un identificador de usuario nombra variables de misión, waypoints y umbrales. Se construye con una letra o guion bajo inicial, seguido de letras, dígitos o guiones bajos, con un máximo de 32 caracteres. Es sensible a mayúsculas: `Umbral` y `umbral` son variables distintas. No puede coincidir con una palabra reservada.

La regla es de **lexema completo**, no de prefijo. `despegar` está reservada, pero `despegar_manual` es un identificador válido; `si` está reservada, pero `siempre` es válido. Esta distinción evita la trampa de reservar prefijos y permite nombres descriptivos. La contrapartida es que el programador no puede reutilizar el nombre de una primitiva para una variable: `decimal despegar = 1.0m;` se rechaza, y con razón, porque haría ilegible la llamada.

### 4.5 Literales

| Literal | Forma | Ejemplo | Tipo y dimensión |
|---|---|---|---|
| Entero | secuencia de dígitos sin punto | `12` | `entero` |
| Decimal | dígitos, punto y dígitos | `3.5` | `decimal` sin dimensión |
| Magnitud | número y unidad adherida | `3.5m`, `18%` | `decimal` con dimensión |
| Cadena | texto entre comillas | `"RTL activado"` | `cadena` |
| Booleano | palabra reservada | `verdadero` | `booleano` |
| Waypoint | constructor con tres expresiones | `waypoint(120.0, 45.0, 15.0)` | `waypoint` |

Un decimal exige punto y al menos un dígito a cada lado: `.5` y `5.` no son válidos. Un entero con cero inicial (`007`) se tokeniza como `0` seguido de `07`, lo que produce un error sintáctico; la especificación prefiere el error temprano a la interpretación silenciosa.

### 4.6 Elementos irrelevantes y comentarios

Los espacios, tabuladores, retornos de carro y saltos de línea separan tokens y no tienen otro significado: el lenguaje no es sensible a la indentación. Los comentarios empiezan con `#` y llegan hasta el final de la línea; no hay comentarios de bloque. No existe continuación de línea: una cadena o un comentario no puede partirse con una barra invertida.

### 4.7 Errores léxicos

El analizador reporta línea y columna en cuatro casos: carácter fuera del alfabeto (por ejemplo, una tilde en un identificador), cadena sin cerrar, escape no válido y carácter no reconocido. Un quinto caso, el identificador de más de 32 caracteres, se detecta antes de consultar la tabla de palabras reservadas. El mensaje de la tilde es intencionalmente didáctico: explica que la estructura es ASCII y que las tildes solo se admiten dentro de cadenas.

## 5. Especificación sintáctica

### 5.1 Gramática EBNF

La notación usa `[ ]` para lo opcional, `{ }` para la repetición y `|` para la alternativa. Los terminales en mayúsculas son clases léxicas.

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

### 5.2 Precedencia y asociatividad

| Nivel | Operadores | Asociatividad |
|---|---|---|
| 1 (menor) | `\|\|` | izquierda |
| 2 | `&&` | izquierda |
| 3 | `no` | prefijo, no asociativo |
| 4 | `==`, `!=`, `<`, `<=`, `>`, `>=` | no asociativo |
| 5 | `+`, `-` | izquierda |
| 6 | `*`, `/` | izquierda |
| 7 (mayor) | acceso `.`, llamada `( )` | izquierda |

La comparación es no asociativa: `a < b < c` no es una expresión válida y se rechaza en la sintaxis, en lugar de interpretarse como `(a < b) < c`, que compararía un booleano con un número. Esa decisión evita un error clásico de principiantes y hace que el verificador no tenga que decidir qué hacer con un booleano en una comparación de orden.

### 5.3 Análisis LL y decisiones de la gramática

La gramática es de contexto libre y se analiza con descenso recursivo. En el nivel de sentencia se necesita **dos tokens de anticipación**: si la sentencia empieza con un identificador, el siguiente token decide entre una llamada (`ID "("`) y una asignación (`ID "="` o `ID "."`). El resto de las decisiones es LL(1). Los bloques se cierran con palabras (`fin_si`, `fin_mientras`, `hasta`), de modo que no existe el problema del `else` colgante: cada `si` tiene un cierre explícito y las ramas no se cruzan.

| Sentencia | FIRST |
|---|---|
| `declaracion` | `constante`, `entero`, `decimal`, `booleano`, `cadena`, `waypoint` |
| `asignacion` | `ID` seguido de `=` o `.` |
| `llamada ";"` | `ID` seguido de `(`, o cualquiera de las 14 primitivas |
| `condicional` | `si` |
| `bucle_mientras` | `mientras` |
| `bucle_repetir` | `repetir` |
| `salida` | `salir` |
| `cierre` | `terminar_mision` |

La producción `llamada` admite un `ID` como nombre para dejar espacio a futuras funciones de misión; el verificador solo conoce las catorce primitivas y rechaza cualquier otro nombre con "funcion no declarada". La gramática no se cierra a una decisión semántica que puede cambiar.

### 5.4 Una derivación completa

La sentencia `si leer_bateria() < 18% entonces terminar_mision; fin_si` se deriva así: `sentencia → condicional → "si" expresion "entonces" { sentencia } "fin_si"`; la expresión baja por `disyuncion → conjuncion → negacion → comparacion → aritmetica → termino → factor → llamada`, y la comparación consume `leer_bateria() < 18%`. El cuerpo es una `sentencia → cierre → "terminar_mision" ";"`. La palabra `fin_si` cierra el bloque. La derivación no requiere retroceso: en cada paso el token de entrada determina la producción.

### 5.5 Detalles sintácticos deliberados

`repetir ... hasta condicion;` lleva punto y coma después de la condición porque `hasta` no es un delimitador de bloque sino un operador de cierre con expresión; el punto y coma mantiene la uniformidad de las sentencias. El constructor `waypoint(...)` usa la palabra reservada del tipo, no una función especial: es la única forma de crear un valor compuesto y evita que el lenguaje necesite arreglos o estructuras genéricas. `salir;` solo existe dentro de un bucle y el verificador lo comprueba; no hay `continuar` ni etiquetas.

## 6. Semántica y verificación

### 6.1 Tipos

| Tipo | Valores | Uso |
|---|---|---|
| `entero` | enteros de 64 bits | contadores, ciclos, intentos |
| `decimal` | punto flotante de doble precisión, con dimensión opcional | altitudes, distancias, batería, velocidades |
| `booleano` | `verdadero`, `falso` | condiciones y banderas de misión |
| `cadena` | texto UTF-8 | mensajes de telemetría |
| `waypoint` | tres coordenadas `x`, `y`, `z` en metros | destinos y puntos de espera |

No hay conversión implícita de `decimal` a `entero`: una altitud fraccionaria no se trunca en silencio. Sí se permite `entero` a `decimal` cuando el destino no tiene dimensión, porque es una ampliación sin pérdida.

### 6.2 Reglas de buena formación

1. Toda variable se declara antes de usarse y no se redeclara en el mismo ámbito.
2. Una `constante` no puede reasignarse.
3. La asignación respeta el tipo y la dimensión declarados.
4. Los operadores aritméticos solo reciben números; `&&`, `||` y `no`, booleanos.
5. La condición de `si`, `mientras` y `hasta` es booleana.
6. `salir` solo aparece dentro de un bucle.
7. Solo los `waypoint` tienen miembros `x`, `y`, `z`.
8. La última sentencia de primer nivel es `terminar_mision;`.

### 6.3 Verificación dimensional

Una magnitud es un `decimal` con una dimensión asociada. La dimensión viaja con el literal y con la variable que lo recibe. Las reglas son:

| Operación | Regla | Ejemplo válido | Ejemplo rechazado |
|---|---|---|---|
| `+`, `-` | dimensiones iguales, o una sin dimensión | `altitud + 6.0m` | `altitud + 18%` |
| `*` | como máximo una magnitud con unidad | `paso * 2` | `3.0m * 2.0m` |
| `/` | el divisor no tiene dimensión | `distancia / 2` | `12.0m / 3.0m` |
| comparación | dimensiones compatibles | `bateria < 18%` | `altitud < 50` |
| argumento de primitiva | dimensión exacta de la firma | `despegar(12.0m)` | `despegar(12)` |

La comparación `altitud < 50` se rechaza porque `50` no tiene unidad: el operador debe escribir `50.0m` o `50m`. La estrictez es intencional. Un lenguaje de vuelo no puede adivinar si 50 son metros, pies o porcentaje.

### 6.4 Contratos de las primitivas

Cada primitiva tiene precondiciones y postcondiciones. El intérprete las comprueba en ejecución y devuelve `falso` cuando no se cumplen, sin lanzar una excepción: la misión decide qué hacer.

| Primitiva | Precondición | Postcondición | Retorno |
|---|---|---|---|
| `armar_motores()` | altitud 0, batería ≥ 5% | motores armados | `booleano` |
| `despegar(h)` | armado, `1m ≤ h ≤ 120m` | altitud = h, modo vuelo | `booleano` |
| `aterrizar_seguro()` | — (idempotente en tierra) | altitud 0, motores desarmados | `booleano` |
| `mover_a(x, y, z)` | armado, en vuelo, `1m ≤ z ≤ 120m` | posición y altitud actualizadas | `booleano` |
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

`terminar_mision` no es una primitiva sino una sentencia de cierre. Su semántica es un invariante: si al ejecutarse los motores están armados, el intérprete activa el retorno a base, aterriza y desarma; después cierra el programa. El invariante final es siempre `altitud = 0` y `motores = desarmados`.

### 6.5 Programas que el verificador rechaza

La mejor prueba de un verificador son los programas que no deja pasar. Estos tres fragmentos se probaron contra el simulador y producen exactamente estos mensajes:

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

## 7. Escenario Operativo A: evasión y batería crítica

### 7.1 Estrategia

El dron patrulla en línea recta a 12 m de altitud. En cada ciclo lee batería, distancia al obstáculo y altitud. Si la batería cae por debajo de 18%, registra el evento, activa el retorno a base y sale del bucle. Si la distancia es menor que 3.5 m, registra la evasión y asciende 6 m sobre la altitud actual; si el corredor está libre, avanza 10 m. El bucle tiene un tope de 24 ciclos para que la misión no sea infinita aunque los sensores fallen.

### 7.2 Código completo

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

### 7.3 Lectura del programa

- Las cinco constantes fijan los umbrales de la misión: 3.5 m de obstáculo, 18% de batería, 12 m de crucero, 10 m de paso y 24 ciclos. Cambiar la política de vuelo es cambiar una línea, no reescribir el programa.
- `armar_motores()` se niega a armar si la batería es insuficiente o si el dron ya está en vuelo; el programa trata el fallo como una cancelación limpia.
- El `mientras` declara tres variables locales en cada iteración: batería, obstáculo y altitud. El ámbito de bloque evita que una lectura vieja se reutilice por error.
- La cadena `si / sino_si / sino` prioriza la batería sobre el obstáculo: primero se decide si la misión puede continuar; solo después se resuelve la trayectoria.
- `activar_retorno_base()` deja el dron a 5 m sobre la base; el `salir` abandona el bucle y el `aterrizar_seguro()` final completa el descenso. El cierre no depende de que el operador recuerde desarmar.
- `mover_a` usa `actual.x + PASO_RUTA` y `altitud + 6.0m`: dos operaciones con dimensión metros, verificadas antes de ejecutar.

### 7.4 Traza real (extracto)

La ejecución completa produce 183 tokens, 13 sentencias de primer nivel, 11 declaraciones y 8 ciclos. Este extracto conserva el ciclo de evasión y el de batería crítica; las líneas intermedias son repeticiones del patrón de patrulla. En el séptimo ciclo la batería queda en 18.2 %, apenas por encima del umbral, y la misión continúa; en el octavo cae a 14.4 % y la guarda de batería se activa.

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

| Métrica | Valor |
|---|---|
| Ciclos ejecutados | 8 |
| Evasiones | 1 |
| Eventos registrados | 3 |
| Batería final | 12.4 % |
| Altitud final | 0.0 m |
| Motores | desarmados |
| Checksum de la traza | `0x6003b658` |
| Veredicto | cierre seguro |

El descenso de batería de 41% a 14.4% en ocho ciclos es una simplificación del entorno sintético: el perfil imputa 3% por muestreo y 0.8% por movimiento para que la traza quepa en pantalla. No es una regla del lenguaje; es una decisión del banco de pruebas, documentada para que el resultado sea reproducible.

## 8. Escenario Operativo B: misión de entrega

### 8.1 Estrategia

Antes de despegar, el programa comprueba batería suficiente, despeje mínimo y armado de motores. Vuela al destino y solo libera la carga si el obstáculo está fuera del umbral y la velocidad es de estacionario. Si la aproximación se bloquea, se repliega al punto de espera y reintenta; si la batería cae por debajo del mínimo durante la espera, aterriza en zona segura y cierra. Al final, si no entregó, activa RTL; si entregó pero la reserva es baja, también activa RTL; si todo está en orden, programa el regreso.

### 8.2 Código completo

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

### 8.3 Lectura del programa

- Las guardas previas al despegue son tres `si` independientes y no un `&&`: cada una registra un motivo distinto, y un operador que lee la telemetría sabe exactamente por qué no voló.
- `waypoint` permite nombrar destinos y puntos de espera una sola vez. `mover_a(destino.x, destino.y, destino.z)` es explícito: el lenguaje no esconde la tridimensionalidad.
- La condición de entrega combina distancia y velocidad con `&&`. La velocidad debe ser menor que `1.0m/s` para considerar que el dron está estacionario sobre el punto; liberar carga en movimiento es un riesgo operativo.
- El `sino` del bloque interno es el plan alterno: repliegue al punto de espera y reintento. El contador `intentos` y el tope de tres evitan un bucle infinito si la condición adversa es persistente.
- La decisión final tiene tres ramas: no entregó → RTL; entregó con reserva baja → RTL; entregó con reserva suficiente → regreso programado. En los tres casos se aterriza y se cierra.

### 8.4 Traza real y resultado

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

| Métrica | Valor |
|---|---|
| Intentos de aproximación | 2 |
| Carga | liberada |
| Eventos registrados | 4 |
| Batería final | 41.0 % |
| Altitud final | 0.0 m |
| Motores | desarmados |
| Checksum de la traza | `0x2d81e175` |
| Veredicto | cierre seguro |

### 8.5 Correspondencia con el enunciado

| Exigencia | Dónde se cumple |
|---|---|
| Bucle iterativo de misión | `mientras entregado == falso && intentos < MAXIMO_INTENTOS` |
| Consulta de obstáculo y batería | `distancia_obstaculo()`, `leer_bateria()`, `leer_velocidad()` |
| Condición de objetivo alcanzable | distancia ≥ 2.0 m y velocidad < 1.0 m/s |
| Acción de liberación | `liberar_carga()` dentro de la guarda |
| Plan alterno ante condición adversa | repliegue al punto de espera y reintento |
| Cierre sin motores armados | `aterrizar_seguro()` y `terminar_mision` |

## 9. Implementación de referencia

El repositorio incluye un analizador y simulador en Python 3 (sin dependencias externas) que sirve como prueba de la especificación. La arquitectura tiene cuatro etapas:

1. **Léxico** (`Lexer`): convierte el texto en tokens, reconoce magnitudes por coincidencia más larga y reporta línea y columna.
2. **Sintáctico** (`Parser`): descenso recursivo LL(2); construye un AST de nodos etiquetados.
3. **Verificación** (`Verificador`): ámbitos, tipos, dimensiones, constantes, `salir` y cierre final.
4. **Ejecución** (`Interprete`): evalúa el AST contra un `Dron` con perfiles deterministas A y B y produce la traza, el checksum y el veredicto.

Los dos programas se ejecutan así:

```text
python simulador/zwflight.py --check programas/escenario_a_evasion.zwf
python simulador/zwflight.py programas/escenario_a_evasion.zwf
python simulador/zwflight.py programas/escenario_b_entrega.zwf
```

El simulador no pretende ser un controlador de vuelo. Su función es **falsar la especificación**: si una regla del documento no se puede implementar o produce resultados contradictorios, el código lo revela. Los perfiles A y B son entornos sintéticos y deterministas, con secuencias de obstáculos y consumos fijos, para que cualquier evaluador obtenga el mismo checksum. La correspondencia con un dron real exigiría un backend que traduzca las primitivas a MAVLink, pero esa capa no cambia el lenguaje: es precisamente la separación que un DSL de dominio busca.

## 10. Conclusiones

Diseñar ZW-FLIGHT obliga a tomar decisiones que un lenguaje de propósito general deja abiertas. La primera es el **vocabulario**: catorce primitivas bastan para describir una misión completa porque el dominio es acotado. La segunda es la **unidad**: adherirla al literal convierte un error de integración en un error de compilación. La tercera es la **seguridad**: el cierre obligatorio y los contratos de las primitivas hacen que el estado final seguro sea un invariante, no una recomendación.

El caso de `&&` y `||` resume el método. Una colisión entre la coordenada `y` y la conjunción `y` no se resuelve con una excepción en el analizador, sino cambiando el nivel en el que se expresa la conjunción. El lenguaje gana claridad y el documento puede explicar por qué. Ese tipo de decisión —visible, justificable y comprobable— es lo que separa un DSL de una API con palabras bonitas.

La verificación dimensional y el análisis estático total permiten afirmar algo que el enunciado pide demostrar: la expresión `despegar(12)` no falla en tiempo de vuelo, falla antes de ejecutar. En un sistema ciberfísico, esa diferencia entre un error detectado en tierra y un error detectado a 15 metros de altura es la diferencia entre una corrección y un accidente.

Queda trabajo futuro: funciones de misión con parámetros, arreglos de waypoints para rutas largas, un backend MAVLink y la simulación 3D del reto opcional. Ninguno de esos añadidos cambia las decisiones centrales; todos tendrían que respetar el cierre seguro y la verificación dimensional. Esa es la prueba de que el núcleo del lenguaje está bien elegido.

## Referencias

- Aho, A. V., Lam, M. S., Sethi, R. y Ullman, J. D. (2006). *Compilers: Principles, Techniques, and Tools* (2.ª ed.). Addison-Wesley.
- Fowler, M. (2010). *Domain-Specific Languages*. Addison-Wesley.
- Parr, T. (2013). *Language Implementation Patterns*. Pragmatic Bookshelf.
- NASA (1999). *Mars Climate Orbiter Mishap Investigation Board: Phase I Report*. National Aeronautics and Space Administration.
- ArduPilot Development Team. (2024). *ArduPilot: Copter documentation*. https://ardupilot.org/copter/
- PX4 Development Team. (2024). *PX4 Autopilot user guide*. https://docs.px4.io/
- RTCA. (2011). *DO-178C: Software Considerations in Airborne Systems and Equipment Certification*.
- Python Software Foundation. (2024). *The Python Language Reference*. https://docs.python.org/3/reference/

## Anexo A: tabla exhaustiva de tokens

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

| Caso | Entrada | Resultado esperado | Resultado obtenido |
|---|---|---|---|
| A | `escenario_a_evasion.zwf` | 8 ciclos, 1 evasión, cierre seguro | OK, `0x6003b658` |
| B | `escenario_b_entrega.zwf` | 2 intentos, carga liberada, cierre seguro | OK, `0x2d81e175` |
| Unidad | `despegar(12);` | rechazo dimensional | `espera una magnitud en m` |
| Contexto | `salir;` fuera de bucle | rechazo de contexto | `solo puede usarse dentro de un bucle` |
| Cierre | programa sin `terminar_mision` | rechazo estructural | `debe cerrar con 'terminar_mision;'` |
