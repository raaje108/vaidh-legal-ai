"""Run with python -m streamlit run app.py. UI state belongs to this session."""
import base64
from io import BytesIO
from pathlib import Path
import streamlit as st
import pandas as pd
from core import A,B,OUT,ROOT,authorize,read,rows,source,corpus
from documents import (REG,PRIVATE,PUBLIC,MANIFEST,resolve,original,get_page,upload,page_image,
                       entities,invoice,payment,derive,normalized,sid,sha)
from review import judge,evidence,minutes

st.set_page_config(page_title="Vaidh · Legal research",page_icon="⚖️",layout="wide")
st.html("""<style>
.block-container{padding:2.4rem 3.2rem 5rem;max-width:1470px}
h1,h2,h3{font-family:Georgia,serif!important;font-weight:500!important;letter-spacing:-.025em!important}
h1{font-size:2.55rem!important} h2{font-size:1.75rem!important}
[data-testid="stSidebar"]{border-right:1px solid #d8ded4}
[data-testid="stSidebar"] .stRadio label{padding:6px 0}
[data-testid="stMetricValue"]{font-family:Georgia,serif;color:#126558}
[data-testid="stExpander"],[data-testid="stVerticalBlockBorderWrapper"]{border-color:#d6ddd6}
button p{font-weight:500!important}
@media(max-width:700px){.block-container{padding:3rem 1rem}}
</style>""")
ss=st.session_state
def clear():
    for k in list(ss.keys()):
        if k!="scope":
            del ss[k]

with st.sidebar:
    st.title("Vaidh")
    st.caption("LEGAL RESEARCH   /   LOCAL")
    matter=st.selectbox("Active matter",[A,B],format_func=lambda m:("A  ·  Aster Components" if m==A else "B  ·  Malabar Trading"),key="scope",on_change=clear)
    st.divider()
    view=st.radio("Workspace",["Client review","Research","Sources","Evaluation"],key="view")
    st.divider()
    st.caption("Shared law  ·  244 records\n\nPrivate evidence stays in the selected matter.")
    st.button("Reset demo",on_click=clear,width="stretch")
    st.caption("Synthetic client records • Stored law may be outdated.")

ss.setdefault("current","v1")
ss.setdefault("uploads",{})
ss.setdefault("aliases",{})
ss.setdefault("saved",None)
def visible():
    return [key for key,r in REG.items() if r.get("matter_id") in (None,matter)]+list(ss.uploads)

def page(key):
    if key in ss.uploads:
        owner,data,x,name=ss.uploads[key]
        authorize(matter,owner)
        return x
    return get_page(matter,key)

def blob(key):
    if key in ss.uploads:
        owner,data,x,name=ss.uploads[key]
        authorize(matter,owner)
        return data
    return original(matter,key)

def title(key):
    if key in ss.uploads:
        return ss.uploads[key][-1]
    return Path(resolve(matter,key)["path"]).name

def heading(kicker,name,description):
    st.caption(kicker.upper())
    st.title(name)
    st.write(description)
    st.divider()

def render_evidence(key):
    # Send a raster in this session, without a reusable public media URL.
    x=page(key)
    target=BytesIO()
    page_image(blob(key),x["page"]).save(target,format="PNG")
    data=base64.b64encode(target.getvalue()).decode("ascii")
    st.html(f'<img alt="Source page {x["page"]}" style="width:100%" src="data:image/png;base64,{data}">')

@st.dialog("Source evidence",width="large")
def show_pdf(key,a,b):
    x=page(key)
    st.subheader(title(key))
    if key=="matter-a-response@v1" and ss.current=="v2":
        st.warning("Superseded · A newer reply is current. This citation still opens v1.")
    st.caption(f"{key}  /  Physical page {x['page']}  /  characters [{a}, {b})  /  {x['digest'][:14]}")
    st.code(x["text"][a:b],language=None,wrap_lines=True)
    render_evidence(key)

