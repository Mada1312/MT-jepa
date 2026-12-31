import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from packed import load,parse
import json
def main():
    lib=load('model')
    def encode(o):return (json.dumps(o,separators=(',',':'))+'\n').encode()
    row=dict(id='a'*24,nodes=80,edges=[[-1,0],[0,1],[1,-2]],goal=1,statement='header')
    assert parse(lib,encode(row),1)
    for p in [dict(row,label='PROVE'),dict(row,edges=[[80,1]]),dict(row,goal=80),
              dict(row,statement='wrong"'),dict(row,edges=[[0,-1]]),dict(row,nodes=81)]:
        try:parse(lib,encode(p),1)
        except ValueError:continue
        raise AssertionError('accepted invalid row')
    print('bounded parser / extra field / quote / address controls OK')
main()
