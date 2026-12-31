#include "graph.hpp"
#include <bit>
#include <cmath>
using namespace visible;
namespace {
constexpr int SLOTS=MAXE+T, SIZE=4096;
struct Tag{unsigned a,b;int role,ix;};
struct State {
    float v[W],norm[W];
    int refs[SLOTS],hist[STEPS][T];
};
struct Model {
    Inputs inputs;
    State state[BATCH];
    Tag map[SIZE];
    int count;
    int intern(float a,float b,int role,float *x,const float *feat){
        auto u=std::bit_cast<unsigned>(a),v=std::bit_cast<unsigned>(b);
        auto k=(u*2654435761u+v*2246822519u+role*374761393u)>>(32-12);
        Tag& tag=map[k];
        if(tag.ix>=0&&tag.a==u&&tag.b==v&&tag.role==role)return tag.ix;
        tag={u,v,role,count};
        float *out=x+14*count;out[0]=a;out[1]=b;
        std::memcpy(out+2,feat+12*role,48);
        return count++;
    }
    void gather(int i,float *x,const float *feat) {
        auto &u=state[i];int k=0;
        for(int j=0;j<W;j++)u.norm[j]=u.v[j]*2-1;
        for(auto e:inputs.g[i].edges)
            u.refs[k++]=intern(u.norm[e.a],u.norm[e.b],e.role,x,feat);
        for(int j=0;j<T;j++)u.refs[k++]=intern(u.norm[j],u.norm[j],3,x,feat);
    }
    void reduce(int i,int t,const float *p){
        auto &u=state[i];int k=0;
        auto* history=u.hist[t];
        std::fill_n(u.v,T,-1.f);
        for(auto e:inputs.g[i].edges){
            float a=p[u.refs[k]];
            if(a>u.v[e.b]){u.v[e.b]=a;history[e.b]=k;}
            ++k;
        }
        for(int j=0;j<T;j++,k++){
            float a=p[u.refs[k]];
            if(a>u.v[j]){u.v[j]=a;history[j]=k;}
        }
    }
    void decode(int i,int label,int *out){
        out[0]=0;
        if(label==2)return;
        auto &g=inputs.g[i];int j=label?F:g.goal;
        int n=0;
        for(int t=STEPS-1;t>=0;t--){
            int k=state[i].hist[t][j];
            if(k>=int(g.edges.size()))continue;
            out[1+n++]=k;j=g.edges[k].a;
            if(j==T){std::reverse(out+1,out+1+n);out[0]=n;return;}
        }
    }
};
}
extern "C" {
Model *create(){return new Model;}
void release(Model *m){delete m;}
int parse(Model *m,const char *s,size_t z,int n){
    if(!m->inputs.parse(Text(s,z),n))return 0;
    for(int i=0;i<n;i++){std::fill_n(m->state[i].v,T,0.f);m->state[i].v[T]=1;}
    return 1;
}
int gather(Model *m,float *x,const float *feat){
    m->count=0;
    for(auto& slot:m->map)slot.ix=-1;
    for(int i=0;i<m->inputs.n;i++)m->gather(i,x,feat);
    return m->count;
}
void reduce(Model *m,int t,const float *p,float *dst){
    for(int i=0;i<m->inputs.n;i++){
        m->reduce(i,t,p);
        if(dst)std::memcpy(dst+i*W,m->state[i].v,sizeof(float)*W);
    }
}
void targets(Model *m,float *x){
    for(int i=0;i<m->inputs.n;i++){
        x[i*2]=m->state[i].v[m->inputs.g[i].goal];
        x[i*2+1]=m->state[i].v[F];
    }
}
void decode(Model *m,int *labels,int *out){
    for(int i=0;i<m->inputs.n;i++)m->decode(i,labels[i],out+i*33);
}
}