@st.dialog("Public source",width="large")
def show_law(key,a,b):
    d=corpus()[key]
    st.subheader(d["title"])
    st.caption(f"{key}  /  [{a}, {b})  /  text {d['text_sha256'][:16]}")
    st.code(d["text"][a:b],language=None,wrap_lines=True)
    for m in d["page_map"]:
        if m["offset_start"]<b and m["offset_end"]>a:
            info=next(r for r in PUBLIC if r["document_id"]==key+"-source")
            st.caption(f"Physical page {m['page']}")
            st.image(page_image(source(info["path"]).read_bytes(),m["page"]),width="stretch")
    if not d["page_map"]:
        st.caption("Judgment · supplied text only. No original PDF map.")
        with st.expander("Surrounding text"):
            st.text(d["text"][max(0,a-1300):b+1300])

@st.dialog("Meeting evidence",width="large")
def show_turn(indices):
    authorize(matter,A)
    t=source("data/meetings/client_a_meeting.txt").read_text(encoding="utf8")
    for idx in indices:
        x=ss.roles[idx]
        a,b=x["offset_start"],x["offset_end"]
        st.caption(f"{x['meeting']} / {x['turn_id']} / {x['span_id']} / {x['speaker']} / [{a}, {b})")
        st.code(t[a:b],language=None,wrap_lines=True)
    st.text(t[max(0,a-350):b+350])

def sources():
    heading("01   /   Documents","Inspect a source","Check a physical page against the extracted text. Select a detail to open the exact evidence.")
    with st.expander("Import a PDF or check an identical upload"):
        f=st.file_uploader("PDF · 16 MiB maximum",type="pdf")
        c,d,e=st.columns(3)
        n=c.number_input("Physical page",1,500)
        lang=d.selectbox("OCR language",["en","hi"])
        force=e.checkbox("Force OCR")
        if st.button("Import page",disabled=f is None):
            try:
                data=f.getvalue()
                key,x=upload(matter,f.name,data,n,lang,force)
                if key in visible():
                    ss.aliases.setdefault(key,set()).add(f.name)
                    st.success("Identical SHA-256 · retained as an alias. No new source.")
                else:
                    ss.uploads[key]=(matter,data,x,f.name)
                    st.success("Imported into this matter for this session.")
                ss["source_select"]=key
            except Exception as ex:
                st.error("Could not process this page. Check format, language and page number.")
                st.caption("Stage · validate / extract — "+type(ex).__name__)
    key=st.selectbox("Document",visible(),format_func=title,key="source_select")
    x=page(key)
    st.caption(f"{x['method']}  /  Page {x['page']}  /  {key}  /  SHA-256 {x['digest']}")
    if key in ss.aliases: st.text("Aliases · "+", ".join(sorted(ss.aliases[key])))
    l,r=st.columns(2)
    with l:
        render_evidence(key)
    with r:
        tab,ents=st.tabs(["Page text","Linked details"])
        with tab:
            with st.container(height=450):
                st.text(x["text"])
            if x["native"] and x["method"]=="OCR":
                with st.expander("Compare native extraction"):
                    st.text(x["native"])
        with ents:
            found=list(entities(x["text"]))[:80]
            if not found: st.info("No entities matched the current rules.")
            with st.container(height=450):
                for ent in found:
                    if st.button(ent["label"]+"  ·  "+ent["quote"],key=f"ent{ent['label']}{ent['start']}"):
                        show_pdf(key,ent["start"],ent["end"])

def show_comparison(keys):
    st.caption("Each value is a party assertion. Select a value to inspect its sentence.")
    records=[payment(page(k)["text"]) for k in keys]
    cols=st.columns([1,2,2])
    for col,k in zip(cols[1:],keys):
        col.text(title(k))
    for field,label in [("status","Payment status"),("amount","Amount"),("date","Payment date")]:
        cols=st.columns([1,2,2])
        cols[0].write(label)
        for i,(k,(values,links)) in enumerate(zip(keys,records)):
            val=values[field]
            display="Missing" if val is None else (f"INR {val:,.2f}".removesuffix(".00") if field=="amount" else val)
            if cols[i+1].button(display,key=f"cmp{i}{field}",disabled=field not in links,width="stretch"):
                show_pdf(k,*links[field])
    conflicts=[f for f,v in records[0][0].items() if v is not None and records[1][0][f] is not None and records[1][0][f]!=v]
    if conflicts:
        st.warning("The accounts disagree on "+" and ".join(conflicts)+". Neither establishes that a transfer occurred.")
    if matter==A:
        if st.button("Save reply payment citation",disabled="amount" not in records[1][1]):
            ss.saved=(keys[1],*records[1][1]["amount"])
        if ss.saved and st.button("Open saved citation · "+title(ss.saved[0])):
            show_pdf(*ss.saved)
    with st.expander("Ask about an invoice",expanded=matter==B):
        question=st.text_input("Invoice question","What amount and date are stated for INV-2026-017?")
        answers=invoice(matter,ss.current,question)
        if not answers: st.write("No matching invoice in this matter.")
        for k,v,links in answers:
            if "amount" in links and st.button(f"{title(k)} · INR {v['amount']:,.0f} · {v['date'] or 'date missing'}",key="inv"+k):
                show_pdf(k,*links["amount"])

