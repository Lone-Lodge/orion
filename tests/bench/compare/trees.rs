enum T{L,N(Box<T>,Box<T>)}
fn grow(d:i64)->T{if d==0{return T::L;}T::N(Box::new(grow(d-1)),Box::new(grow(d-1)))}
fn count(t:&T)->i64{match t{T::L=>1,T::N(a,b)=>1+count(a)+count(b)}}
fn main(){let mut s=0;for i in 0..60{s+=count(&grow(16+i%2));}println!("{}",s);}
