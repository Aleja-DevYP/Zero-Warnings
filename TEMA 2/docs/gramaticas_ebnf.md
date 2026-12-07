# Análisis sintáctico: gramáticas de las estructuras de control esenciales

**Actividad II — Zero Warnings — Lenguaje y compiladores (2026-II)**

Notación: EBNF extendida (`[ ]` opcional, `{ }` repetición, `|` alternativa).
Los terminales léxicos se escriben entre comillas; los no terminales en
minúsculas. `NEWLINE`, `INDENT` y `DEDENT` son **tokens producidos por el
analizador léxico**, no caracteres.

---

## 1. La cadena de análisis, en los cuatro lenguajes

```
 caracteres → analizador léxico → tokens → analizador sintáctico → AST
```

La diferencia está en el segundo eslabón: Python y Mojo entregan al parser una
secuencia con marcas de bloque (`INDENT`/`DEDENT`), mientras R, Rust y JavaScript
entregan llaves literales. La jerarquía sintáctica resultante es equivalente; el
costo del análisis no lo es.

---

## 2. Python

### 2.1 Tokens de bloque (gramática del lexer)

```
NEWLINE  ::= "\n"                          (fin de línea lógica)
INDENT   ::= (espacios | tabulaciones)+    (columna mayor que la de la pila)
DEDENT   ::= ε                             (columna menor que la de la pila)

NAME     ::= XID_Start (XID_Continue | "_")*
NUMBER   ::= integer | float | imaginary
STRING   ::= [r|b|f|u] ( "'" ... "'" | "\"" ... "\"" | "'''" ... "'''" | "\"\"\"" ... "\"\"\"" )
```

### 2.2 Gramática de las estructuras de control

```
program      ::= { statement } EOF
statement    ::= simple_stmt NEWLINE | compound_stmt

suite        ::= simple_stmt NEWLINE
               | NEWLINE INDENT statement { statement } DEDENT      (* <-- bloque *)
block        ::= suite

if_stmt      ::= "if" expr ":" suite
                 { "elif" expr ":" suite }
                 [ "else" ":" suite ]

while_stmt   ::= "while" expr ":" suite [ "else" ":" suite ]

for_stmt     ::= "for" target_list "in" expr_list ":" suite [ "else" ":" suite ]

funcdef      ::= "def" NAME "(" [ parameters ] ")" [ "->" expr ] ":" suite

parameters   ::= parameter { "," parameter } [ "," ]
parameter    ::= NAME [ ":" expr ] [ "=" expr ]
               | "*" NAME | "**" NAME

expr         ::= or_expr [ "if" or_expr "else" expr ]        (* expresión condicional *)
or_expr      ::= and_expr { "or" and_expr }
and_expr     ::= not_expr { "and" not_expr }
not_expr     ::= "not" not_expr | comparison
comparison   ::= arith { ("=="|"!="|"<"|"<="|">"|">="|"in"|"not" "in"|"is"|"is" "not") arith }
```

**Observación formal:** `suite` es el único punto donde `INDENT`/`DEDENT` aparecen.
Toda la estructura de bloques del lenguaje se reduce a esa producción; el parser
no necesita ninguna otra regla para saber dónde termina un cuerpo.

### 2.3 Derivación de un bucle con condicional

```
while_stmt
 ├─ "while" expr ":"
 │    └─ comparison → arith ">" arith
 └─ suite
      ├─ NEWLINE INDENT
      ├─ if_stmt
      │    ├─ "if" expr ":" suite ( simple_stmt NEWLINE )
      │    └─ "else" ":" suite ( simple_stmt NEWLINE )
      └─ DEDENT
```

---

## 3. R

### 3.1 Gramática (subconjunto de `gram.y` de R)

