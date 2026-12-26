"""Word search, meaning search and deterministic fusion. Returns passage indices."""
import math
import re
import time
from collections import Counter,defaultdict
import numpy as np
from core import corpus, OUT, rows, save
from indexer import coverage,excerpt

STOP=set("a an the or and did of when is been be are does was should only what how in it this by can might we to which who such that as if with where from for any on has about at under their do have they its after whether through were there must may than between had them he she would his her i you but material including other into".split())
def terms(s):
    return [x for x in re.findall(r"[a-z0-9]+",s.lower()) if x not in STOP and len(x)>1]

def unit(a):
    return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)

def eligible(d,q):
    return (all(not q.get(k) or d[k]==q[k] for k in ("court","document_type"))
            and (not q.get("decision_date_to") or bool(d["decision_date"] and d["decision_date"]<=q["decision_date_to"])))

def best(scores,valid,n):
    ix=np.flatnonzero(valid)
    return ix[np.argsort(-scores[ix],kind="stable")[:n]].tolist()

class Library:
    def __init__(self,fast=True):
        from encoder import Bert
        self.encoder=Bert("dense").eval()
        self.parts=rows(OUT/"parts.jsonl")
        self.cover=coverage(self.parts)
        self.matrix=np.load(OUT/"dense.npy",allow_pickle=False)
        if len(self.parts)!=len(self.matrix):
            raise ValueError("Incomplete dense index")
        self.fast=fast
        if fast:
            self.matrix=unit(self.matrix)
        self.by_doc=defaultdict(list)
        lengths=[]
        lists=defaultdict(list)
        for i,p in enumerate(self.parts):
            self.by_doc[p["doc"]].append(i)
            counts=Counter(terms(excerpt(p)))
            lengths.append(sum(counts.values()))
            for word,freq in counts.items():
                lists[word].append((i,freq))
        self.postings={}
        self.idf={}
        lengths=np.array(lengths)
        norm=1.5*(0.25+0.75*lengths/lengths.mean())
        for word,items in lists.items():
            ids,tf=np.asarray(items).T
            idf=math.log(1+(len(lengths)-len(ids)+.5)/(len(ids)+.5))
            self.idf[word]=idf
            self.postings[word]=(ids,idf*tf*2.5/(tf+norm[ids]))

    def search(self,q,fail=False):
        text=q["question"].strip()
        if not 1<=len(text)<=1200:
            raise ValueError("Enter 1–1200 characters")
        allowed={k for k,d in corpus().items() if eligible(d,q)}
        valid=np.array([p["doc"] in allowed for p in self.parts])
        sparse=np.zeros(len(valid))
        for word in set(terms(text)):
            if word in self.postings:
                ids,weights=self.postings[word]
                sparse[ids]+=weights
        orders={"Sparse":best(sparse,valid & (sparse>0),100)}
        if fail:
            return orders,{"error":"MODEL_UNAVAILABLE","stage":"encode_query","fallback":"Sparse","request":str(time.time_ns())}
        query=unit(self.encoder.embed([text])[0])
        dense=(self.matrix if self.fast else unit(self.matrix))@query
        orders["Dense"]=best(dense,valid,100)
        rrf=np.zeros(len(valid))
        for ranking in orders.values():
            for rank,i in enumerate(ranking,1):
                rrf[i]+=1/(60+rank)
        orders["Hybrid"]=best(rrf,valid & (rrf>0),20)
        return orders,dict(sparse=sparse,dense=dense,rrf=rrf,valid=valid,eligible=len(allowed))

    def rerank(self,text,order,info,settings):
        from ranking import features,score
        values={i:score(features(text,excerpt(self.parts[i]),float(info["dense"][i])),settings) for i in order}
        return sorted(order,key=lambda i:-values[i]),values

    def answer(self,q,order,info,graph_ids=()):
        """Select complete, nonredundant source sentences. Never synthesise legal conclusions."""
        words=set(terms(q["question"]))
        if not words or not order:
            return []
        candidates=[]
        sections=re.findall(r"\bsection\s+(\d+)\b",q["question"],re.I)
        settlement=bool(words & {"settlement","discharge","dues","voucher"})
        for rank,i in enumerate(order[:20]):
            p=self.parts[i]
            if not eligible(corpus()[p["doc"]],q):
                continue
            text=excerpt(p)
            if info["sparse"][i]<=0 or info["dense"][i]<0.17:
                continue
            for m in re.finditer(r"(?:^|(?<=[.?!])\s+)(\S.{32,650}?[.?!])(?=\s+[A-Z(“0-9]|\s*$)",text,re.S):
                s=m[1]
                if sections and corpus()[p["doc"]]["document_type"]=="statutory_extract":
                    # Avoid quoting a neighbouring provision merely because it shares vocabulary.
                    preceding=corpus()[p["doc"]]["text"][:p["start"]+m.end(1)]
                    headings=re.findall(r"(?m)^\s*(\d{2,3})\.\s*[A-Z]",preceding)
                    if headings and headings[-1] not in sections: continue
                if m.start(1)==0 and p["start"] and not s[0].isupper() and not s[0].isdigit():
                    continue
                match=words.intersection(terms(s))
                if len(match)<min(2,len(words)):
                    continue
                signal=sum(self.idf.get(w,0) for w in match)
                value=signal+8*info["dense"][i]+4/(1+rank)+(2 if i in graph_ids else 0)
                if settlement and re.search(r"\bvoluntar\w*",s,re.I) and re.search(r"\bno (?:arbitrable|outstanding|subsisting)|not open|barred",s,re.I):
                    value+=14
                candidates.append((value,i,s,p["start"]+m.start(1)))
        chosen=[]
        for _ in range(4):
            if not candidates: break
            pick=max(candidates,key=lambda x:x[0]-6*sum(self.parts[y[1]]["doc"]==self.parts[x[1]]["doc"] for y in chosen))
            chosen.append(pick)
            terms_a=set(terms(pick[2]))
            candidates=[x for x in candidates if x[1]!=pick[1] and
                        len(terms_a & set(terms(x[2])))/max(1,len(terms_a | set(terms(x[2]))))<.55]
        return [dict(index=i,text=s,start=a,end=a+len(s)) for _,i,s,a in chosen]

