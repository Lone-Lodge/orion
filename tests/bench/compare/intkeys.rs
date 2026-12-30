use std::collections::HashMap;
fn main(){let mut t:HashMap<i64,i64>=HashMap::new();t.insert(0,0);let mut s:i64=1;for _ in 0..3000000{s=(s*1103515245+12345)%2147483648;*t.entry(s%200000).or_insert(0)+=1;}
let mut b=0;for i in 0..200000{if let Some(&v)=t.get(&i){if v>b{b=v;}}}println!("{} {}",t.len(),b);}