```
program    ::= { expr [ ";" | NEWLINE ] } EOF
expr       ::= assign_expr
assign_expr::= expr ("<-" | "=" | "<<-") expr | if_expr | for_expr | while_expr
             | repeat_expr | function_expr | block | unary_expr

block      ::= "{" { expr [ ";" | NEWLINE ] } "}"          (* <-- bloque con llaves *)

if_expr    ::= "if" "(" expr ")" expr [ "else" expr ]

for_expr   ::= "for" "(" SYMBOL "in" expr ")" expr

while_expr ::= "while" "(" expr ")" expr

repeat_expr::= "repeat" expr

function_expr ::= "function" "(" [ formals ] ")" expr
formals    ::= SYMBOL [ "=" expr ] { "," SYMBOL [ "=" expr ] } | "..."
```

**Observación formal:** el cuerpo de `if`, `for`, `while` y `function` es **una
sola expresión**. Un bloque de varias sentencias solo existe porque `{ ... }` es,
él mismo, una expresión (`block`). Esto explica dos comportamientos típicos de R:
que `function` devuelva el valor de su última expresión y que un `if` sin llaves
solo abarque la sentencia siguiente.

### 3.2 Derivación

```
for_expr
 ├─ "for" "(" SYMBOL "in" expr ")"      →  for (i in 1:n)
 └─ block
      ├─ "{"
      ├─ expr ( if_expr )
      │    ├─ "if" "(" expr ")"
      │    └─ block
      └─ "}"
```

---

## 4. Rust

### 4.1 Gramática (subconjunto de la referencia)

```
crate       ::= { item }
item        ::= fn_item | struct_item | impl_item | ...

fn_item     ::= [ "pub" ] [ "const" ] "fn" IDENT
                "(" [ fn_params ] ")" [ "->" type ] block_expr

fn_params   ::= fn_param { "," fn_param } [ "," ]
fn_param    ::= pattern ":" type

block_expr  ::= "{" { statement } [ expr ] "}"        (* <-- bloque con llaves *)

statement   ::= "let" pattern [ ":" type ] [ "=" expr ] ";"
              | item
              | expr ";"

expr        ::= literal | path | block_expr
              | if_expr | loop_expr | while_expr | for_expr | match_expr
              | ... | expr binop expr

if_expr     ::= "if" expr_no_struct block_expr
                ( "else" "if" expr_no_struct block_expr )*
                [ "else" block_expr ]

while_expr  ::= [ lifetime ":" ] "while" expr_no_struct block_expr

loop_expr   ::= [ lifetime ":" ] "loop" block_expr

for_expr    ::= [ lifetime ":" ] "for" pattern "in" expr block_expr

match_expr  ::= "match" expr_no_struct "{" { match_arm } "}"
match_arm   ::= [ attributes ] pattern [ "if" expr ] "=>" ( expr "," | block_expr )
```

**Observación formal:** las tres estructuras de control son **expresiones**
(`expr`), no sentencias. Un `if` produce un valor y puede ir a la derecha de un
`=`; si devuelve `()` es un `if` «de sentencia». El bloque termina con una
expresión opcional sin `;`, distinción que el parser hace explícita y que en
Python no existe.

### 4.2 Derivación

```
fn_item
 ├─ "fn" "main" "(" ")" 
 └─ block_expr
      ├─ "{"
      ├─ statement : let mut total = 0.0 ;
      ├─ statement : for_expr
      │     ├─ "for" pattern "in" expr  →  for k in 0..n
      │     └─ block_expr
      └─ expr  (la última expresión, sin ";" → valor de retorno)
      └─ "}"
```

---

## 5. Mojo

### 5.1 Gramática (sintaxis tipo Python con declaración tipada)

