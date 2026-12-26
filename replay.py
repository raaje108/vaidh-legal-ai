"""Offline interview exercise. Reproduce a saved research order with the frozen models."""
import argparse
from core import A,B,OUT,ROOT,rows,read,corpus
from documents import invoice, get_page,payment
from review import judge
from evaluate import questions,references,metrics
from research import Library,expand
from ranking import validate

def replay(key):
    pairs=rows(ROOT/"pairs.jsonl")
    validate(pairs)
    settings=read(OUT/"rankers.json")
    print("Split check passed.",len(pairs),"checked rows. Selection:",settings["preferred"])
    q=next(x for x in questions() if x["query_id"]==key)
    ref=references()[key]
    saved=next(x for x in read(OUT/"search.json")["cases"] if x["query"]["query_id"]==key)
    print(key,q["question"])
    lib=Library()
    orders,info=lib.search(q)
    print(lib.cover,info["eligible"],"eligible")
    for name,config in settings["runs"].items():
        orders[name],values=lib.rerank(q["question"],orders["Hybrid"],info,config["final"])
    for name,ids in orders.items():
        stats=metrics([lib.parts[i] for i in ids],ref)
        print(name,stats,"order matches saved:",ids[:20]==saved["orders"][name])
        for rank,i in enumerate(ids[:5],1):
            p=lib.parts[i]
            print(" ",rank,p["doc"],p["start"],p["end"],corpus()[p["doc"]]["title"][:45])
    enriched,paths=expand(lib,q,orders["Hybrid"],info)
    print("Graph on",metrics([lib.parts[i] for i in enriched],ref))
    for path in paths: print(" -> ".join(path["path"]),"passage",path["index"])
    print("Payment correction and attribution")
    for case in rows("references/claim_checks")[2:4]:
        print(case["claim_id"],case["claim"],judge(A,case["claim"],case["cited_evidence"]))
    for version in ["v1","v2"]:
        print(version,[x[:2] for x in invoice(A,version,"INV-2026-017")])
    print("B",[x[:2] for x in invoice(B,"v1","INV-2026-017")])
    print("Meeting errors in A (same span boundaries)")
    for p in rows(OUT/"predictions.jsonl"):
        if p["model"]=="roles" and p["meeting"]=="matter-a-meeting" and p["gold"]!=p["prediction"]:
            print(p["span"],p["gold"],"predicted",p["prediction"])

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("question",choices=[q["query_id"] for q in questions()],default="Q01",nargs="?")
    replay(parser.parse_args().question)
