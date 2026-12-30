struct H{name:String,hp:i64}
fn main(){let mut s:i64=42;let mut xs=vec![];for _ in 0..2000000{s=(s*1103515245+12345)%2147483648;xs.push(s);}
let mut ys=xs.clone();ys.sort();let mut hs:Vec<H>=vec![];for i in 0..500000{hs.push(H{name:format!("hero {}",xs[i]),hp:xs[i]%100000});}
let mut by:Vec<&H>=hs.iter().collect();by.sort_by(|a,b|a.hp.cmp(&b.hp));
let mut n:Vec<String>=hs.iter().map(|h|h.name.clone()).collect();n.sort();println!("{} {} {}",ys[1000],by[1000].hp,n[1000]);}