```
program     ::= { statement } EOF
suite       ::= simple_stmt NEWLINE
              | NEWLINE INDENT statement { statement } DEDENT

fn_def      ::= ( "fn" | "def" ) NAME "(" [ params ] ")"
                [ "->" type ] [ "raises" ] ":" suite

params      ::= param { "," param } [ "," ]
param       ::= [ "owned" | "borrowed" | "inout" | "out" ]
                [ "var" ] pattern [ ":" type ] [ "=" expr ]

if_stmt     ::= "if" expr ":" suite { "elif" expr ":" suite } [ "else" ":" suite ]
while_stmt  ::= "while" expr ":" suite
for_stmt    ::= "for" pattern "in" expr ":" suite

var_decl    ::= "var" NAME [ ":" type ] "=" expr
alias_decl  ::= "alias" NAME "=" type
```

**Observación formal:** la diferencia respecto de Python no está en la forma del
bloque (`suite` es idéntica) sino en el **tipo de los parámetros y en el efecto
`raises`**, que forma parte de la producción: una función que no declara `raises`
no puede propagar errores, y eso lo verifica el analizador semántico sobre el AST.

### 5.2 Derivación

```
fn_def
 ├─ "fn" "multiplicar" "(" params ")" "->" "List[Float64]" "raises" ":"
 └─ suite
      ├─ NEWLINE INDENT
      ├─ simple_stmt : var c = List[Float64](capacity = n * n) NEWLINE
      ├─ simple_stmt : for_stmt
      │      ├─ "for" "_" "in" "range" "(" expr ")" ":"
      │      └─ suite
      └─ DEDENT
```

---

## 6. JavaScript (complemento)

```
program     ::= { statement }
statement   ::= block | if_stmt | while_stmt | do_stmt | for_stmt
              | func_decl | return_stmt | expr_stmt ";"

block       ::= "{" { statement } "}"

if_stmt     ::= "if" "(" expr ")" statement [ "else" statement ]

while_stmt  ::= "while" "(" expr ")" statement
do_stmt     ::= "do" statement "while" "(" expr ")" ";"

for_stmt    ::= "for" "(" [ expr ] ";" [ expr ] ";" [ expr ] ")" statement
for_of      ::= "for" "(" [ "var" | "let" | "const" ] IDENT ( "in" | "of" ) expr ")" statement

func_decl   ::= "function" IDENT "(" [ params ] ")" block
arrow_fn    ::= "(" [ params ] ")" "=>" ( expr | block )
```

La ambigüedad clásica de JavaScript aparece en `expr` → `{ }`: al inicio de una
sentencia, `{` se interpreta como bloque y no como objeto, por eso el parser
necesita el contexto (`expression statement` no puede empezar con `{` ni con
`function`).

---

## 7. Cuadro resumen de la jerarquía sintáctica

| Elemento | R | Python | Rust | Mojo |
|---|---|---|---|---|
| Condicional | `if (c) e1 else e2` (expresión) | `if c:` + suite (sentencia) | `if c { } else { }` (expresión) | `if c:` + suite |
| Bucle condicional | `while (c) e` | `while c:` + suite | `while c { }` | `while c:` + suite |
| Bucle enumerado | `for (i in v) e` | `for i in v:` + suite | `for p in e { }` | `for p in e:` + suite |
| Bucle infinito | `repeat e` | `while True:` | `loop { }` | `while True:` |
| Subprograma | `function(a) e` | `def f(a): suite` | `fn f(a: T) -> U { }` | `fn f(a: T) -> U: suite` |
| Delimitador de bloque | `{ }` | `INDENT/DEDENT` | `{ }` | `INDENT/DEDENT` |
| El bloque es | expresión | sentencia compuesta | expresión | sentencia compuesta |

**Conclusión sintáctica:** las cinco gramáticas son equivalentes en poder
expresivo (todas describen lenguajes recursivamente enumerables vía gramáticas
libres de contexto con acciones), pero difieren en **dónde colocan la información
de estructura**: en tokens (Python, Mojo), en llaves (R, Rust, JavaScript) o en
expresiones (R y Rust, donde el bloque es un valor). Esa decisión es la que hace
que «el mismo» bucle tenga tres árboles de derivación distintos y tres costos de
análisis distintos.
