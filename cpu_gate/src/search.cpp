#include "graph.hpp"
using namespace visible;
namespace {
void bfs(const Graph& g,int* out){
    int head[W],next[MAXE],prev[W],queue[W];
    std::fill_n(head,W,-1);std::fill_n(prev,W,-1);
    for(int i=int(g.edges.size())-1;i>=0;i--){
        int u=g.edges[i].a;
        next[i]=head[u];head[u]=i;
    }
    int n=1;queue[0]=T;
    for(int j=0;j<n&&prev[F]<0;j++){
        for(int i=head[queue[j]];i>=0;i=next[i]){
            int v=g.edges[i].b;
            if(prev[v]<0){prev[v]=i;queue[n++]=v;}
        }
    }
    int v=prev[F]<0?g.goal:F;
    out[0]=(prev[v]<0?2:v==F?1:0);out[1]=0;
    if(out[0]==2)return;
    while(v!=T){
        int k=prev[v];out[2+out[1]++]=k;v=g.edges[k].a;
    }
    std::reverse(out+2,out+2+out[1]);
}
}
extern "C" {
Inputs *create(){return new Inputs;}
void release(Inputs *g){delete g;}
int parse(Inputs *g,const char *s,size_t z,int n){return g->parse(Text(s,z),n);}
void solve(Inputs *g,int *out){
    for(int i=0;i<g->n;i++)bfs(g->g[i],out+i*84);
}
}
