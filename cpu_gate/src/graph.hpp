#pragma once
#include <algorithm>
#include <array>
#include <charconv>
#include <cstdint>
#include <cstring>
#include <string_view>
#include <vector>
namespace visible {
using Text=std::string_view;
constexpr int N=80, F=80, T=81, W=82, STEPS=32, BATCH=64, MAXE=2000;
struct Edge { uint8_t a,b,role; };
struct Graph {
    int goal=0;
    std::vector<Edge> edges;
    std::array<char,24> id;
};
inline bool eat(Text& s, Text t) {
    if(!s.starts_with(t))return false;
    s.remove_prefix(t.size());return true;
}
inline bool digit(Text& s,int& out) {
    auto r=std::from_chars(s.data(),s.end(),out);
    if(r.ec!=std::errc{})return false;
    s.remove_prefix(r.ptr-s.data());return true;
}
inline bool read_edge(Text& s,Graph& g) {
    int a,b;
    if(!eat(s,"[")||!digit(s,a)||!eat(s,",")||!digit(s,b)||!eat(s,"]"))return false;
    if(a< -1||a>=N||b>=N||(b<0&&b!= -2))return false;
    g.edges.push_back({uint8_t(a==-1?T:a),uint8_t(b==-2?F:b),uint8_t(a==-1?0:b==-2?2:1)});
    return true;
}
inline bool header(Text& s,Graph& g) {
    if(!eat(s,R"({"id":")")||s.size()<24)return false;
    for(int i=0;i<24;i++){
        const char c=s[i];
        if(!(('a'<=c&&c<='f')||('0'<=c&&c<='9')))return false;
        g.id[i]=c;
    }
    s.remove_prefix(24);
    return eat(s,R"(","nodes":80,"edges":[)");
}
inline bool read_graph(Text& s,Graph& g) {
    g.edges.clear();
    if(!header(s,g))return false;
    if(!s.starts_with(']')){
        do{if(g.edges.size()>=MAXE||!read_edge(s,g))return false;}while(eat(s,","));
    }
    if(!eat(s,R"(],"goal":)")||!digit(s,g.goal)||g.goal<0||g.goal>=N)return false;
    if(!eat(s,R"(,"statement":")"))return false;
    const auto end=s.find('"');
    if(end==Text::npos||end>250000||s.substr(0,end).find('\\')!=Text::npos)return false;
    s.remove_prefix(end);
    return eat(s,"\"}\n");
}
struct Inputs {
    Graph g[BATCH];
    int n=0;
    bool parse(Text s,int count){
        if(count<1||count>BATCH)return false;
        n=count;
        for(int i=0;i<n;i++)if(!read_graph(s,g[i]))return false;
        return s.empty();
    }
};
}