def claims():
    authorize(matter,A)
    tests=rows("references/claim_checks")
    answers=[]
    for case in tests:
        pred,why=judge(matter,case["claim"],case["cited_evidence"])
        answers.append((pred,why))
    st.caption("Check a statement against the cited version. Decisions are made before scoring.")
    for case,(pred,why) in zip(tests,answers):
        e=case["cited_evidence"]
        denied=why=="Source excluded by matter policy"
        gold="supported" if case["reference_status"]=="supported_as_party_assertion" else "unsupported"
        with st.expander(f"{case['claim_id']}  ·  {pred}  ·  "+("Access denied" if denied else case["claim"]),expanded=case["claim_id"] in ("C03","C04")):
            st.write(why)
            st.caption("Expected · "+gold)
            if not denied:
                quote=evidence(matter,e)
                if st.button("Open "+e["document_id"]+" · "+e.get("version_id","public text"),key=case["claim_id"]):
                    if e["document_id"] in corpus():
                        show_law(e["document_id"],e["offset_start"],e["offset_end"])
                    else:
                        key=e["document_id"]+"@"+e["version_id"]
                        text=page(key)["text"]
                        m=find_quote(text,quote)
                        if m: show_pdf(key,*m)
                        else: st.text(quote)

def find_quote(text,quote):
    # Build normalized-to-raw offsets for line wraps and expanded ligatures.
    import unicodedata
    chars=[]
    offsets=[]
    for i,ch in enumerate(text):
        for c in unicodedata.normalize("NFKC",ch):
            if c.isspace():
                if chars and chars[-1]==" ": continue
                c=" "
            chars.append(c)
            offsets.append(i)
    a="".join(chars).find(quote)
    if a>=0: return offsets[a],offsets[a+len(quote)-1]+1

def meeting_view():
    authorize(matter,A)
    from meeting import infer
    if "roles" not in ss:
        with st.spinner("Predicting roles locally…"):
            ss.roles=infer(matter)
    items=minutes(ss.roles)
    st.caption("7 April 2026  /  45 predicted spans  /  Draft minutes for human review")
    with st.expander("Inspect all predicted roles"):
        for i,x in enumerate(ss.roles):
            if st.button(f"{x['turn_id']} · {x['speaker']} · {x['role']}  /  {x['text']}",key=f"span{i}"):
                show_turn([i])
    for name,kinds in [("Actions",["ACTION_ITEM"]),("Decisions",["DECISION"]),("Evidence and statements",["DOCUMENT_STATUS","FACT"]),("Proposals and open questions",["RECOMMENDATION","OPEN_QUESTION"]),("Risks, dates and research",["RISK","DEADLINE","SCHEDULED_EVENT","LEGAL_REFERENCE","LEGAL_INTERPRETATION"])]:
        with st.expander(name,expanded=name in ("Actions","Decisions")):
            for j,x in enumerate(items):
                if x["type"] not in kinds: continue
                s=ss.roles[x["refs"][0]]
                st.text(x["text"])
                tag=x.get("status","")
                if "owner" in x:
                    tag+=f"   /   Owner · {x['owner'] or 'not stated'}   /   Due · {x['due'] or 'not stated'}"
                if tag: st.write(tag)
                if st.button(f"{s['turn_id']}  ·  {s['speaker']}  /  {s['role']}  /  {x['basis']}",key=f"minute{j}"):
                    show_turn(x["refs"])

