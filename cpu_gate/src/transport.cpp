#include "graph.hpp"
#include "names.hpp"
#include <string>
using namespace visible;
namespace {
struct Buffer {
    Graph g;
    int family=-1;
    std::string msg;
    Text val(int v) const{return v==F ? Text("False") : ATOM[family][v];}
    bool validate(Text stmt){
        if(!eat(stmt,"theorem q")||!eat(stmt,Text(g.id.data(),24))||!eat(stmt," "))return false;
        family=0;
        while(family<6&&!eat(stmt,SIG[family]))family++;
        if(family>=6)return false;
        int j=0;
        for(auto e:g.edges){
            if(!eat(stmt," (h")||!eat(stmt,std::to_string(j++))||!eat(stmt," : "))return false;
            if(e.a!=T&&(!eat(stmt,val(e.a))||!eat(stmt," → ")))return false;
            if(!eat(stmt,val(e.b))||!eat(stmt,")"))return false;
        }
        return eat(stmt," : ")&&stmt==val(g.goal);
    }
    void add(int k){
        char tmp[16];
        auto end=std::to_chars(tmp,tmp+16,k).ptr;
        msg.append(tmp,end);msg+=' ';
    }
    bool payload(Text s,Text id,int label,const int* path,int n){
        auto start=s.find(",\"statement\":\"");
        if(start==Text::npos||s.size()<start+17||n<1||n>STEPS||(label!=0&&label!=1))return false;
        auto statement=s.substr(start+14,s.size()-start-17);
        if(!read_graph(s,g)||!s.empty()||Text(g.id.data(),24)!=id||!validate(statement))return false;
        msg.clear();add(family);add(label==0?g.goal+2:0);add(int(g.edges.size()));
        for(auto e:g.edges){add(e.a==T?1:e.a+2);add(e.b==F?0:e.b+2);}
        for(int i=0;i<n;i++){
            if(path[i]<0||path[i]>=int(g.edges.size()))return false;
            add(path[i]);
        }
        msg.back()='\n';
        return true;
    }
};
}
extern "C" {
Buffer *new_channel(){return new Buffer;}
void close_channel(Buffer *c){delete c;}
const char* payload(Buffer *c,const char* raw,size_t len,const char* id,int label,const int* path,int n){
    return c->payload(Text(raw,len),Text(id),label,path,n)?c->msg.c_str():nullptr;
}
}
