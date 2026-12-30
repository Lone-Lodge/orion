struct B{x:f64,y:f64,z:f64,vx:f64,vy:f64,vz:f64,m:f64}
fn energy(b:&Vec<B>)->f64{let mut e=0.0;for i in 0..b.len(){e+=0.5*b[i].m*(b[i].vx*b[i].vx+b[i].vy*b[i].vy+b[i].vz*b[i].vz);for j in i+1..b.len(){let (dx,dy,dz)=(b[i].x-b[j].x,b[i].y-b[j].y,b[i].z-b[j].z);e-=b[i].m*b[j].m/(dx*dx+dy*dy+dz*dz).sqrt();}}e}
fn step(b:&mut Vec<B>,dt:f64){for i in 0..b.len(){for j in i+1..b.len(){let (dx,dy,dz)=(b[i].x-b[j].x,b[i].y-b[j].y,b[i].z-b[j].z);let d2=dx*dx+dy*dy+dz*dz;let mag=dt/(d2*d2.sqrt());let mi=b[i].m*mag;let mj=b[j].m*mag;b[i].vx-=dx*mj;b[i].vy-=dy*mj;b[i].vz-=dz*mj;b[j].vx+=dx*mi;b[j].vy+=dy*mi;b[j].vz+=dz*mi;}}
for p in b.iter_mut(){p.x+=dt*p.vx;p.y+=dt*p.vy;p.z+=dt*p.vz;}}
fn main(){let mk=|a:[f64;7]|B{x:a[0],y:a[1],z:a[2],vx:a[3],vy:a[4],vz:a[5],m:a[6]};
let mut b=vec![mk([0.0,0.0,0.0,0.0,0.0,0.0,39.47]),mk([4.84,-1.16,-0.10,0.60,2.81,-0.02,0.037]),mk([8.34,4.12,-0.4,-1.01,1.82,0.008,0.011]),mk([12.89,-15.11,-0.22,1.08,0.86,-0.01,0.0017]),mk([15.37,-25.9,0.179,0.979,0.594,-0.034,0.002])];
for _ in 0..3000000{step(&mut b,0.01);}println!("{}",(energy(&b)*1e6).round());}