def client():
    company=MANIFEST["matter_assignment"][matter]
    heading("Private matter   /   "+matter[-1].upper(),company["client"],"Counterparty  ·  "+company["other_party"])
    if matter==A:
        if "version" not in ss: ss.version=ss.current
        ss.current=st.radio("Current reply",["v1","v2"],format_func=lambda s:"Original · v1" if s=="v1" else "Corrected · v2",horizontal=True,key="version")
        keys=["matter-a-petition@v1","matter-a-response@"+ss.current]
    else:
        keys=["matter-b-note@v1","matter-b-response@v1"]
    if ss.uploads:
        c1,c2=st.columns(2)
        keys=[col.selectbox(label,[k]+list(ss.uploads),format_func=title,key=label+k) for col,label,k in zip([c1,c2],["Account","Reply"],keys)]
    show_comparison(keys)
    if matter==A:
        st.divider()
        section=st.radio("Review evidence",["Claim checks","Meeting minutes"],horizontal=True)
        if section=="Claim checks": claims()
        else: meeting_view()

@st.cache_resource
def library():
    from research import Library
    return Library()

def law_link(label,key,p):
    if st.button(label,key=key):
        show_law(p["doc"],p["start"],p["end"])

def research():
    from research import expand
    heading("02   /   Shared law","Research the library","Search 241 Supreme Court records and three statutory extracts. Each quotation opens its original context.")
    qs=rows("evaluation/retrieval_queries")
    modes=["Type a question"]+(["Client A petition"] if matter==A else [])+[q["query_id"] for q in qs[:9]]+list(ss.uploads)
    mode=st.selectbox("Question source",modes,format_func=lambda x:title(x) if x in ss.uploads else x)
    if mode=="Type a question":
        with st.form("typed_search"):
            text=st.text_input("Search question",placeholder="What limit does Section 74 place on compensation?",max_chars=1200)
            c,d,e=st.columns(3)
            court=c.selectbox("Court",[None,"Supreme Court of India"],format_func=lambda x:x or "All courts")
            dtype=d.selectbox("Source type",[None,"judgment","statutory_extract"],format_func=lambda x:x or "All sources")
            date=e.date_input("Decided on or before",value=None,min_value="1900-01-01")
            c,d,e=st.columns([2,1,1])
            use_graph=c.toggle("Follow source links")
            fail=d.checkbox("Simulate outage")
            with e:
                run=st.form_submit_button("Search",type="primary",width="stretch")
        q=dict(question=text,court=court,decision_date_to=str(date) if date else None,document_type=dtype)
    else:
        if mode in ss.uploads or mode=="Client A petition":
            try:
                k=mode if mode in ss.uploads else "matter-a-petition@v1"
                q=dict(qs[-1] if k not in ss.uploads else {},question=derive(page(k)["text"]))
            except ValueError as ex:
                st.warning(str(ex))
                return
        else:
            q=next(r for r in qs if r["query_id"]==mode)
        st.text(q["question"])
        st.caption("  /  ".join(str(q.get(k) or "Any "+k.replace("_"," ")) for k in ("court","decision_date_to","document_type")))
        c,d,e=st.columns([2,1,1])
        use_graph=c.toggle("Follow source links")
        fail=d.checkbox("Simulate outage")
        run=e.button("Search",type="primary",width="stretch")
    if run and not q["question"].strip():
        st.warning("Enter a question before searching.")
        return
    signature=str((matter,q,use_graph,fail))
    if run:
        ss.pop("result",None)
        with st.spinner("Searching the local library…"):
            try:
                lib=library()
                orders,info=lib.search(q,fail)
                paths=[]
                numeric={}
                if not fail:
                    runs=read(OUT/"rankers.json")
                    pool=orders["Hybrid"]
                    if use_graph:
                        enriched,paths=expand(lib,q,pool,info)
                        orders["Hybrid + graph"]=enriched
                    for name,config in runs["runs"].items():
                        orders[name],numeric[name]=lib.rerank(q["question"],pool,info,config["final"])
                    orders["Hybrid + reranker"]=orders[runs["preferred"]]
                    numeric["Hybrid + reranker"]=numeric[runs["preferred"]]
                ss.result=(signature,orders,info,paths,numeric)
            except Exception as err:
                st.error("Search unavailable. Check the local index and model files.")
                st.caption("Failed stage · load / search  /  "+type(err).__name__)
    if "result" not in ss or ss.result[0]!=signature: return
    _,orders,info,paths,numeric=ss.result
    lib=library()
    if "error" in info:
        st.warning("Meaning search unavailable · showing word matches only. No answer generated.")
        st.json(info)
        method="Sparse"
    else:
        method=st.radio("Result order",list(orders),index=list(orders).index("Hybrid + graph" if use_graph else "Hybrid"),horizontal=True,key="method"+str(use_graph))
        st.caption(f"{info['eligible']} eligible records  /  validation choice · {read(OUT/'rankers.json')['preferred']}  /  20 candidates maximum for reranking")
        if q.get("decision_date_to"):
            later=next((doc for doc in corpus().values() if doc["decision_date"] and doc["decision_date"]>q["decision_date_to"] and "Contract Act" in doc["text"]),None)
            if later:
                st.caption("Example excluded by the date filter · "+later["title"]+" ("+later["decision_date"]+")")
        if use_graph:
            with st.expander(f"Examined paths · {len(paths)} useful links",expanded=True):
                if not paths: st.write("No eligible linked evidence met the relevance thresholds. Retaining Hybrid order.")
                for j,path in enumerate(paths):
                    st.text(" → ".join(path["path"]))
                    for h,edge in enumerate(path["links"]):
                        law_link(f"Link evidence · {edge['relation']} · {edge['doc']}",f"edge{j}-{h}",edge)
                    law_link("Retrieved passage",f"retrieved{j}",lib.parts[path["index"]])
                st.caption("A mention records a link. It does not imply agreement with the cited authority.")
        st.subheader("Answer from the record")
        graph_ids={p["index"] for p in paths} if method=="Hybrid + graph" else set()
        answer=lib.answer(q,orders[method],info,graph_ids)
        if not answer:
            st.info("Insufficient matching evidence to answer. Try a more specific question.")
        for j,item in enumerate(answer):
            i=item["index"]
            part=lib.parts[i]
            st.text(normalized(item["text"]))
            law_link(("Graph · " if i in graph_ids else "")+corpus()[part["doc"]]["title"][:95],"answer"+str(j),dict(part,start=item["start"],end=item["end"]))
        if answer: st.caption("Extractive quotations. Read both favourable and limiting passages. Current legal status has not been checked.")
    st.subheader("Ranked passages")
    for j,i in enumerate(orders[method][:20]):
        p=lib.parts[i]
        score=numeric[method][i] if method in numeric else (info[{"Dense":"dense","Sparse":"sparse"}.get(method,"rrf")][i] if "error" not in info else None)
        label=f"{j+1}.  {corpus()[p['doc']]['title'][:87]}"+(f"   ·   {score:.4f}" if score is not None and method!="Hybrid + graph" else "")
        with st.expander(label,expanded=j==0):
            st.text(lib_text(p))
            law_link(f"{p['doc']}  /  {p['start']}–{p['end']}","hit"+str(i),p)

