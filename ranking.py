"""Check family and quotation isolation, choose on validation, then freeze both runs."""
from collections import defaultdict
from itertools import groupby
import math
import re
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from core import ROOT,OUT,corpus,rows,save,sha
from research import terms,unit

def grams(text):
    words=re.findall("[a-z0-9]+",text.lower())
    return {tuple(words[i:i+12]) for i in range(len(words)-11)}

def validate(pairs):
    split={r["document_id"]:r for r in rows("clean_corpus/splits")}
    public={r["question"].lower() for r in rows("evaluation/retrieval_queries")}
    blocked=set().union(*(grams(p["exact_text"]) for r in rows("evaluation/retrieval_reference_passages") for p in r["relevant_passages"]))
    groups=defaultdict(set)
    questions={}
    seen=set()
    families={"fit":set(),"validate":set()}
    for p in pairs:
        key,q,qid=p["document_id"],p["question"],p["question_id"]
        family=split[key]["case_family_id"]
        if split[key]["split"]!="train" or family!=p["case_family_id"] or q.lower() in public or grams(p["passage"]) & blocked:
            raise ValueError("Leakage check failed")
        if corpus()[key]["text"][p["offset_start"]:p["offset_end"]]!=p["passage"]:
            raise ValueError("Invalid source")
        if (q,p["passage"]) in seen or not p["reason"].strip():
            raise ValueError("Duplicate or unverified pair")
        seen.add((q,p["passage"]))
        if questions.setdefault(qid,(q,p["partition"]))!=(q,p["partition"]):
            raise ValueError("Question split conflict")
        groups[qid].add(p["label"])
        families[p["partition"]].add(family)
    if (len(seen)<60 or len(set(q for q,_ in questions.values()))<10 or
        sum(s=="validate" for _,s in questions.values())<3 or len(families["validate"])<2 or
        len(families["fit"]|families["validate"])<5 or families["fit"] & families["validate"] or
        any(v!={0,1} for v in groups.values())):
        raise ValueError("Invalid split or insufficient labels")

def features(question,passage,cosine):
    a,b=terms(question),terms(passage)
    common=set(a)&set(b)
    pairs=set(zip(a,a[1:]))
    return [len(common)/max(1,len(set(a))),
            len(common)/math.sqrt(max(1,len(set(a))*len(set(b)))),
            len(pairs&set(zip(b,b[1:])))/max(1,len(pairs)),cosine]

def fit(x,y):
    scale=StandardScaler().fit(x)
    clf=LogisticRegression(C=0.5,class_weight="balanced",random_state=42).fit(scale.transform(x),y)
    coef=clf.coef_[0]/scale.scale_
    return dict(weights=coef.tolist(),bias=float(clf.intercept_[0]-scale.mean_@coef))

def score(x,settings):
    z=settings["bias"]+sum(a*b for a,b in zip(settings["weights"],x))
    return 1/(1+math.exp(-max(-50,min(50,z))))

def train():
    from encoder import Bert
    pairs=rows(ROOT/"pairs.jsonl")
    validate(pairs)
    model=Bert("dense")
    texts=list(dict.fromkeys(t for p in pairs for t in (p["question"],p["passage"])))
    vectors=dict(zip(texts,unit(model.embed(texts))))
    x=np.array([features(p["question"],p["passage"],float(vectors[p["question"]]@vectors[p["passage"]])) for p in pairs])
    y=np.array([r["label"] for r in pairs])
    fit_ids=np.array([p["partition"]=="fit" for p in pairs])
    valid=defaultdict(list)
    for i,p in enumerate(pairs):
        if not fit_ids[i]:
            valid[p["question_id"]].append(i)
    runs={}
    for name,n in [("Lexical",3),("Lexical + cosine",4)]:
        trial=fit(x[fit_ids,:n],y[fit_ids])
        results={}
        for q,ids in valid.items():
            order=sorted(ids,key=lambda i:-score(x[i],trial))
            rr=next((1/j for j,i in enumerate(order[:5],1) if y[i]),0)
            results[q]=dict(rr=rr,rows=[i+1 for i in order])
        runs[name]=dict(validation=results,mrr=float(np.mean([r["rr"] for r in results.values()])),trial=trial)
    preferred=max(runs,key=lambda k:runs[k]["mrr"])
    for name,n in [("Lexical",3),("Lexical + cosine",4)]:
        runs[name]["final"]=fit(x[:,:n],y)
    save(OUT/"rankers.json",dict(preferred=preferred,runs=runs,fit=int(fit_ids.sum()),total=len(y),
         pair_digest=sha((ROOT/"pairs.jsonl").read_bytes()),settings="C=0.5, balanced logistic regression, standardisation, lexical wins ties"))
    print(preferred,[(name,r["mrr"]) for name,r in runs.items()])

if __name__=="__main__":
    train()
