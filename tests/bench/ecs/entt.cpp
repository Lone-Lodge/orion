#include "entt.hpp"
#include <chrono>
#include <vector>
#include <algorithm>
#include <cstdio>
#include <cmath>
struct V{float x,y,z;}; struct At{V v;}; struct Speed{V v;}; struct Life{float v;}; struct Heals{float v;}; struct Team{long long v;}; struct Burns{float v;}; struct Rare{long long v;}; struct Aim{V v;}; struct Foes{long long v;}; struct Worn{V v;};
using C=std::chrono::steady_clock; double ms(){return std::chrono::duration<double,std::milli>(C::now().time_since_epoch()).count();}
void told(const char*n,std::vector<double>t){std::sort(t.begin(),t.end());printf("%s %.4f\n",n,t[t.size()/2]);}
const int N=100000;
void fill(entt::registry&r){for(int i=0;i<N;i++){auto e=r.create();r.emplace<At>(e,V{(float)(i*7919LL%100003/316.0),0,(float)(i*104729LL%99991/316.0)});r.emplace<Speed>(e,V{(float)(i%3-1),0,(float)(i%5-2)});r.emplace<Life>(e,50.f);r.emplace<Team>(e,i%4);if(i%2==0)r.emplace<Heals>(e,1.f);if(i%100==0)r.emplace<Burns>(e,1000.f);if(i%1000==0)r.emplace<Rare>(e,1);r.emplace<Aim>(e,V{0,0,0});r.emplace<Foes>(e,0);}}
template<class F>void run(const char*n,int k,F f){std::vector<double>t;for(int i=0;i<k;i++){double a=ms();f();t.push_back(ms()-a);}told(n,t);}
int main(){std::vector<double>s,d,ad;for(int k=0;k<5;k++){entt::registry r;double a=ms();fill(r);s.push_back(ms()-a);std::vector<entt::entity> all;for(auto e:r.view<At>())all.push_back(e);a=ms();for(auto e:all)r.emplace<Worn>(e,V{0,0,0});ad.push_back(ms()-a);a=ms();for(auto e:all)r.destroy(e);d.push_back(ms()-a);}told("spawn",s);told("destroy",d);told("add",ad);
entt::registry r;fill(r);float dt=1/60.f;
run("move",40,[&]{r.view<At,Speed>().each([&](At&a,Speed&s){a.v.x+=s.v.x*dt;a.v.y+=s.v.y*dt;a.v.z+=s.v.z*dt;});});
run("heal",40,[&]{r.view<Life,Heals>().each([&](Life&l,Heals&h){l.v=std::min(100.f,l.v+h.v*dt);});});
run("burn",40,[&]{r.view<Burns,Life>().each([&](Burns&b,Life&l){b.v-=dt;l.v-=dt;});});
run("rarely",40,[&]{r.view<Rare>().each([&](Rare&x){x.v++;});});}
