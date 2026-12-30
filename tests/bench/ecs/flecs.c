#include "flecs.h"
#include <stdio.h>
#include <math.h>
#include <time.h>
#include <stdlib.h>
typedef struct{float x,y,z;}V; typedef V At,Speed,Aim,Worn; typedef float Life,Heals,Burns; typedef long long Team,Rare,Foes;
double ms(){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e3+t.tv_nsec/1e6;}
ECS_COMPONENT_DECLARE(At);ECS_COMPONENT_DECLARE(Speed);ECS_COMPONENT_DECLARE(Aim);ECS_COMPONENT_DECLARE(Worn);ECS_COMPONENT_DECLARE(Life);ECS_COMPONENT_DECLARE(Heals);ECS_COMPONENT_DECLARE(Burns);ECS_COMPONENT_DECLARE(Team);ECS_COMPONENT_DECLARE(Rare);ECS_COMPONENT_DECLARE(Foes);
enum{N=100000}; static ecs_entity_t all[N];
static float dt=1/60.f;
void move(ecs_iter_t*it){At*a=ecs_field(it,At,0);const Speed*s=ecs_field(it,Speed,1);for(int i=0;i<it->count;i++){a[i].x+=s[i].x*dt;a[i].y+=s[i].y*dt;a[i].z+=s[i].z*dt;}}
void heal(ecs_iter_t*it){Life*l=ecs_field(it,Life,0);const Heals*h=ecs_field(it,Heals,1);for(int i=0;i<it->count;i++)l[i]=fminf(100,l[i]+h[i]*dt);}
void burn(ecs_iter_t*it){Burns*b=ecs_field(it,Burns,0);Life*l=ecs_field(it,Life,1);for(int i=0;i<it->count;i++){b[i]-=dt;l[i]-=dt;}}
void rarely(ecs_iter_t*it){Rare*r=ecs_field(it,Rare,0);for(int i=0;i<it->count;i++)r[i]++;}
static V norm(V a){float m=sqrtf(a.x*a.x+a.y*a.y+a.z*a.z);if(m==0)return a;return(V){a.x/m,a.y/m,a.z/m};}
void heavy(ecs_iter_t*it){Aim*o=ecs_field(it,Aim,0);const At*a=ecs_field(it,At,1);const Speed*s=ecs_field(it,Speed,2);for(int i=0;i<it->count;i++){V p=a[i],v=s[i];for(int k=0;k<24;k++){V c={v.y*p.z-v.z*p.y,v.z*p.x-v.x*p.z,v.x*p.y-v.y*p.x};p=norm((V){p.x*.9f+c.x,p.y*.9f+c.y,p.z*.9f+c.z});}o[i]=p;}}
void reg(ecs_world_t*w){
#define R(T) ECS_COMPONENT_DEFINE(w,T)
R(At);R(Speed);R(Aim);R(Worn);R(Life);R(Heals);R(Burns);R(Team);R(Rare);R(Foes);}
void fill(ecs_world_t*w){for(int i=0;i<N;i++){ecs_value_t v[10];int n=0;At at={i*7919LL%100003/316.0,0,i*104729LL%99991/316.0};Speed sp={i%3-1,0,i%5-2};Life li=50;Team t=i%4;Heals h=1;Burns b=1000;Rare r=1;Aim ai={0};Foes f=0;
#define P(T,x) v[n++]=(ecs_value_t){ecs_id(T),&x}
P(At,at);P(Speed,sp);P(Life,li);P(Team,t);if(i%2==0)P(Heals,h);if(i%100==0)P(Burns,b);if(i%1000==0)P(Rare,r);P(Aim,ai);P(Foes,f);v[n]=(ecs_value_t){0};all[i]=ecs_entity_init(w,&(ecs_entity_desc_t){.set=v});}}
int main(int c,char**av){int th=c>1?atoi(av[1]):0;double s=0,d=0,ad=0;for(int k=0;k<3;k++){ecs_world_t*w=ecs_init();reg(w);double a=ms();fill(w);s=ms()-a;a=ms();for(int i=0;i<N;i++){Worn x={0};ecs_set_ptr(w,all[i],Worn,&x);}ad=ms()-a;a=ms();for(int i=0;i<N;i++)ecs_delete(w,all[i]);d=ms()-a;ecs_fini(w);}
printf("spawn %.2f\nadd %.2f\ndestroy %.2f\n",s,ad,d);
ecs_world_t*w=ecs_init();reg(w);fill(w);if(th)ecs_set_threads(w,th);
struct{const char*n;ecs_iter_action_t f;const char*q;int k;}S[]={{"move",move,"At,[in]Speed",1000},{"heal",heal,"Life,[in]Heals",1000},{"burn",burn,"Burns,Life",1000},{"rarely",rarely,"Rare",1000},{"heavy",heavy,"[out]Aim,[in]At,[in]Speed",20}};
for(int i=0;i<5;i++){ecs_entity_t e=ecs_system(w,{.entity=ecs_entity(w,{.name=S[i].n,.add=ecs_ids(ecs_dependson(EcsOnUpdate))}),.query.expr=S[i].q,.callback=S[i].f,.multi_threaded=th>0});ecs_progress(w,1);double a=ms();for(int k=0;k<S[i].k;k++)ecs_progress(w,1/60.f);printf("%s %.4f\n",S[i].n,(ms()-a)/S[i].k);ecs_delete(w,e);}
}
