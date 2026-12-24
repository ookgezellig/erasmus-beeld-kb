import sys
from cm import *
ms=[Mesh(p) for p in sys.argv[1].split(',')]; c=loadc()
for j,a in enumerate(sys.argv[2:]): cmpv(a.split(','),ms,f'/tmp/c{j}.jpg',640,c)
