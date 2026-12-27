fn main() {
    let n: usize = 20000000;
    let mut open: Vec<bool> = Vec::new();
    for _ in 0..=n { open.push(true); }
    let mut count = 0;
    for i in 2..=n {
        if open[i] {
            count += 1;
            let mut j = i * i;
            while j <= n { open[j] = false; j += i; }
        }
    }
    println!("{}", count);
}
