import sys,numpy as np,subprocess,trimesh,fast_simplification as fs
from fin import *
src,n=sys.argv[1],int(sys.argv[2]); H0=ZS*S; pk=1.5
z=np.load(src); v,f=z['v'],z['f']
v=v.astype(np.float32);f=f.astype(np.int32)
for ag in (4,6,8,9):
    if len(f)>n*1.02: v,f=fs.simplify(v,f,target_count=n,agg=ag)
v=v.astype(float).copy(); v[:,2]-=H0; stl('/home/claude/scan.stl',v,f); print(len(f),v.min(0),v.max(0)+[0,0,H0])
P='/home/claude/cad-8fc1/project/'
open(P+'erasmus_vorm.part.txt','w').write(f'''partdown 2
// Standbeeld van Desiderius Erasmus door Louis Royer, 1837, KB nationale bibliotheek, Den Haag.
// Vorm berekend uit 21 foto's en een video van Olaf Janssen, 24 december 2026 (fotogrammetrie).
// Fijn relief (ogen, mond, haarlokken, kraag, manchetten) afgeleid of overgetrokken uit dezelfde foto's.
// Zuil, boek, bontzoom en naden van de muts zijn strak nagetekend en op de scan gepast.
part "Erasmus vorm" {{
  material "Sandstone" (density: 2250 kg/m3)
  color "#cdb592"

  // Zandstenen voetplaat bij 200 mm totale hoogte; de onderste 1,5 valt in de sokkel
  sketch plinth_plan on xy(-{pk}) {{ outline = rect({W1:.2f}, {D1:.2f}) }}
  plinth = extrude(plinth_plan, {ZT*S-H0+pk+.2:.2f})
  plinth_rim = chamfer(edges(plinth.top, plinth.sides), 0.35)

  // Het gescande beeld
  figure = import("scan.stl")
}}
''')
open(P+'sokkel.part.txt','w').write(f'''partdown 2
part "Sokkel" {{
  material "Bluestone" (density: 2690 kg/m3)
  color "#6f767a"
  made by saw then grind
  or made by print, material "PLA", warning "Alleen op tafelformaat: gebruik de losse printbestanden"

  param height: length = 2300 in 150..3000 "Totale hoogte met beeld"
  let s = height / 200

  // Donkergrijze onderste sokkel
  sketch plan on xy {{ outline = rect({W0:.2f} * s, {D0:.2f} * s) }}
  block = extrude(plan, {H0:.2f} * s)
  // Ondiepe uitsparing waar de voetplaat in valt
  sketch pocket_plan on block.top {{ pocket = rect({W1+.4:.2f} * s, {D1+.4:.2f} * s) }}
  pocket = cut(pocket_plan, depth: {pk} * s)
  rim = chamfer(edges(block.top, block.sides), 0.25 * s)
  frame seat = place(pocket.floor, at: [0, 0])
}}
''')
