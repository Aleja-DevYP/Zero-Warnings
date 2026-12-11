#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ZW-FLIGHT: analizador lexico, parser, verificador semantico y simulador
de referencia del DSL definido en docs/especificacion_ZW-FLIGHT.md.

Uso:
    python zwflight.py programas/escenario_a_evasion.zwf
    python zwflight.py --check programas/escenario_b_entrega.zwf
    python zwflight.py --tokens programas/escenario_a_evasion.zwf
"""

from __future__ import annotations

import sys
import zlib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

# --------------------------------------------------------------------------- #
# 1. Tabla de simbolos
# --------------------------------------------------------------------------- #

RESERVADAS = {
    # control
    "si", "entonces", "sino_si", "sino", "fin_si",
    "mientras", "hacer", "fin_mientras", "repetir", "hasta", "salir",
    # cierre seguro
    "terminar_mision",
    # tipos y modificador
    "entero", "decimal", "booleano", "cadena", "waypoint", "constante",
    # literales logicos
    "verdadero", "falso",
    # operadores logicos
    "no",
    # primitivas de vuelo
    "armar_motores", "despegar", "aterrizar_seguro", "mover_a",
    "leer_altitud", "leer_bateria", "distancia_obstaculo",
    "activar_retorno_base", "liberar_carga",
    # telemetria y registro
    "registrar", "leer_posicion", "leer_velocidad",
    "leer_voltaje", "leer_temperatura",
}

TIPOS = {"entero", "decimal", "booleano", "cadena", "waypoint"}

# firma: (parametros, retorno). Cada parametro es (tipo, dimension).
FIRMAS: dict[str, tuple[list[tuple[str, str | None]], tuple[str, str | None] | None]] = {
    "armar_motores": ([], ("booleano", None)),
    "despegar": ([("decimal", "m")], ("booleano", None)),
    "aterrizar_seguro": ([], ("booleano", None)),
    "mover_a": ([("decimal", "m"), ("decimal", "m"), ("decimal", "m")], ("booleano", None)),
    "leer_altitud": ([], ("decimal", "m")),
    "leer_bateria": ([], ("decimal", "%")),
    "distancia_obstaculo": ([], ("decimal", "m")),
    "activar_retorno_base": ([], ("booleano", None)),
    "liberar_carga": ([], ("booleano", None)),
    "registrar": ([("cadena", None)], None),
    "leer_posicion": ([], ("waypoint", None)),
    "leer_velocidad": ([], ("decimal", "m/s")),
    "leer_voltaje": ([], ("decimal", "V")),
    "leer_temperatura": ([], ("decimal", "C")),
}

UNIDADES = ("m/s", "m", "%", "V", "C", "s")

# --------------------------------------------------------------------------- #
# 2. Lexer
# --------------------------------------------------------------------------- #


class ErrorZW(Exception):
    def __init__(self, mensaje: str, linea: int = 0, columna: int = 0):
        super().__init__(mensaje)
        self.mensaje = mensaje
        self.linea = linea
        self.columna = columna

    def __str__(self) -> str:
        if self.linea:
            return f"linea {self.linea}, columna {self.columna}: {self.mensaje}"
        return self.mensaje


@dataclass
class Token:
    clase: str          # ID, INT, DEC, MAG, STR, KW, OP, PUNT, EOF
    valor: Any
    linea: int
    columna: int
    dimension: str | None = None


class Lexer:
    def __init__(self, fuente: str):
        self.fuente = fuente
        self.i = 0
        self.linea = 1
        self.columna = 1
        self.tokens: list[Token] = []

    def _avanzar(self, n: int = 1) -> str:
        trozo = self.fuente[self.i:self.i + n]
        for c in trozo:
            if c == "\n":
                self.linea += 1
                self.columna = 1
            else:
                self.columna += 1
        self.i += n
        return trozo

    def _error(self, mensaje: str) -> ErrorZW:
        return ErrorZW(mensaje, self.linea, self.columna)

    def analizar(self) -> list[Token]:
        n = len(self.fuente)
        while self.i < n:
            c = self.fuente[self.i]

            if c in " \t\r":
                self._avanzar()
                continue
            if c == "\n":
                self._avanzar()
                continue
            if c == "#":
                while self.i < n and self.fuente[self.i] != "\n":
                    self._avanzar()
                continue

            if c.isdigit():
                self._numero()
                continue

            if c == "_" or ("A" <= c <= "Z") or ("a" <= c <= "z"):
                self._identificador()
                continue

            if c == '"':
                self._cadena()
                continue

            if c in "()[],;.":
                self.tokens.append(Token("PUNT", c, self.linea, self.columna))
                self._avanzar()
                continue

            dos = self.fuente[self.i:self.i + 2]
            if dos in ("==", "!=", "<=", ">=", "&&", "||"):
                self.tokens.append(Token("OP", dos, self.linea, self.columna))
                self._avanzar(2)
                continue
            if c in "=<>+-*/":
                self.tokens.append(Token("OP", c, self.linea, self.columna))
                self._avanzar()
                continue

            if c in "áéíóúÁÉÍÓÚñÑ":
                raise self._error(
                    f"caracter '{c}' fuera del alfabeto: los identificadores y "
                    "palabras reservadas de ZW-FLIGHT son ASCII sin tilde"
                )
            raise self._error(f"caracter no reconocido: {c!r}")

        self.tokens.append(Token("EOF", None, self.linea, self.columna))
        return self.tokens

    def _numero(self) -> None:
        ini_linea, ini_col = self.linea, self.columna
        inicio = self.i
        while self.i < len(self.fuente) and self.fuente[self.i].isdigit():
            self._avanzar()
        es_decimal = False
        if (self.i + 1 < len(self.fuente)
                and self.fuente[self.i] == "."
                and self.fuente[self.i + 1].isdigit()):
            es_decimal = True
            self._avanzar()
            while self.i < len(self.fuente) and self.fuente[self.i].isdigit():
                self._avanzar()
        texto = self.fuente[inicio:self.i]

        unidad = None
        resto = self.fuente[self.i:self.i + 3]
        for u in UNIDADES:
            if resto.startswith(u):
                # 'm' no debe consumir el inicio de un identificador como 'max'
                siguiente = self.fuente[self.i + len(u):self.i + len(u) + 1]
                if u == "m" and (siguiente.isalnum() or siguiente == "_"):
                    continue
                unidad = u
                self._avanzar(len(u))
                break

        valor: Any = float(texto) if es_decimal else int(texto)
        if unidad is not None:
            self.tokens.append(Token("MAG", valor, ini_linea, ini_col, unidad))
        elif es_decimal:
            self.tokens.append(Token("DEC", valor, ini_linea, ini_col))
        else:
            self.tokens.append(Token("INT", valor, ini_linea, ini_col))

    def _identificador(self) -> None:
        ini_linea, ini_col = self.linea, self.columna
        inicio = self.i
        while self.i < len(self.fuente):
            c = self.fuente[self.i]
            if c == "_" or c.isdigit() or ("A" <= c <= "Z") or ("a" <= c <= "z"):
                self._avanzar()
            else:
                break
        texto = self.fuente[inicio:self.i]
        if len(texto) > 32:
            raise ErrorZW("identificador de mas de 32 caracteres", ini_linea, ini_col)
        clase = "KW" if texto in RESERVADAS else "ID"
        self.tokens.append(Token(clase, texto, ini_linea, ini_col))

    def _cadena(self) -> None:
        ini_linea, ini_col = self.linea, self.columna
        self._avanzar()
        partes: list[str] = []
        escapes = {'"': '"', "\\": "\\", "n": "\n", "t": "\t"}
        while self.i < len(self.fuente):
            c = self.fuente[self.i]
            if c == '"':
                self._avanzar()
                self.tokens.append(Token("STR", "".join(partes), ini_linea, ini_col))
                return
            if c == "\n":
                raise ErrorZW("cadena sin cerrar", ini_linea, ini_col)
            if c == "\\":
                self._avanzar()
                if self.i >= len(self.fuente) or self.fuente[self.i] not in escapes:
                    raise self._error("secuencia de escape no valida")
                partes.append(escapes[self.fuente[self.i]])
                self._avanzar()
                continue
            partes.append(c)
            self._avanzar()
        raise ErrorZW("cadena sin cerrar", ini_linea, ini_col)


# --------------------------------------------------------------------------- #
# 3. Parser (descenso recursivo, LL(2) en sentencias)
# --------------------------------------------------------------------------- #


@dataclass
class Nodo:
    clase: str
    linea: int
    args: tuple = ()


class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.i = 0

    # -- utilidades -------------------------------------------------------- #
    def _t(self, k: int = 0) -> Token:
        return self.tokens[min(self.i + k, len(self.tokens) - 1)]

    def _avanzar(self) -> Token:
        t = self.tokens[self.i]
        if t.clase != "EOF":
            self.i += 1
        return t

    def _esperar(self, clase: str, valor: Any = None) -> Token:
        t = self._t()
        if t.clase != clase or (valor is not None and t.valor != valor):
            esperado = valor if valor is not None else clase
            raise ErrorZW(f"se esperaba {esperado!r} y se encontro {t.valor!r}",
                          t.linea, t.columna)
        return self._avanzar()

    def _es(self, clase: str, valor: Any = None) -> bool:
        t = self._t()
        return t.clase == clase and (valor is None or t.valor == valor)

    # -- programa ---------------------------------------------------------- #
    def programa(self) -> list[Nodo]:
        sentencias: list[Nodo] = []
        while not self._es("EOF"):
            sentencias.append(self.sentencia())
        return sentencias

    def sentencia(self) -> Nodo:
        t = self._t()

        if t.clase == "KW" and t.valor == "constante":
            return self.declaracion(constante=True)
        if t.clase == "KW" and t.valor in TIPOS:
            return self.declaracion(constante=False)
        if t.clase == "KW" and t.valor == "si":
            return self.condicional()
        if t.clase == "KW" and t.valor == "mientras":
            return self.mientras()
        if t.clase == "KW" and t.valor == "repetir":
            return self.repetir()
        if t.clase == "KW" and t.valor == "salir":
            self._avanzar()
            self._esperar("PUNT", ";")
            return Nodo("break", t.linea)
        if t.clase == "KW" and t.valor == "terminar_mision":
            self._avanzar()
            self._esperar("PUNT", ";")
            return Nodo("end", t.linea)

        if t.clase == "KW" and t.valor in FIRMAS:
            nombre = self._avanzar()
            args = self.argumentos()
            self._esperar("PUNT", ";")
            llamada = Nodo("call", nombre.linea, (nombre.valor, args))
            return Nodo("expr", nombre.linea, (llamada,))

        if t.clase == "ID":
            nombre = self._avanzar()
            if self._es("PUNT", "("):
                args = self.argumentos()
                self._esperar("PUNT", ";")
                llamada = Nodo("call", nombre.linea, (nombre.valor, args))
                return Nodo("expr", nombre.linea, (llamada,))

            destino = Nodo("var", nombre.linea, (nombre.valor,))
            while self._es("PUNT", "."):
                self._avanzar()
                attr = self._esperar("ID")
                destino = Nodo("attr", attr.linea, (destino, attr.valor))
            self._esperar("OP", "=")
            valor = self.expresion()
            self._esperar("PUNT", ";")
            return Nodo("assign", nombre.linea, (destino, valor))

        raise ErrorZW(f"sentencia no valida: {t.valor!r}", t.linea, t.columna)

    def declaracion(self, constante: bool) -> Nodo:
        if constante:
            self._esperar("KW", "constante")
        tipo = self._esperar("KW")
        if tipo.valor not in TIPOS:
            raise ErrorZW(f"tipo desconocido: {tipo.valor!r}", tipo.linea, tipo.columna)
        nombre = self._esperar("ID")
        init = None
        if self._es("OP", "="):
            self._avanzar()
            init = self.expresion()
        self._esperar("PUNT", ";")
        return Nodo("decl", tipo.linea, (tipo.valor, nombre.valor, init, constante))

    def condicional(self) -> Nodo:
        linea = self._esperar("KW", "si").linea
        ramas: list[tuple[Nodo, list[Nodo]]] = []
        cond = self.expresion()
        self._esperar("KW", "entonces")
        ramas.append((cond, self.bloque({"sino_si", "sino", "fin_si"})))
        while self._es("KW", "sino_si"):
            self._avanzar()
            cond = self.expresion()
            self._esperar("KW", "entonces")
            ramas.append((cond, self.bloque({"sino_si", "sino", "fin_si"})))
        sino: list[Nodo] = []
        if self._es("KW", "sino"):
            self._avanzar()
            sino = self.bloque({"fin_si"})
        self._esperar("KW", "fin_si")
        return Nodo("if", linea, (ramas, sino))

    def mientras(self) -> Nodo:
        linea = self._esperar("KW", "mientras").linea
        cond = self.expresion()
        self._esperar("KW", "hacer")
        cuerpo = self.bloque({"fin_mientras"})
        self._esperar("KW", "fin_mientras")
        return Nodo("while", linea, (cond, cuerpo))

    def repetir(self) -> Nodo:
        linea = self._esperar("KW", "repetir").linea
        cuerpo = self.bloque({"hasta"})
        self._esperar("KW", "hasta")
        cond = self.expresion()
        self._esperar("PUNT", ";")
        return Nodo("repeat", linea, (cuerpo, cond))

    def bloque(self, terminadores: set[str]) -> list[Nodo]:
        sentencias: list[Nodo] = []
        while True:
            t = self._t()
            if t.clase == "EOF":
                raise ErrorZW("bloque sin cerrar", t.linea, t.columna)
            if t.clase == "KW" and t.valor in terminadores:
                return sentencias
            sentencias.append(self.sentencia())

    # -- expresiones ------------------------------------------------------- #
    def expresion(self) -> Nodo:
        return self.op_o()

    def op_o(self) -> Nodo:
        nodo = self.op_y()
        while self._es("OP", "||"):
            op = self._avanzar()
            nodo = Nodo("bin", op.linea, ("o", nodo, self.op_y()))
        return nodo

    def op_y(self) -> Nodo:
        nodo = self.negacion()
        while self._es("OP", "&&"):
            op = self._avanzar()
            nodo = Nodo("bin", op.linea, ("y", nodo, self.negacion()))
        return nodo

    def negacion(self) -> Nodo:
        if self._es("KW", "no"):
            op = self._avanzar()
            return Nodo("un", op.linea, ("no", self.negacion()))
        return self.comparacion()

    def comparacion(self) -> Nodo:
        nodo = self.aritmetica()
        if self._t().clase == "OP" and self._t().valor in ("==", "!=", "<", "<=", ">", ">="):
            op = self._avanzar()
            return Nodo("bin", op.linea, (op.valor, nodo, self.aritmetica()))
        return nodo

    def aritmetica(self) -> Nodo:
        nodo = self.termino()
        while self._t().clase == "OP" and self._t().valor in ("+", "-"):
            op = self._avanzar()
            nodo = Nodo("bin", op.linea, (op.valor, nodo, self.termino()))
        return nodo

    def termino(self) -> Nodo:
        nodo = self.factor()
        while self._t().clase == "OP" and self._t().valor in ("*", "/"):
            op = self._avanzar()
            nodo = Nodo("bin", op.linea, (op.valor, nodo, self.factor()))
        return nodo

    def factor(self) -> Nodo:
        t = self._t()

        if t.clase == "INT":
            self._avanzar()
            return Nodo("int", t.linea, (t.valor,))
        if t.clase == "DEC":
            self._avanzar()
            return Nodo("dec", t.linea, (t.valor, None))
        if t.clase == "MAG":
            self._avanzar()
            return Nodo("dec", t.linea, (t.valor, t.dimension))
        if t.clase == "STR":
            self._avanzar()
            return Nodo("str", t.linea, (t.valor,))
        if t.clase == "KW" and t.valor in ("verdadero", "falso"):
            self._avanzar()
            return Nodo("bool", t.linea, (t.valor == "verdadero",))
        if t.clase == "KW" and t.valor == "waypoint":
            self._avanzar()
            self._esperar("PUNT", "(")
            x = self.expresion()
            self._esperar("PUNT", ",")
            y = self.expresion()
            self._esperar("PUNT", ",")
            z = self.expresion()
            self._esperar("PUNT", ")")
            return Nodo("waypoint", t.linea, (x, y, z))
        if t.clase == "PUNT" and t.valor == "(":
            self._avanzar()
            nodo = self.expresion()
            self._esperar("PUNT", ")")
            return nodo

        if t.clase == "KW" and t.valor in FIRMAS:
            nombre = self._avanzar()
            nodo = Nodo("call", nombre.linea, (nombre.valor, self.argumentos()))
            while self._es("PUNT", "."):
                self._avanzar()
                attr = self._esperar("ID")
                nodo = Nodo("attr", attr.linea, (nodo, attr.valor))
            return nodo

        if t.clase == "ID":
            nombre = self._avanzar()
            if self._es("PUNT", "("):
                nodo = Nodo("call", nombre.linea, (nombre.valor, self.argumentos()))
            else:
                nodo = Nodo("var", nombre.linea, (nombre.valor,))
            while self._es("PUNT", "."):
                self._avanzar()
                attr = self._esperar("ID")
                nodo = Nodo("attr", attr.linea, (nodo, attr.valor))
            return nodo

        raise ErrorZW(f"expresion no valida: {t.valor!r}", t.linea, t.columna)

    def argumentos(self) -> list[Nodo]:
        self._esperar("PUNT", "(")
        args: list[Nodo] = []
        if not self._es("PUNT", ")"):
            args.append(self.expresion())
            while self._es("PUNT", ","):
                self._avanzar()
                args.append(self.expresion())
        self._esperar("PUNT", ")")
        return args


# --------------------------------------------------------------------------- #
# 4. Verificador semantico
# --------------------------------------------------------------------------- #


@dataclass
class Variable:
    tipo: str
    dimension: str | None
    constante: bool


class Verificador:
    def __init__(self, programa: list[Nodo]):
        self.programa = programa
        self.ambitos: list[dict[str, Variable]] = [{}]
        self.ciclos = 0

    def verificar(self) -> None:
        if not self.programa:
            raise ErrorZW("el programa esta vacio")
        for s in self.programa:
            self.sentencia(s)
        if self.programa[-1].clase != "end":
            raise ErrorZW("el programa debe cerrar con 'terminar_mision;' como ultima sentencia")

    def _declarar(self, nombre: str, var: Variable, linea: int) -> None:
        if nombre in self.ambitos[-1]:
            raise ErrorZW(f"variable redeclarada en el mismo ambito: {nombre}", linea)
        self.ambitos[-1][nombre] = var

    def _buscar(self, nombre: str, linea: int) -> Variable:
        for ambito in reversed(self.ambitos):
            if nombre in ambito:
                return ambito[nombre]
        raise ErrorZW(f"variable no declarada: {nombre}", linea)

    def sentencia(self, n: Nodo) -> None:
        if n.clase == "decl":
            tipo, nombre, init, constante = n.args
            if init is not None:
                t, d = self.expresion(init)
                self._compatible(tipo, d, t, d, n.linea)
            else:
                d = None
            self._declarar(nombre, Variable(tipo, d, constante), n.linea)
            return

        if n.clase == "assign":
            destino, expr = n.args
            t, d = self.expresion(expr)
            if destino.clase == "var":
                nombre = destino.args[0]
                var = self._buscar(nombre, n.linea)
                if var.constante:
                    raise ErrorZW(f"no se puede reasignar la constante {nombre}", n.linea)
                self._compatible(var.tipo, var.dimension, t, d, n.linea)
                if var.dimension is None:
                    var.dimension = d
            else:
                self._destino(destino, n.linea)
                if t not in ("decimal", "entero"):
                    raise ErrorZW("solo se admiten numeros en los miembros de un waypoint", n.linea)
            return

        if n.clase == "if":
            ramas, sino = n.args
            for cond, cuerpo in ramas:
                tc, _ = self.expresion(cond)
                if tc != "booleano":
                    raise ErrorZW("la condicion de 'si' debe ser booleana", n.linea)
                self.ambitos.append({})
                for s in cuerpo:
                    self.sentencia(s)
                self.ambitos.pop()
            self.ambitos.append({})
            for s in sino:
                self.sentencia(s)
            self.ambitos.pop()
            return

        if n.clase == "while":
            cond, cuerpo = n.args
            tc, _ = self.expresion(cond)
            if tc != "booleano":
                raise ErrorZW("la condicion de 'mientras' debe ser booleana", n.linea)
            self.ciclos += 1
            self.ambitos.append({})
            for s in cuerpo:
                self.sentencia(s)
            self.ambitos.pop()
            self.ciclos -= 1
            return

        if n.clase == "repeat":
            cuerpo, cond = n.args
            self.ciclos += 1
            self.ambitos.append({})
            for s in cuerpo:
                self.sentencia(s)
            self.ambitos.pop()
            self.ciclos -= 1
            tc, _ = self.expresion(cond)
            if tc != "booleano":
                raise ErrorZW("la condicion de 'hasta' debe ser booleana", n.linea)
            return

        if n.clase == "break":
            if self.ciclos == 0:
                raise ErrorZW("'salir' solo puede usarse dentro de un bucle", n.linea)
            return

        if n.clase == "expr":
            (llamada,) = n.args
            self._llamada(llamada, permitir_vacio=True)
            return

        if n.clase == "end":
            return

        raise ErrorZW(f"sentencia desconocida: {n.clase}", n.linea)

    def _llamada(self, n: Nodo, permitir_vacio: bool) -> tuple[str, str | None] | None:
        nombre, args = n.args
        if nombre not in FIRMAS:
            raise ErrorZW(f"funcion no declarada: {nombre}", n.linea)
        params, retorno = FIRMAS[nombre]
        if len(args) != len(params):
            raise ErrorZW(f"{nombre} espera {len(params)} argumento(s) y recibio {len(args)}", n.linea)
        for e, (pt, pd) in zip(args, params):
            t, d = self.expresion(e)
            if pt == "decimal":
                if t not in ("decimal", "entero"):
                    raise ErrorZW(f"{nombre} espera un numero y recibio {t}", n.linea)
                if pd is not None and d != pd:
                    raise ErrorZW(f"{nombre} espera una magnitud en {pd} y recibio {d or 'sin unidad'}", n.linea)
            elif t != pt:
                raise ErrorZW(f"{nombre} espera {pt} y recibio {t}", n.linea)
        if retorno is None:
            if not permitir_vacio:
                raise ErrorZW(f"{nombre} no devuelve valor y no puede usarse en una expresion", n.linea)
            return None
        return retorno

    def _destino(self, n: Nodo, linea: int) -> None:
        if n.clase == "var":
            var = self._buscar(n.args[0], linea)
            if var.tipo != "waypoint":
                raise ErrorZW("solo un waypoint tiene miembros x, y, z", linea)
            return
        if n.clase == "attr":
            base, _ = n.args
            self._destino(base, linea)
            return
        raise ErrorZW("destino de asignacion no valido", linea)

    def _compatible(self, dest_tipo: str, dest_dim: str | None,
                    src_tipo: str, src_dim: str | None, linea: int) -> None:
        if dest_tipo == "decimal":
            if src_tipo not in ("decimal", "entero"):
                raise ErrorZW(f"no se puede asignar {src_tipo} a decimal", linea)
        elif dest_tipo != src_tipo:
            raise ErrorZW(f"no se puede asignar {src_tipo} a {dest_tipo}", linea)

        if src_tipo == "entero":
            src_dim = None
        if dest_dim is not None and src_dim is not None and dest_dim != src_dim:
            raise ErrorZW(f"dimension incompatible: se esperaba {dest_dim} y llego {src_dim}", linea)
        if dest_dim is not None and src_dim is None:
            raise ErrorZW(f"se esperaba una magnitud en {dest_dim} y llego un numero sin unidad", linea)

    def expresion(self, n: Nodo) -> tuple[str, str | None]:
        if n.clase == "int":
            return ("entero", None)
        if n.clase == "dec":
            return ("decimal", n.args[1])
        if n.clase == "str":
            return ("cadena", None)
        if n.clase == "bool":
            return ("booleano", None)
        if n.clase == "var":
            var = self._buscar(n.args[0], n.linea)
            return (var.tipo, var.dimension)
        if n.clase == "attr":
            base, atributo = n.args
            tb, _ = self.expresion(base)
            if tb != "waypoint":
                raise ErrorZW("solo un waypoint tiene miembros x, y, z", n.linea)
            if atributo not in ("x", "y", "z"):
                raise ErrorZW(f"miembro desconocido de waypoint: {atributo}", n.linea)
            return ("decimal", "m")
        if n.clase == "waypoint":
            for e in n.args:
                t, d = self.expresion(e)
                if t not in ("decimal", "entero"):
                    raise ErrorZW("las coordenadas de un waypoint deben ser numericas", n.linea)
                if d not in (None, "m"):
                    raise ErrorZW(f"coordenada con dimension no valida: {d}", n.linea)
            return ("waypoint", None)
        if n.clase == "call":
            return self._llamada(n, permitir_vacio=False)
        if n.clase == "un":
            op, e = n.args
            t, _ = self.expresion(e)
            if t != "booleano":
                raise ErrorZW("'no' solo se aplica a expresiones booleanas", n.linea)
            return ("booleano", None)
        if n.clase == "bin":
            op, a, b = n.args
            ta, da = self.expresion(a)
            tb, db = self.expresion(b)
            if op in ("y", "o"):
                if ta != "booleano" or tb != "booleano":
                    raise ErrorZW(f"'{op}' solo opera sobre booleanos", n.linea)
                return ("booleano", None)
            if op in ("+", "-"):
                if ta not in ("decimal", "entero") or tb not in ("decimal", "entero"):
                    raise ErrorZW(f"'{op}' solo opera sobre numeros", n.linea)
                if da is not None and db is not None and da != db:
                    raise ErrorZW(f"dimensiones incompatibles en '{op}': {da} y {db}", n.linea)
                dim = da or db
                tipo = "decimal" if ("decimal" in (ta, tb) or dim) else "entero"
                return (tipo, dim)
            if op in ("*", "/"):
                if ta not in ("decimal", "entero") or tb not in ("decimal", "entero"):
                    raise ErrorZW(f"'{op}' solo opera sobre numeros", n.linea)
                if op == "*" and da is not None and db is not None:
                    raise ErrorZW("no se multiplican dos magnitudes con unidad", n.linea)
                if op == "/" and db is not None:
                    raise ErrorZW("no se divide entre una magnitud con unidad", n.linea)
                dim = da or db if op == "*" else da
                tipo = "decimal" if (dim or op == "/" or "decimal" in (ta, tb)) else "entero"
                return (tipo, dim)
            if op in ("==", "!="):
                if ta != tb and not ({ta, tb} <= {"entero", "decimal"}):
                    raise ErrorZW(f"comparacion entre tipos distintos: {ta} y {tb}", n.linea)
                if ta in ("decimal", "entero") and tb in ("decimal", "entero"):
                    if da is not None and db is not None and da != db:
                        raise ErrorZW(f"dimensiones incompatibles: {da} y {db}", n.linea)
                return ("booleano", None)
            if op in ("<", "<=", ">", ">="):
                if ta not in ("decimal", "entero") or tb not in ("decimal", "entero"):
                    raise ErrorZW(f"'{op}' solo compara numeros", n.linea)
                if da is not None and db is not None and da != db:
                    raise ErrorZW(f"dimensiones incompatibles: {da} y {db}", n.linea)
                return ("booleano", None)
        raise ErrorZW(f"expresion desconocida: {n.clase}", n.linea)


# --------------------------------------------------------------------------- #
# 5. Simulador del dron
# --------------------------------------------------------------------------- #


@dataclass
class Waypoint:
    x: float
    y: float
    z: float


class BreakLoop(Exception):
    pass


class EndMission(Exception):
    pass


PERFILES: dict[str, dict[str, Any]] = {
    "A": {
        "bateria": 45.0,
        "consumo_lectura": 3.0,
        "consumo_movimiento": 0.8,
        "obstaculos": [8.0, 6.0, 4.2, 3.1, 4.6, 7.2, 6.5, 5.0, 4.0, 6.0,
                       7.0, 5.2, 4.4, 3.8, 6.1, 7.0, 5.5, 4.9, 6.3, 7.1,
                       5.0, 4.2, 6.0, 7.0],
    },
    "B": {
        "bateria": 68.0,
        "consumo_lectura": 0.0,
        "consumo_movimiento": 8.0,
        "obstaculos": [4.5, 1.2, 3.4, 4.0, 4.0, 4.0, 4.0, 4.0],
    },
}


class Dron:
    def __init__(self, perfil: str):
        cfg = PERFILES[perfil]
        self.perfil = perfil
        self.bateria = float(cfg["bateria"])
        self.consumo_lectura = float(cfg["consumo_lectura"])
        self.consumo_movimiento = float(cfg["consumo_movimiento"])
        self.obstaculos = list(cfg["obstaculos"])
        self.lectura_obstaculo = 0
        self.altitud = 0.0
        self.pos = [0.0, 0.0, 0.0]
        self.velocidad = 0.0
        self.temperatura = 31.5
        self.armado = False
        self.carga = True
        self.modo = "APAGADO"
        self.tiempo = 0.0
        self.log: list[str] = []
        self.eventos = 0

    # -- utilidades -------------------------------------------------------- #
    def _anotar(self, texto: str) -> None:
        self.log.append(f"[{self.tiempo:6.1f} s] {texto}")

    def _consumir(self, cantidad: float) -> None:
        self.bateria = max(0.0, self.bateria - cantidad)

    def _siguiente_obstaculo(self) -> float:
        if self.lectura_obstaculo < len(self.obstaculos):
            valor = self.obstaculos[self.lectura_obstaculo]
        else:
            valor = self.obstaculos[-1]
        self.lectura_obstaculo += 1
        return valor

    def registrar(self, mensaje: str) -> None:
        self.tiempo += 0.1
        self.eventos += 1
        self._anotar(f'registrar("{mensaje}")')

    def armar_motores(self) -> bool:
        self.tiempo += 0.2
        if self.altitud != 0.0 or self.armado:
            self._anotar("armar_motores() -> falso (estado incompatible)")
            return False
        if self.bateria < 5.0:
            self._anotar("armar_motores() -> falso (bateria insuficiente)")
            return False
        self.armado = True
        self.modo = "ARMADO"
        self._anotar("armar_motores() -> verdadero")
        return True

    def despegar(self, altitud: float) -> bool:
        self.tiempo += 1.5
        if not self.armado or not (1.0 <= altitud <= 120.0):
            self._anotar(f"despegar({altitud:.1f} m) -> falso (precondicion)")
            return False
        self.altitud = altitud
        self.pos[2] = altitud
        self.velocidad = 0.0
        self.modo = "VUELO"
        self._consumir(1.0)
        self._anotar(f"despegar({altitud:.1f} m) -> verdadero")
        return True

    def aterrizar_seguro(self) -> bool:
        self.tiempo += 3.0
        if self.altitud == 0.0 and not self.armado:
            self._anotar("aterrizar_seguro() -> verdadero (ya en tierra)")
            return True
        self.altitud = 0.0
        self.pos[2] = 0.0
        self.velocidad = 0.0
        self.armado = False
        self.modo = "APAGADO"
        self._anotar("aterrizar_seguro() -> verdadero")
        return True

    def mover_a(self, x: float, y: float, z: float) -> bool:
        self.tiempo += 1.5
        if not self.armado or self.altitud <= 0.0 or not (1.0 <= z <= 120.0):
            self._anotar(f"mover_a({x:.1f}, {y:.1f}, {z:.1f}) -> falso (precondicion)")
            return False
        self.pos = [x, y, z]
        self.altitud = z
        self.velocidad = 0.0
        self._consumir(self.consumo_movimiento)
        self._anotar(f"mover_a({x:.1f} m, {y:.1f} m, {z:.1f} m) -> verdadero")
        return True

    def leer_altitud(self) -> float:
        self.tiempo += 0.1
        self._anotar(f"leer_altitud() -> {self.altitud:.1f} m")
        return self.altitud

    def leer_bateria(self) -> float:
        self.tiempo += 0.1
        self._consumir(self.consumo_lectura)
        self._anotar(f"leer_bateria() -> {self.bateria:.1f} %")
        return self.bateria

    def distancia_obstaculo(self) -> float:
        self.tiempo += 0.1
        valor = self._siguiente_obstaculo()
        self._anotar(f"distancia_obstaculo() -> {valor:.1f} m")
        return valor

    def activar_retorno_base(self) -> bool:
        self.tiempo += 4.0
        if not self.armado:
            self._anotar("activar_retorno_base() -> falso (motores desarmados)")
            return False
        self.pos = [0.0, 0.0, 5.0]
        self.altitud = 5.0
        self.velocidad = 0.0
        self.modo = "RTL"
        self._consumir(2.0)
        self._anotar("activar_retorno_base() -> verdadero")
        return True

    def liberar_carga(self) -> bool:
        self.tiempo += 0.8
        if not self.armado or self.altitud <= 0.0 or not self.carga:
            self._anotar("liberar_carga() -> falso (precondicion)")
            return False
        self.carga = False
        self._anotar("liberar_carga() -> verdadero")
        return True

    def leer_posicion(self) -> Waypoint:
        self.tiempo += 0.1
        self._anotar(f"leer_posicion() -> ({self.pos[0]:.1f}, {self.pos[1]:.1f}, {self.pos[2]:.1f}) m")
        return Waypoint(*self.pos)

    def leer_velocidad(self) -> float:
        self.tiempo += 0.1
        self._anotar(f"leer_velocidad() -> {self.velocidad:.1f} m/s")
        return self.velocidad

    def leer_voltaje(self) -> float:
        self.tiempo += 0.1
        voltaje = 10.5 + 2.1 * (self.bateria / 100.0)
        self._anotar(f"leer_voltaje() -> {voltaje:.2f} V")
        return voltaje

    def leer_temperatura(self) -> float:
        self.tiempo += 0.1
        self._anotar(f"leer_temperatura() -> {self.temperatura:.1f} C")
        return self.temperatura

    def terminar(self) -> None:
        self.tiempo += 0.5
        if self.armado:
            self._anotar("terminar_mision: cierre seguro forzado")
            self.activar_retorno_base()
            self.aterrizar_seguro()
        self.modo = "CERRADA"
        self._anotar("terminar_mision -> mision cerrada")


class Interprete:
    def __init__(self, programa: list[Nodo], dron: Dron):
        self.programa = programa
        self.dron = dron
        self.ambitos: list[dict[str, Any]] = [{}]

    # -- ambitos ----------------------------------------------------------- #
    def _guardar(self, nombre: str, valor: Any) -> None:
        self.ambitos[-1][nombre] = valor

    def _leer(self, nombre: str, linea: int) -> Any:
        for ambito in reversed(self.ambitos):
            if nombre in ambito:
                return ambito[nombre]
        raise ErrorZW(f"variable no declarada: {nombre}", linea)

    def _asignar(self, nombre: str, valor: Any, linea: int) -> None:
        for ambito in reversed(self.ambitos):
            if nombre in ambito:
                ambito[nombre] = valor
                return
        raise ErrorZW(f"variable no declarada: {nombre}", linea)

    # -- ejecucion --------------------------------------------------------- #
    def ejecutar(self) -> None:
        try:
            for s in self.programa:
                self.sentencia(s)
        except EndMission:
            pass

    def sentencia(self, n: Nodo) -> None:
        if n.clase == "decl":
            tipo, nombre, init, _ = n.args
            if init is not None:
                valor = self.expresion(init)
            else:
                valor = {"entero": 0, "decimal": 0.0, "booleano": False,
                         "cadena": "", "waypoint": Waypoint(0.0, 0.0, 0.0)}[tipo]
            self._guardar(nombre, valor)
            return
        if n.clase == "assign":
            destino, expr = n.args
            valor = self.expresion(expr)
            self._escribir(destino, valor)
            return
        if n.clase == "if":
            ramas, sino = n.args
            for cond, cuerpo in ramas:
                if self.expresion(cond):
                    self.ambitos.append({})
                    try:
                        for s in cuerpo:
                            self.sentencia(s)
                    finally:
                        self.ambitos.pop()
                    return
            self.ambitos.append({})
            try:
                for s in sino:
                    self.sentencia(s)
            finally:
                self.ambitos.pop()
            return
        if n.clase == "while":
            cond, cuerpo = n.args
            while self.expresion(cond):
                self.ambitos.append({})
                try:
                    for s in cuerpo:
                        self.sentencia(s)
                except BreakLoop:
                    return
                finally:
                    self.ambitos.pop()
            return
        if n.clase == "repeat":
            cuerpo, cond = n.args
            while True:
                self.ambitos.append({})
                try:
                    for s in cuerpo:
                        self.sentencia(s)
                except BreakLoop:
                    return
                finally:
                    self.ambitos.pop()
                if self.expresion(cond):
                    return
        if n.clase == "break":
            raise BreakLoop
        if n.clase == "expr":
            (llamada,) = n.args
            self.expresion(llamada)
            return
        if n.clase == "end":
            self.dron.terminar()
            raise EndMission

    def _escribir(self, destino: Nodo, valor: Any) -> None:
        if destino.clase == "var":
            self._asignar(destino.args[0], valor, destino.linea)
            return
        base, atributo = destino.args
        actual = self._leer(base.args[0], base.linea) if base.clase == "var" else self.expresion(base)
        if not isinstance(actual, Waypoint):
            raise ErrorZW("solo un waypoint tiene miembros x, y, z", destino.linea)
        if atributo == "x":
            actual.x = float(valor)
        elif atributo == "y":
            actual.y = float(valor)
        elif atributo == "z":
            actual.z = float(valor)
        else:
            raise ErrorZW(f"miembro desconocido: {atributo}", destino.linea)

    def expresion(self, n: Nodo) -> Any:
        if n.clase == "int":
            return n.args[0]
        if n.clase == "dec":
            return float(n.args[0])
        if n.clase == "str":
            return n.args[0]
        if n.clase == "bool":
            return n.args[0]
        if n.clase == "var":
            return self._leer(n.args[0], n.linea)
        if n.clase == "attr":
            base, atributo = n.args
            wp = self.expresion(base)
            if not isinstance(wp, Waypoint):
                raise ErrorZW("solo un waypoint tiene miembros x, y, z", n.linea)
            return getattr(wp, atributo)
        if n.clase == "waypoint":
            x, y, z = (self.expresion(e) for e in n.args)
            return Waypoint(float(x), float(y), float(z))
        if n.clase == "call":
            nombre, args = n.args
            valores = [self.expresion(a) for a in args]
            return getattr(self.dron, nombre)(*valores)
        if n.clase == "un":
            _, e = n.args
            return not self.expresion(e)
        if n.clase == "bin":
            op, a, b = n.args
            va = self.expresion(a)
            vb = self.expresion(b)
            if op == "y":
                return bool(va) and bool(vb)
            if op == "o":
                return bool(va) or bool(vb)
            if op == "+":
                return va + vb
            if op == "-":
                return va - vb
            if op == "*":
                return va * vb
            if op == "/":
                return va / vb
            if op == "==":
                return va == vb
            if op == "!=":
                return va != vb
            if op == "<":
                return va < vb
            if op == "<=":
                return va <= vb
            if op == ">":
                return va > vb
            if op == ">=":
                return va >= vb
        raise ErrorZW(f"expresion desconocida: {n.clase}", n.linea)


# --------------------------------------------------------------------------- #
# 6. Interfaz de linea de comandos
# --------------------------------------------------------------------------- #


def contar(programa: list[Nodo], clase: str) -> int:
    total = 0
    for n in programa:
        if n.clase == clase:
            total += 1
        for arg in n.args:
            if isinstance(arg, Nodo):
                total += contar([arg], clase)
            elif isinstance(arg, list):
                for e in arg:
                    if isinstance(e, Nodo):
                        total += contar([e], clase)
                    elif isinstance(e, tuple):
                        total += sum(contar([x], clase) for x in e if isinstance(x, Nodo))
    return total


def procesar(ruta: Path, perfil: str | None, solo_check: bool, mostrar_tokens: bool) -> bool:
    try:
        fuente = ruta.read_text(encoding="utf-8")
        tokens = Lexer(fuente).analizar()
        programa = Parser(tokens).programa()
        Verificador(programa).verificar()
    except ErrorZW as e:
        print(f"[error] {ruta.name}: {e}")
        return False

    print(f"=== ZW-FLIGHT === {ruta.name}")
    print(f"[lexico]     {len(tokens) - 1} tokens, 0 errores")
    print(f"[sintaxis]   {len(programa)} sentencias de primer nivel, 0 errores")
    print(f"[semantica]  {contar(programa, 'decl')} declaraciones, 0 errores")

    if mostrar_tokens:
        for t in tokens[:-1]:
            extra = f" ({t.dimension})" if t.dimension else ""
            print(f"  {t.linea:>3}:{t.columna:<3} {t.clase:<5} {t.valor!r}{extra}")

    if solo_check:
        print("[veredicto]  OK (solo analisis)")
        print()
        return True

    if perfil is None:
        perfil = "B" if "escenario_b" in ruta.name.lower() else "A"
    if perfil not in PERFILES:
        print(f"[error] perfil desconocido: {perfil}")
        return False

    dron = Dron(perfil)
    print(f"[perfil]     entorno sintetico {perfil}")
    print("-" * 72)
    Interprete(programa, dron).ejecutar()
    for linea in dron.log:
        print(linea)

    print("-" * 72)
    checksum = zlib.crc32("\n".join(dron.log).encode("utf-8")) & 0xFFFFFFFF
    seguro = dron.altitud == 0.0 and not dron.armado
    print(f"bateria final : {dron.bateria:5.1f} %")
    print(f"altitud final : {dron.altitud:5.1f} m")
    print(f"posicion      : ({dron.pos[0]:.1f}, {dron.pos[1]:.1f}, {dron.pos[2]:.1f}) m")
    print(f"motores       : {'armados' if dron.armado else 'desarmados'}")
    print(f"carga         : {'a bordo' if dron.carga else 'liberada'}")
    print(f"eventos       : {dron.eventos}")
    print(f"checksum      : {checksum:#010x}")
    print(f"veredicto     : {'OK' if seguro else 'FALLO'} (cierre seguro: {'si' if seguro else 'no'})")
    print()
    return seguro


def main(argv: list[str]) -> int:
    args = [a for a in argv[1:] if not a.startswith("--")]
    opciones = {a for a in argv[1:] if a.startswith("--")}
    perfil = None
    for a in list(opciones):
        if a.startswith("--perfil="):
            perfil = a.split("=", 1)[1].upper()
            opciones.discard(a)

    if not args:
        print(__doc__)
        return 2

    ok = True
    for nombre in args:
        ok = procesar(Path(nombre), perfil, "--check" in opciones, "--tokens" in opciones) and ok
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
