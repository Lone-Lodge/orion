use bevy_ecs::prelude::*; use std::time::Instant;
type V=[f32;3];
macro_rules! c{($($n:ident $t:ty),*)=>{$(#[derive(Component,Clone,Copy)]struct $n($t);)*}}
c!(At V,Speed V,Aim V,Worn V,Life f32,Heals f32,Burns f32,Team i64,Rare i64,Foes i64);
#[derive(EntityEvent)] struct Hurt{entity:Entity,much:f32}
#[derive(Message)] struct HurtM{to:Entity,much:f32}
const N:i64=100000; const DT:f32=1./60.;
fn ms(a:Instant)->f64{a.elapsed().as_secs_f64()*1e3}
fn fill(mut q:Commands){for i in 0..N{let mut e=q.spawn((At([(i*7919%100003)as f32/316.,0.,(i*104729%99991)as f32/316.]),Speed([(i%3-1)as f32,0.,(i%5-2)as f32]),Life(50.),Team(i%4),Aim([0.;3]),Foes(0)));if i%2==0{e.insert(Heals(1.));}if i%100==0{e.insert(Burns(1000.));}if i%1000==0{e.insert(Rare(1));}}}
fn moves(mut q:Query<(&mut At,&Speed)>){q.par_iter_mut().for_each(|(mut a,s)|{for k in 0..3{a.0[k]+=s.0[k]*DT}})}
fn moves1(mut q:Query<(&mut At,&Speed)>){for(mut a,s)in &mut q{for k in 0..3{a.0[k]+=s.0[k]*DT}}}
fn heal(mut q:Query<(&mut Life,&Heals)>){for(mut l,h)in &mut q{l.0=(l.0+h.0*DT).min(100.)}}
fn burn(mut q:Query<(&mut Burns,&mut Life)>){for(mut b,mut l)in &mut q{b.0-=DT;l.0-=DT}}
fn rarely(mut q:Query<&mut Rare>){for mut r in &mut q{r.0+=1}}
fn heavy(mut q:Query<(&mut Aim,&At,&Speed)>){q.par_iter_mut().for_each(|(mut o,a,s)|{let mut p=a.0;let v=s.0;for _ in 0..24{let c=[v[1]*p[2]-v[2]*p[1],v[2]*p[0]-v[0]*p[2],v[0]*p[1]-v[1]*p[0]];p=[p[0]*0.9+c[0],p[1]*0.9+c[1],p[2]*0.9+c[2]];let m=(p[0]*p[0]+p[1]*p[1]+p[2]*p[2]).sqrt();if m!=0.{p=[p[0]/m,p[1]/m,p[2]/m]}}o.0=p;})}
fn send(q:Query<(Entity,&Life)>,mut w:MessageWriter<HurtM>){for(e,l)in &q{w.write(HurtM{to:e,much:l.0*0.001});}}
fn hear(mut r:MessageReader<HurtM>,mut q:Query<&mut Life>){for m in r.read(){if let Ok(mut l)=q.get_mut(m.to){l.0-=m.much}}}
fn send_o(q:Query<(Entity,&Life)>,mut c:Commands){for(e,l)in &q{c.trigger(Hurt{entity:e,much:l.0*0.001});}}
fn run<M>(n:&str,k:u32,w:&mut World,s:impl IntoScheduleConfigs<bevy_ecs::system::ScheduleSystem,M>){let mut sc=Schedule::default();sc.add_systems(s);sc.run(w);let a=Instant::now();for _ in 0..k{sc.run(w);}println!("{n} {:.4}",ms(a)/k as f64);}
fn main(){bevy_tasks::ComputeTaskPool::get_or_init(||bevy_tasks::TaskPool::new());
let(mut s,mut d,mut ad)=(0.,0.,0.);for _ in 0..3{let mut w=World::new();let mut sc=Schedule::default();sc.add_systems(fill);let a=Instant::now();sc.run(&mut w);s=ms(a);let all:Vec<Entity>=w.query_filtered::<Entity,With<At>>().iter(&w).collect();
let l=all.clone();let mut sc=Schedule::default();sc.add_systems(move|mut c:Commands|{for e in &l{c.entity(*e).insert(Worn([0.;3]));}});let a=Instant::now();sc.run(&mut w);ad=ms(a);
let mut sc=Schedule::default();sc.add_systems(move|mut c:Commands|{for e in &all{c.entity(*e).despawn();}});let a=Instant::now();sc.run(&mut w);d=ms(a);}
println!("spawn {s:.2}\nadd {ad:.2}\ndestroy {d:.2}");
let mut w=World::new();w.init_resource::<Messages<HurtM>>();let mut sc=Schedule::default();sc.add_systems(fill);sc.run(&mut w);
run("move_1",300,&mut w,moves1);run("move_par",300,&mut w,moves);run("heal",300,&mut w,heal);run("burn",300,&mut w,burn);run("rarely",300,&mut w,rarely);run("heavy_par",20,&mut w,heavy);
run("events",20,&mut w,(send,hear,|mut m:ResMut<Messages<HurtM>>|m.update()).chain());
w.add_observer(|e:On<Hurt>,mut q:Query<&mut Life>|{if let Ok(mut l)=q.get_mut(e.entity){l.0-=e.much}});run("events_observed",10,&mut w,send_o);}
