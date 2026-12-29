use std::collections::HashMap;
fn main(){let mut p=vec![];for i in 0..400000i64{p.push(format!("w{}",i*7919%9973));}let w=p.join(" ");let mut t=0i64;
for _ in 0..5{let mut c:HashMap<String,i64>=HashMap::new();for x in w.split(' '){*c.entry(x.to_string()).or_insert(0)+=1;}for(k,n) in &c{t+=n*k.chars().count() as i64;}}
let mut v=0;let b=w.as_bytes();for _ in 0..20{for i in 0..b.len(){if b[i]==49{v+=1;}}}
let ch=w.replace("w1","one");println!("{} {} {}",t,v,ch.chars().count());}
