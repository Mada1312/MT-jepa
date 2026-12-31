"""Header grammar only. Generates literal atom and type names from the exact V2 renderer."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path('../phase3/src').resolve()))
from languages import LANG
quote=lambda x:json.dumps(x,ensure_ascii=False)
print('constexpr std::string_view SIG[6]={'+','.join(quote(k[0]) for k in LANG)+'};')
print('constexpr std::string_view ATOM[6][80]={')
for _,atoms in LANG:print('{'+','.join(map(quote,atoms))+'},')
print('};')
