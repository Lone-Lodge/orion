fn times(a:&Vec<Vec<f64>>,b:&Vec<Vec<f64>>,n:usize)->Vec<Vec<f64>>{(0..n).map(|i|(0..n).map(|j|{let mut s=0.0;for k in 0..n{s+=a[i][k]*b[k][j];}s}).collect()).collect()}
fn main(){let n=400;let a:Vec<Vec<f64>>=(0..n).map(|i|(0..n).map(|j|(i*j%7) as f64/7.0).collect()).collect();let b=times(&a,&a,n);let c=times(&b,&a,n);println!("{}",(c[17][33]*1000.0).round());}
