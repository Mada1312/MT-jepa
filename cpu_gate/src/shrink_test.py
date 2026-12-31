import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from shrink import shorter
edges=[[-1,1],[1,2],[2,3],[3,2],[2,1],[1,4],[4,-2]]
assert shorter(edges,[])==[]
assert shorter(edges,[0,5])==[0,5]
assert shorter(edges,[0,1,2,3,4,5,6])==[0,5,6]
try:shorter(edges,[0,2])
except ValueError:pass
else:raise AssertionError('invalid link')
print('OK loop, nested loop, discontinuity, empty and acyclic')
