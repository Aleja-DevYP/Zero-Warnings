#!/usr/bin/env node
// Actividad II - carga intensiva de referencia (JavaScript / Node.js).
//
// Entorno complementario. El enunciado pide R, Python, Rust y Mojo en la
// Actividad II, pero la seccion 4 (estructura del informe) menciona JavaScript
// entre los lenguajes analizados; se incluye para cubrir ambas lecturas.
//
// Mismo problema: producto de dos matrices densas de doble precision (n x n)
// con orden de lazo i-k-j sobre Float64Array (row-major).
//
// Uso:
//   node matmul.js [n] [reps]
//
// Salida (una linea por clave, formato estable para el arnes de medicion):
//   checksum <valor>
//   ms_per_iter <milisegundos>
//   n <dimension>
//   reps <repeticiones>

"use strict";

function construirA(n) {
  const m = new Float64Array(n * n);
  for (let i = 0; i < n; i++) {
    for (let j = 0; j < n; j++) {
      m[i * n + j] = ((i + j) % 7) * 0.5 + 0.25;
    }
  }
  return m;
}

function construirB(n) {
  const m = new Float64Array(n * n);
  for (let i = 0; i < n; i++) {
    for (let j = 0; j < n; j++) {
      m[i * n + j] = ((i * j) % 5) * 0.25 + 0.5;
    }
  }
  return m;
}

function multiplicar(a, b, n) {
  const c = new Float64Array(n * n);
  for (let i = 0; i < n; i++) {
    const filaC = i * n;
    const filaA = i * n;
    for (let k = 0; k < n; k++) {
      const aik = a[filaA + k];
      const filaB = k * n;
      for (let j = 0; j < n; j++) {
        c[filaC + j] += aik * b[filaB + j];
      }
    }
  }
  return c;
}

function main() {
  const n = process.argv.length > 2 ? parseInt(process.argv[2], 10) : 192;
  const reps = process.argv.length > 3 ? parseInt(process.argv[3], 10) : 1;

  const a = construirA(n);
  const b = construirB(n);

  // calentamiento: no se cronometra.
  multiplicar(a, b, n);

  const t0 = process.hrtime.bigint();
  let c = null;
  for (let r = 0; r < reps; r++) {
    c = multiplicar(a, b, n);
  }
  const t1 = process.hrtime.bigint();

  let checksum = 0.0;
  for (let i = 0; i < n * n; i++) {
    checksum += c[i];
  }

  const ms = Number(t1 - t0) / 1e6;

  console.log("checksum " + checksum.toFixed(6));
  console.log("ms_per_iter " + (ms / reps).toFixed(3));
  console.log("n " + n);
  console.log("reps " + reps);
}

main();
