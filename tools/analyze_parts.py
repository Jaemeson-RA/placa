import os, csv, collections, sys
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "model-src", "bp3d", "assets", "BodyParts3D_data")
names = {}
for r in csv.reader(open(os.path.join(D,"parts_list_e.txt"),encoding="utf-8"),delimiter="\t"):
    if len(r)>=2: names[r[0]] = r[1]
parents = collections.defaultdict(set)
for r in csv.reader(open(os.path.join(D,"conventional_part_of.txt"),encoding="utf-8"),delimiter="\t"):
    if len(r)>=4 and r[0]!="id": parents[r[2]].add(r[0])
comp = collections.defaultdict(set)
for r in csv.reader(open(os.path.join(D,"composite_parts.txt"),encoding="utf-8"),delimiter="\t"):
    if len(r)>=4 and r[0]!="composite id": comp[r[2]].add(r[0])
def anc(i, seen=None):
    seen = seen or set()
    for p in parents.get(i,()):
        if p not in seen:
            seen.add(p); anc(p,seen)
    return seen
stl = sorted(f[:-4] for f in os.listdir(os.path.join(D,"stl")))
tot=0; rows=[]
for i in stl:
    tris = (os.path.getsize(os.path.join(D,"stl",i+".stl"))-84)//50
    tot+=tris
    a = anc(i)
    tops = sorted(names.get(x,x) for x in a if "FMA20394" in parents.get(x,()))
    rows.append((i,names.get(i,"?"),tris,"|".join(tops), len(parents.get(i,())), len(comp.get(i,()))))
print("parts",len(stl),"tris",tot)
c = collections.Counter(r[3] for r in rows)
for k,v in c.most_common(): print(v, k, sum(r[2] for r in rows if r[3]==k))
with open(os.path.join(os.path.dirname(__file__),"_parts.tsv"),"w",encoding="utf-8") as f:
    for r in rows: f.write("\t".join(map(str,r))+"\n")
print("unnamed", sum(1 for r in rows if r[1]=="?"))