def lib_text(p):
    return corpus()[p["doc"]]["text"][p["start"]:p["end"]]

def evaluation():
    heading("03   /   Saved experiments","Evaluation","Frozen models, repeatable inputs and source-level checks. Raw runs are saved locally.")
    panel=st.radio("Experiment",["Search","Training","Meeting roles","OCR & claims","Performance"],horizontal=True)
    if panel=="Search":
        result=read(OUT/"search.json")
        stats=read(OUT/"coverage.json")
        for method in ("sparse","dense"):
            x=stats[method]
            st.caption(f"{method.title()}  /  {x['records']} records  ·  {x['words']:,} words  ·  {x['passages']:,} passages")
        st.subheader("Ten public cases")
        st.table(pd.DataFrame(result["means"]).T.rename(columns={"recall":"Recall@5","rr":"MRR@5"}))
        st.caption("Same source and text hash, ≥50% reference coverage. One credit per reference. Known positives are incomplete.")
        st.caption("Hybrid missed Q08's checked passage in the top five even though it ranked the correct judgment first. Document-only scoring would hide that error.")
        if matter==A:
            case=st.selectbox("Inspect result orders",result["cases"],format_func=lambda x:x["query"]["query_id"])
            st.text(case["query"]["question"])
            st.table(pd.DataFrame(case["scores"]).T)
            st.dataframe(pd.DataFrame({k:pd.Series(v) for k,v in case["docs"].items()}).rename(index=lambda i:i+1),height=230)
        st.subheader("Graph off and on")
        st.table(pd.DataFrame(result["graph_means"]).T)
        st.caption("Q01, Q09, Q10 · 10 public records. Court filters exclude the Act for Q01. Q09 permits statute records with unknown court and date.")
        st.caption("On Q01, boosting linked mentions displaced the reference from rank 4. Q09 already had its reference first, leaving no room for improvement.")
        if matter==A:
            for case in result["graphs"]:
                with st.expander(case["query"]["query_id"]+" · compare answers"):
                    st.table(pd.DataFrame(case["scores"]).T)
                    for field in ("off","on"):
                        st.write("Graph "+field)
                        for j,ans in enumerate(case["answers"][field]):
                            st.text(normalized(ans["text"]))
                            p=library().parts[ans["index"]]
                            law_link("Open source",case["query"]["query_id"]+field+str(j),dict(p,start=ans["start"],end=ans["end"]))
    if panel=="Training":
        r=read(OUT/"rankers.json")
        st.subheader("Passage scorer")
        st.write("Validation choice · "+r["preferred"])
        st.caption("40 fit / 20 held out · 6 families · 12 questions. Both fitted again on all 60 before public scoring.")
        st.table([{"Run":k,"Validation MRR@5":v["mrr"],"Features":len(v["final"]["weights"])} for k,v in r["runs"].items()])
        st.write(r["settings"])
        st.dataframe(pd.DataFrame(rows(ROOT/"pairs.jsonl"))[["row","question_id","question","label","reason","document_id","offset_start","offset_end"]],hide_index=True)
    if panel=="Meeting roles":
        scores=read(OUT/"meeting_scores.json")
        c,d=st.columns(2)
        for col,k in zip((c,d),("initial","roles")):
            col.metric("Initial macro-F1" if k=="initial" else "Fine-tuned macro-F1",f"{scores[k]['macro_f1']:.3f}")
        st.caption("337 spans in ten public evaluation meetings. All 12 roles receive equal weight.")
        st.table(pd.concat({k:pd.DataFrame(v["per_class"]).T for k,v in scores.items()},axis=1).round(3))
        st.dataframe(read(OUT/"training.json"))
    if panel=="OCR & claims":
        data=read(OUT/"ocr.json")
        st.table(pd.DataFrame(data["scans"]).T)
        st.caption("NFKC and whitespace normalisation · two controlled pages. Hindi OCR dropped a punctuation mark.")
        st.write("Hindi aliases · identical bytes" if data["identical"] else "Different bytes")
        st.code("\n".join(data["hashes"]))
        if matter==A:
            checks=read(OUT/"claims.json")
            st.metric("Claim accuracy",f"{checks['accuracy']:.1%}")
            st.write({k:checks["counts"].get(k,0) for k in ("supported","unsupported","needs review")})
            st.dataframe(checks["rows"])
    if panel=="Performance":
        records=[read(OUT/f"{x}.json") for x in ("before","after")]
        st.table(pd.DataFrame(records)[["mode","mean_ms","median_ms","peak_MiB","recall","mrr"]].round(3))
        st.write(records[0]["operation"])
        st.text(records[0]["hardware"])
        st.caption("Separate processes · 10 cases × 3 repeats after one warm pass · no result cache. Precompute vector norms to avoid rescanning the full matrix per request.")
        st.write("Identical top 20 orders" if records[0]["ranks_digest"]==records[1]["ranks_digest"] else "Orders changed")
        st.info("Simulate an encoder outage in Research to inspect the fallback and request ID.")

try:
    {"Client review":client,"Sources":sources,"Research":research,"Evaluation":evaluation}[view]()
except PermissionError:
    st.error("This source is not available in the current matter.")
except FileNotFoundError:
    st.warning("Preparation still required. Run the setup commands in README.md to create the local artifacts.")
