"""Frozen public comparisons. Inputs and outputs live outside the model code."""
import os
import platform
import statistics
import subprocess
import sys
import time
import psutil
from core import OUT,ROOT,A,corpus,rows,read,save,write_rows,sha
from research import Library,GRAPH_CASES,expand,excerpt,graph
from documents import get_page,derive

def questions():
    queries=rows("evaluation/retrieval_queries")
    for q in queries:
        if q["input_type"]=="petition":
            q["question"]=derive(get_page(A,q["input_document_id"]+"@v1")["text"])
    return queries

def metrics(passages,refs):
    hits=set()
    rr=0.
    for rank,p in enumerate(passages[:5],1):
        for j,r in enumerate(refs):
            if p["doc"]!=r["document_id"] or p["version"]!=r["text_sha256"]:
                continue
            overlap=min(p["end"],r["offset_end"])-max(p["start"],r["offset_start"])
            if 2*overlap >= r["offset_end"]-r["offset_start"]:
                hits.add(j)
                if not rr: rr=1/rank
    return {"recall":len(hits)/len(refs),"rr":rr}

def summary(results):
    return {method:{m:statistics.mean(x["scores"][method][m] for x in results) for m in ("recall","rr")}
            for method in results[0]["scores"]}

def references():
    return {r["query_id"]:r["relevant_passages"] for r in rows("evaluation/retrieval_reference_passages")}

def evaluate():
    settings=read(OUT/"rankers.json")
    if settings["pair_digest"]!=sha((ROOT/"pairs.jsonl").read_bytes()):
        raise ValueError("Training set changed. Refit rankers first.")
    lib=Library()
    refs=references()
    cases,graphs=[],[]
    save(OUT/"graph.json",graph())
    for q in questions():
        key=q["query_id"]
        raw,info=lib.search(q)
        order={m:v[:20] for m,v in raw.items()}
        pool=order["Hybrid"]
        values={}
        for name,run in settings["runs"].items():
            order[name],values[name]=lib.rerank(q["question"],pool,info,run["final"])
        def score(ranking):
            return metrics([lib.parts[i] for i in ranking],refs[key])
        cases.append(dict(query=q,orders=order,numeric=values,
                          docs={m:[lib.parts[i]["doc"] for i in ids] for m,ids in order.items()},
                          scores={m:score(v) for m,v in order.items()},eligible=info["eligible"]))
        if key in GRAPH_CASES:
            enriched,paths=expand(lib,q,pool,info)
            graphs.append(dict(query=q,paths=paths,off=pool,on=enriched,scores={"off":score(pool),"on":score(enriched)},
                answers={"off":lib.answer(q,pool,info),"on":lib.answer(q,enriched,info,{p["index"] for p in paths})}))
    result=dict(cases=cases,means=summary(cases),graphs=graphs,graph_means=summary(graphs),
                ranker_sha=sha((OUT/"rankers.json").read_bytes()))
    save(OUT/"search.json",result)
    print(result["means"],result["graph_means"])

def measure(fast):
    lib=Library(fast)
    inputs=questions()
    refs=references()
    duration=[]
    scores=[]
    orders=[]
    proc=psutil.Process(os.getpid())
    peak=proc.memory_info().rss
    for repeat in range(4):
        for q in inputs:
            t=time.perf_counter_ns()
            order,_=lib.search(q)
            elapsed=(time.perf_counter_ns()-t)/1e6
            mem=proc.memory_info()
            peak=max(peak,getattr(mem,"peak_wset",mem.rss))
            if repeat:
                duration.append(elapsed)
                orders.append(order["Hybrid"])
                scores.append(metrics([lib.parts[i] for i in order["Hybrid"]],refs[q["query_id"]]))
    result=dict(mode="Pre-normalised" if fast else "Normalise per query",
                mean_ms=statistics.mean(duration),median_ms=statistics.median(duration),peak_MiB=peak/2**20,
                recall=statistics.mean(x["recall"] for x in scores),mrr=statistics.mean(x["rr"] for x in scores),
                timings=duration,repeats=3,warmup=1,cache="No result cache",hardware=platform.processor(),
                ranks_digest=sha(str(orders).encode()),operation="Hybrid top 20 CPU, 5 Torch threads, full index")
    save(OUT/("after.json" if fast else "before.json"),result)
    print(result["mode"],result["median_ms"],result["peak_MiB"])

if __name__=="__main__":
    if len(sys.argv)>1 and sys.argv[1] in ("before","after"):
        measure(sys.argv[1]=="after")
    else:
        evaluate()
        for name in ("before","after"):
            subprocess.run([sys.executable,str(ROOT/"evaluate.py"),name],check=True)
