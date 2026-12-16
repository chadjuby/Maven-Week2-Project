"""Check the Copperline dataset: every edge names a document that mentions both ends.
Run: uv run python corpus/verify.py corpus"""
import yaml, os, sys, re, networkx as nx
root=sys.argv[1]; d=yaml.safe_load(open(f"{root}/org.yaml"))
nodes={n["id"]:n for n in d["nodes"]}
G=nx.MultiDiGraph()
for n in d["nodes"]: G.add_node(n["id"],**n)
problems=[]
def mention_keys(n):
    if n["type"]=="Decision": return [n["name"].split(":")[0]]
    if n["type"]=="Incident": return [n["name"]]+n.get("aliases",[])
    return [n["name"]]+n.get("aliases",[])
for s,r,t,props,doc in d["edges"]:
    for x in (s,t):
        if x not in nodes: problems.append(f"unknown node {x}")
    G.add_edge(s,t,key=r,relation=r,doc=doc,**props)
    path=f"{root}/docs/{doc}"
    if not os.path.exists(path): problems.append(f"missing doc {doc}"); continue
    if r=="DESCRIBES": continue
    text=open(path).read()
    for x in (s,t):
        if not any(k in text for k in mention_keys(nodes[x])):
            problems.append(f"{doc}: {r} edge but '{nodes[x]['name']}' not mentioned")
docs=set(os.listdir(f"{root}/docs")); docnodes={n["name"] for n in d["nodes"] if n["type"]=="Document"}
if docs!=docnodes: problems.append(f"doc mismatch {docs^docnodes}")
iso=[n for n in G.nodes if G.degree(n)==0]
print("nodes",G.number_of_nodes(),"edges",G.number_of_edges(),"isolated",iso)
from collections import Counter; print(Counter(n["type"] for n in d["nodes"]))
print("\n".join(problems) or "all edges stated in their docs")

# Expected answers for the graph questions in eval/questions.yaml
E=[(s,r,t) for s,r,t,*_ in d["edges"]]; nm=lambda i: nodes[i]["name"]
out=lambda s,r:[t for a,b,t in E if a==s and b==r]; inn=lambda t,r:[s for s,b,c in E if c==t and b==r]
ppl=lambda p: inn(p,"LEADS")+inn(p,"WORKS_ON")
kafka_projects=[p for p in inn("tool_kafka","USES") if nodes[p]["type"]=="Project"]
print("g1", [nm(p) for p in kafka_projects])
print("g2", [nm(x) for x in out("marcus_hale","APPROVED")])
svcs={s for i in ("inc_0314","inc_0502","inc_0721") for s in out(i,"AFFECTED")}
print("g3", sorted({nm(m) for s in svcs for t in inn(s,"OWNS") for m in inn(t,"MANAGES")}))
print("g4", [nm(x) for x in set(ppl("proj_soc2_2026")) & {x for p in kafka_projects for x in ppl(p)}])
