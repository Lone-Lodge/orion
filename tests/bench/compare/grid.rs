fn main(){let w=1000usize;let h=1000usize;let mut a:Vec<i64>=(0..w*h).map(|i|if i*7%5<2{1}else{0}).collect();
for _ in 0..50{let mut b=a.clone();for y in 1..h-1{for x in 1..w-1{let i=y*w+x;let n=a[i-w-1]+a[i-w]+a[i-w+1]+a[i-1]+a[i+1]+a[i+w-1]+a[i+w]+a[i+w+1];b[i]=if n==3||(n==2&&a[i]==1){1}else{0};}}a=b;}
println!("{}",a.iter().sum::<i64>());}
