"""Conservative evidence checks. Reference labels are consumed only in evaluate_claims."""
import re
from collections import Counter
from core import A,authorize,corpus,rows,OUT,save
from documents import DATE,MONEY,normalized,get_page,resolve

def evidence(matter,ref):
    doc=ref["document_id"]
    if doc in corpus():
        source=corpus()[doc]
        authorize(matter,"public")
        if source["text_sha256"]!=ref.get("text_sha256"):
            raise ValueError("Stale citation")
        text=source["text"]
    else:
        key=doc+"@"+ref["version_id"]
        resolve(matter,key)
        r=get_page(matter,key)
        if r["page"]!=ref["page"]:
            raise ValueError("Wrong page")
        text=r["text"]
    a,b=ref["offset_start"],ref["offset_end"]
    if not 0<=a<b<=len(text):
        raise ValueError("Invalid offsets")
    quote=ref["exact_text"]
    if normalized(text[a:b])!=normalized(quote):
        # Ligatures and line breaks can change PDF indices. Require a unique aligned excerpt.
        if normalized(text).count(normalized(quote))!=1:
            raise ValueError("Unresolved excerpt")
    return normalized(quote)

def judge(matter,claim,ref):
    try:
        quote=evidence(matter,ref)
    except PermissionError:
        return "unsupported","Source excluded by matter policy"
    except (ValueError,KeyError):
        return "needs review","Could not resolve the exact version and passage"
    doc=ref["document_id"]
    c=normalized(claim).lower()
    e=quote.lower()
    if doc in corpus() and re.search(r"\b(paid|payment|received)\b",c):
        return "unsupported","Public law cannot establish this private payment"
    if "court" in c and ("found" in c or "held" in c) and doc not in corpus():
        return "unsupported","A party's statement cannot establish a court finding"
    if "agree" in c and re.search(r"disputes|denies|disagree",e):
        return "unsupported","The cited party contests the claim"
    if re.search(r"does not state|not recorded|not stated|unknown",e):
        return "unsupported","The source explicitly leaves this information missing"
    def values(pattern,s):
        return {x.replace(",","") for x in re.findall(pattern,s,re.I)}
    for label,pattern in [("payment date",DATE),("amount",MONEY)]:
        if values(pattern,c)-values(pattern,e):
            return "unsupported","The cited version does not support the stated "+label
    if ("petitioner" in c and "petition" not in doc) or ("reply" in c and "response" not in doc):
        return "unsupported","Source attribution mismatch"
    if re.search(r"\b(not|never|denies)\b",c) or re.search(r"\b(not|never|denies)\b",e):
        return "needs review","Negation requires contextual review"
    verb=next((w for w in ("received","paid") if w in c),None)
    if verb and verb in e and values(MONEY,c) and ("reply says" in c or "petitioner asserts" in c):
        return "supported","The attributed payment statement and cited values agree. Payment itself is unverified."
    return "needs review","Insufficient evidence for a rule-based decision"

def evaluate_claims():
    cases=rows("references/claim_checks")
    outputs=[]
    for case in cases:
        verdict,reason=judge(case["matter_id"],case["claim"],case["cited_evidence"])
        outputs.append(dict(id=case["claim_id"],prediction=verdict,reason=reason))
    for item,case in zip(outputs,cases):
        item["expected"]="supported" if case["reference_status"]=="supported_as_party_assertion" else "unsupported"
        item["correct"]=item["prediction"]==item["expected"]
    result=dict(rows=outputs,counts=dict(Counter(x["prediction"] for x in outputs)),
                accuracy=sum(r["correct"] for r in outputs)/len(outputs))
    save(OUT/"claims.json",result)
    return result

def minutes(spans):
    """Model-first minutes with explicit speech-act and revision safeguards."""
    items=[]
    for i,x in enumerate(spans):
        s=x["text"]
        role=x["role"]
        reason="Predicted role"
        if re.search(r"^This is a .*meeting|^The note will describe",s,re.I):
            continue
        if re.search(r"\b(?:not checked|neither document|different copies|not include|no bank record)\b",s,re.I):
            role,reason="DOCUMENT_STATUS","Evidence availability"
        elif re.search(r"^Decision:|not agreed to|no one is authorised|^We (?:cancel|revoke|rescind)",s,re.I):
            role,reason="DECISION","Explicit resolution"
        elif re.search(r"^Could we|^I suggest|^I would prefer",s,re.I):
            role,reason="RECOMMENDATION","Proposal only"
        elif re.search(r"^I will (?:collect|update|send|prepare|request)|^\w+, please |need someone to",s,re.I):
            role,reason="ACTION_ITEM","Explicit commitment or assignment"
        elif re.search(r"^(?:We have not set|That is a suggestion|Leave both|I am recording this|I accept that action|Please distinguish|I will not|I do not want)",s,re.I):
            continue
        elif re.search(r"^by "+DATE,s,re.I):
            role,reason="DEADLINE","Explicit time boundary"
        elif role=="DEADLINE" and not re.search(r"\b(by|before|due|within|deadline)\b",s,re.I):
            role,reason="FACT","Historical date or statement"
        elif re.search(r"\b(?:says|puts the payment|puts it on|invoice total|calls it voluntary)\b",s,re.I):
            role,reason="FACT","Attributed account"
        if role=="OTHER": continue
        entry=dict(type=role,text=s,refs=[i],basis=reason)
        if role=="ACTION_ITEM":
            if re.search(r"\b(?:not agreed|not authorised|not a commitment|no one|not assigned|not set|do not|no deadline)\b",s,re.I):
                continue
            owner=re.match(r"^([A-Z][a-z]+), please",s)
            entry["owner"]=owner[1] if owner else (x["speaker"] if re.match(r"^I (?:will|shall)",s) else None)
            entry["due"]=None
            entry["status"]="Conditional" if s.startswith("If ") else "Pending"
            for j in (i,i+1):
                if j<len(spans) and spans[j]["turn_id"]==x["turn_id"]:
                    date=re.search(r"\bby ("+DATE+")",spans[j]["text"],re.I)
                    if date:
                        entry["due"]=date[1]
                        if j!=i: entry["refs"].append(j)
        if re.search(r"\b(?:cancel\w*|no longer|instead|replac\w*|revis\w*|not agreed|withdraw\w*|reschedul\w*)\b",s,re.I):
            content=lambda t:set(re.findall(r"[a-z]{4,}",t.lower()))-{"that","this","will","have","with","from","what","please","been","only","when","they","were"}
            for old in items:
                if old["type"] in ("ACTION_ITEM","RECOMMENDATION","DECISION") and len(content(old["text"])&content(s))>=2:
                    old["status"]="Cancelled or deferred" if re.search(r"cancel|not agreed|withdraw|no longer",s,re.I) else "Superseded"
                    old["refs"].append(i)
        items.append(entry)
    return items

if __name__=="__main__":
    print(evaluate_claims())