# Curated identities. A mention does not imply endorsement. Avoid merging same-name judgments.
ACT="statute-contract-extract"
FATEH="sc-796c056cd27c4167"
BOGHARA="sc-ab2a746e4d3deaf9"
SAW="sc-2438a5933b0f5db1"
SECTION="Indian Contract Act / 74"
GRAPH_CASES=["Q01","Q09","Q10"]

def graph():
    edges=[]
    def link(key,dest,pattern,relation="mentions"):
        t=corpus()[key]["text"]
        m=re.search(pattern,t,re.I|re.M)
        if not m:
            raise ValueError((key,pattern))
        a,b=max(0,m.start()-85),min(len(t),m.end()+180)
        edges.append(dict(doc=key,target=dest,relation=relation,start=a,end=b,anchor=m.start(),evidence=t[a:b]))
    for key in (SAW,"sc-26aa2adfaf277f30","sc-7e4e483983b04ca5",FATEH):
        link(key,SECTION,r"(?:s\.|Section)\s*74 of the (?:Indian )?Contract Act")
        if key!=FATEH:
            link(key,FATEH,"Fateh Chand")
    link("sc-a2ed0c333c005b26",FATEH,"Fateh Chand")
    link(ACT,SECTION,r"^74\. Compensation","contains")
    link("sc-efbf193a24e75f12",BOGHARA,"Boghara Polyfab")
    link("sc-abaf0e20b5b849c1",BOGHARA,"Boghara Polyfab")
    link("sc-abaf0e20b5b849c1","sc-4c4284c9c3e39208","Inder Singh Rekhi")
    return edges

def expand(lib,q,base,info):
    """Walk mention edges in either direction. Only eligible evidence can leave the graph."""
    paths=[]
    seeds={lib.parts[i]["doc"] for i in base[:5]}
    edges=graph()
    for edge in edges:
        a,b=edge["doc"],edge["target"]
        if not eligible(corpus()[a],q):
            continue
        if b==SECTION:
            if "74" not in terms(q["question"]):
                continue
            chain=[edge]
            path=[SECTION,a]
            if a not in seeds:
                prior=next((e for e in edges if e["target"]==SECTION and e["doc"] in seeds),None)
                if not prior: continue
                chain=[prior,edge]
                path=[prior["doc"],SECTION,a]
            target=a
        elif a in seeds or b in seeds:
            if not eligible(corpus()[b],q): continue
            target=b if a in seeds else a
            path=[a if a in seeds else b,target]
            chain=[edge]
        else:
            continue
        ids=lib.by_doc[target]
        if b==SECTION:
            ids=[i for i in ids if lib.parts[i]["start"]<=edge["anchor"]<lib.parts[i]["end"]]
        if not ids: continue
        i=max(ids,key=lambda j:info["dense"][j]+.015*info["sparse"][j])
        if info["dense"][i]>.2 and info["sparse"][i]>0:
            paths.append(dict(path=path,links=chain,index=i))
    combined=info["rrf"].copy()
    added={p["index"] for p in paths}
    for i in added:
        combined[i]+=.012+.007*max(0,float(info["dense"][i]))
    return sorted(set(base)|added,key=lambda i:(-combined[i],i))[:20],paths
