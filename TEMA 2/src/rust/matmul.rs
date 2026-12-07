// Actividad II - carga intensiva de referencia (Rust, edicion 2021).
//
// Mismo problema que en los demas entornos: producto de dos matrices densas de
// doble precision (n x n) con orden de lazo i-k-j sobre buffers planos
// (row-major), sin dependencias externas.
//
// Compilacion:
//   rustc -O -C target-cpu=native matmul.rs -o matmul
//
// Uso:
//   ./matmul [n] [reps]
//
// Salida (una linea por clave, formato estable para el arnes de medicion):
//   checksum <valor>
//   ms_per_iter <milisegundos>
//   n <dimension>
//   reps <repeticiones>

use std::env;
use std::time::Instant;

fn construir_a(n: usize) -> Vec<f64> {
    let mut m = vec![0.0f64; n * n];
    for i in 0..n {
        for j in 0..n {
            m[i * n + j] = (((i + j) % 7) as f64) * 0.5 + 0.25;
        }
    }
    m
}

fn construir_b(n: usize) -> Vec<f64> {
    let mut m = vec![0.0f64; n * n];
    for i in 0..n {
        for j in 0..n {
            m[i * n + j] = (((i * j) % 5) as f64) * 0.25 + 0.5;
        }
    }
    m
}

fn multiplicar(a: &[f64], b: &[f64], n: usize) -> Vec<f64> {
    // La matriz resultado se crea dentro de la funcion, igual que en Python, R y
    // JavaScript: la reserva y la puesta a cero forman parte de la operacion.
    let mut c = vec![0.0f64; n * n];
    for i in 0..n {
        let fila_a = &a[i * n..i * n + n];
        let fila_c = &mut c[i * n..i * n + n];
        for k in 0..n {
            let aik = fila_a[k];
            let fila_b = &b[k * n..k * n + n];
            for j in 0..n {
                fila_c[j] += aik * fila_b[j];
            }
        }
    }
    c
}

fn main() {
    let args: Vec<String> = env::args().collect();
    let n: usize = if args.len() > 1 {
        args[1].parse().expect("n debe ser un entero")
    } else {
        192
    };
    let reps: u32 = if args.len() > 2 {
        args[2].parse().expect("reps debe ser un entero")
    } else {
        1
    };

    let a = construir_a(n);
    let b = construir_b(n);

    // calentamiento: no se cronometra.
    let mut c = multiplicar(&a, &b, n);

    let t0 = Instant::now();
    for _ in 0..reps {
        c = multiplicar(&a, &b, n);
    }
    let ms = t0.elapsed().as_secs_f64() * 1000.0;

    let checksum: f64 = c.iter().sum();

    println!("checksum {:.6}", checksum);
    println!("ms_per_iter {:.3}", ms / (reps as f64));
    println!("n {}", n);
    println!("reps {}", reps);
}
