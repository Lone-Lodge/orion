fn main() {
    let mut total: i64 = 0;
    for i in 0..10000000i64 {
        let xs = vec![i, i + 1, i + 2, i + 3];
        let name = format!("item {}", i);
        total += xs[(i % 4) as usize] + name.chars().count() as i64;
    }
    println!("{}", total);
}
