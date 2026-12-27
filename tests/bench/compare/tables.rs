use std::collections::HashMap;
fn main() {
    let mut seen: HashMap<String, i64> = HashMap::new();
    for i in 0..3000000i64 {
        *seen.entry(format!("word{}", i * 7919 % 50000)).or_insert(0) += 1;
    }
    let total: i64 = seen.iter().map(|(k, n)| n * k.len() as i64).sum();
    println!("{} {}", seen.len(), total);
}
