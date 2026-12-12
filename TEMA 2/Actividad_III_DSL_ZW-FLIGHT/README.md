# Actividad III — ZW-FLIGHT

**Diseño de un lenguaje de dominio específico para misiones de vuelo de drones.**
Lenguaje y compiladores · UNEG 2026-II · Equipo Zero Warnings · Autor: Carlos Zorrilla.

ZW-FLIGHT es un DSL para operar misiones sobre un sistema ciberfísico simulado: un dron con
propulsión, sensores inerciales y de proximidad, telemetría energética y carga útil. El lenguaje
se construye desde el vocabulario del operador (`despegar`, `mover_a`, `distancia_obstaculo`,
`activar_retorno_base`) y no desde el de un lenguaje de propósito general. La seguridad operacional
se impone por diseño: todo programa cierra con `terminar_mision;` y el intérprete garantiza
altitud cero y motores desarmados.

## Contenido

| Ruta | Qué es |
|---|---|
| `../Informe_Tema2_Unificado/Informe_Tema2_Unificado.pdf` | Documento formal unificado del Tema 2; el capítulo 4 contiene la especificación completa de ZW-FLIGHT con trazas reales. |
| `Presentacion_Defensa_Actividad_III.pdf` | Diapositivas de la defensa (16:9, 9 diapositivas). |
| `docs/especificacion_ZW-FLIGHT.md` | Fuente en Markdown del documento formal. |
| `docs/gramatica_ZW-FLIGHT.ebnf` | Gramática EBNF completa y clases léxicas. |
| `programas/escenario_a_evasion.zwf` | Programa del Escenario A: patrulla, evasión de obstáculos y batería crítica. |
| `programas/escenario_b_entrega.zwf` | Programa del Escenario B: entrega con plan alterno y reserva de retorno. |
| `simulador/zwflight.py` | Analizador léxico, sintáctico, verificador semántico dimensional y simulador. |

## Cómo ejecutarlo

Requiere Python 3.10 o superior, sin dependencias externas.

```bash
python simulador/zwflight.py --check programas/escenario_a_evasion.zwf
python simulador/zwflight.py programas/escenario_a_evasion.zwf
python simulador/zwflight.py programas/escenario_b_entrega.zwf
```

- `--check` analiza y verifica sin ejecutar: tokens, sentencias, declaraciones y errores.
- `--tokens` imprime la tabla de tokens con línea y columna.
- Sin opciones, ejecuta la misión e imprime la traza, el estado final, el checksum y el veredicto.

## Resultados de referencia

| | Escenario A | Escenario B |
|---|---|---|
| Tokens | 183 | 265 |
| Sentencias de primer nivel | 13 | 19 |
| Declaraciones verificadas | 11 | 10 |
| Ciclos / intentos | 8 ciclos | 2 intentos |
| Desenlace | 1 evasión, RTL por batería crítica | carga liberada, RTL por reserva baja |
| Batería final | 12.4 % | 41.0 % |
| Altitud final | 0.0 m | 0.0 m |
| Motores | desarmados | desarmados |
| Checksum | `0x6003b658` | `0x2d81e175` |

Los perfiles A y B son entornos sintéticos deterministas: la misma versión del simulador produce
siempre la misma traza y el mismo checksum.

## Decisiones de diseño en una línea

1. **Español en el vocabulario, ASCII en la estructura**: `posicion` y `posición` no son dos lexemas.
2. **Bloques con `fin_si` / `fin_mientras`**, no llaves ni indentación significativa.
3. **`&&` y `||` en lugar de «y» y «o»**: la conjunción «y» colisiona con la coordenada `destino.y`.
4. **La unidad va pegada al literal** (`3.5m`, `18%`, `1.0m/s`): el verificador exige magnitudes y
   rechaza comparar metros con porcentajes.
5. **Cierre seguro obligatorio**: `terminar_mision;` fuerza RTL y aterrizaje si quedan motores armados.

## Verificación negativa

El verificador rechaza, entre otros:

```text
despegar(12);        → despegar espera una magnitud en m y recibio sin unidad
salir;               → 'salir' solo puede usarse dentro de un bucle
(sin cierre)         → el programa debe cerrar con 'terminar_mision;' como ultima sentencia
```
