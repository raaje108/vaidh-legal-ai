"""Build immutable passage ranges and unnormalised vectors. Never fit on the references."""
import re
import time
import numpy as np
from core import OUT, corpus, save, write_rows

def passages(model):
    for key,doc in corpus().items():
        text=doc["text"]
        # Never straddle a statute page. For judgments, keep 40 words of surrounding context.
        for page in doc["page_map"] or [{"offset_start":0,"offset_end":len(text),"page":None}]:
            words=list(re.compile(r"\S+").finditer(text,page["offset_start"],page["offset_end"]))
            start=0
            covered=0
            while start<len(words):
                stop=min(start+180,len(words))
                if stop<len(words):
                    for cutoff in range(stop,start+148,-1):
                        if words[cutoff-1][0].endswith((".","?","!")):
                            stop=cutoff
                            break
                a=words[start].start()
                while len(model.tokens(text[a:words[stop-1].end()]))>254 and stop>start+1:
                    stop-=min(6,stop-start-1)
                b=words[stop-1].end()
                if stop<=covered:
                    start=covered
                    continue
                covered=stop
                yield dict(doc=key,start=a,end=b,page=page["page"],version=doc["text_sha256"])
                if stop==len(words):
                    break
                start=max(start+1,stop-40)

def excerpt(p):
    return corpus()[p["doc"]]["text"][p["start"]:p["end"]]

def coverage(parts):
    ends={}
    for p in parts:
        d=corpus()[p["doc"]]
        t=d["text"]
        previous=ends.get(p["doc"],0)
        if p["version"]!=d["text_sha256"] or t[previous:p["start"]].strip() or p["end"]<=previous:
            raise ValueError(("Gap, stale hash or bad order",p,previous))
        ends[p["doc"]]=p["end"]
    if any(d["text"][ends[k]:].strip() for k,d in corpus().items()):
        raise ValueError("Incomplete index")
    return dict(records=len(ends),words=sum(len(corpus()[k]["text"].split()) for k in ends),passages=len(parts))

def build():
    from encoder import Bert
    model=Bert("dense")
    begin=time.perf_counter()
    parts=list(passages(model))
    stats=coverage(parts)
    print(stats,flush=True)
    vectors=np.empty((len(parts),model.size),dtype=np.float32)
    for i in range(0,len(parts),24):
        if i%480==0:
            print(i,round(time.perf_counter()-begin,1),flush=True)
        vectors[i:i+24]=model.embed([excerpt(p) for p in parts[i:i+24]])
    np.save(OUT/"dense.npy",vectors,allow_pickle=False)
    write_rows(OUT/"parts.jsonl",parts)
    save(OUT/"coverage.json",dict(sparse=stats,dense=stats,build_s=time.perf_counter()-begin))

if __name__=="__main__":
    build()
