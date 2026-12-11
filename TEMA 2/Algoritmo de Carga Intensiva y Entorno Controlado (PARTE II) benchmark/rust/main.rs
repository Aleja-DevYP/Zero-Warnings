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
