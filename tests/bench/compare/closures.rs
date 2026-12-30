#[derive(Clone)]enum S{C(f64),B(f64,f64),D}
fn area(s:&S)->f64{match s{S::C(r)=>3.14159*r*r,S::B(w,h)=>w*h,S::D=>0.0}}
fn main(){let sh:Vec<S>=(0..1000000i64).map(|i|if i%3==0{S::C((i%10) as f64+0.5)}else if i%3==1{S::B((i%7) as f64+0.5,2.0)}else{S::D}).collect();let mut t=0.0;
for _ in 0..20{let big:Vec<S>=sh.iter().filter(|s|area(s)>10.0).cloned().collect();let ar:Vec<f64>=big.iter().map(|s|area(s)*2.0).collect();t+=ar.iter().fold(0.0,|a,b|a+b);}println!("{}",t.round());}
